#!/usr/bin/env python3
"""airflow.py: airflow in a network of nodes (rooms, cases, boxes, ducts).

Commands: network <model.json> [--json] | heat --power W (--dT K | --q m3/h) | test
How to run it and the fluids version: SKILL.md, section "Running". Model format: section "Model".
Input units: mm, m, m3/h, Pa, W, C.
"""
import argparse
import json
import math
import sys

try:
    import fluids
    from scipy.optimize import root
except ImportError:
    sys.exit("fluids/scipy missing. Run through uv as described in SKILL.md, section Running.")

R_AIR = 287.05   # J/(kg K), dry air
CP_AIR = 1005.0  # J/(kg K)
G = 9.80665      # m/s2
M3H = 3600.0


def air_properties(T_C=20.0, p_Pa=101325.0):
    """Density (ideal gas) and dynamic viscosity (Sutherland) of dry air."""
    T = T_C + 273.15
    return p_Pa / (R_AIR * T), 1.458e-6 * T ** 1.5 / (T + 110.4)


def cross_section(s):
    """(A [m2], Dh [m]) from the fields: d_mm | a_mm + b_mm | A_mm2 (optionally Dh_mm)."""
    if s.get("d_mm"):
        D = s["d_mm"] / 1000
        return math.pi * D * D / 4, D
    if s.get("a_mm") and s.get("b_mm"):
        a, b = s["a_mm"] / 1000, s["b_mm"] / 1000
        return a * b, 2 * a * b / (a + b)
    if s.get("A_mm2"):
        A = s["A_mm2"] / 1e6
        return A, (s["Dh_mm"] / 1000 if s.get("Dh_mm") else math.sqrt(4 * A / math.pi))
    raise ValueError(f"no cross-section (d_mm | a_mm+b_mm | A_mm2): {s}")


def d_equiv(A):
    """Diameter of a circle of equal area (for the area ratio in contractions and expansions)."""
    return math.sqrt(4 * A / math.pi)


class Element:
    """An element of the air path. dp(Q) = pressure drop [Pa] at flow Q [m3/s] (same sign as Q).
    A fan has gain(Q) instead of dp."""

    def __init__(self, e, rho, mu):
        self.e, self.rho, self.mu = e, rho, mu
        self.type = e["type"]
        self.name = e.get("name", self.type)
        self.notes = []
        t = self.type
        if t == "fan":
            pts = sorted(e["curve"])
            n = e.get("count", 1)
            r = e.get("speed_ratio", 1.0)
            self.q = [p[0] / M3H * n * r for p in pts]
            self.g = [p[1] * r * r for p in pts]
            if any(self.g[i + 1] > self.g[i] for i in range(len(self.g) - 1)):
                self.notes.append("the curve has a rising section (unstable region), the operating point may be ambiguous")
            return
        if t == "resistance":
            self.Q0 = e["point"][0] / M3H
            self.dp0 = e["point"][1]
            self.exp = e.get("exponent", 2.0)
            return
        if t in ("contraction", "expansion"):
            A1, _ = cross_section(e["from"])
            A2, _ = cross_section(e["to"])
            self.A1, self.A2 = A1, A2
            self.A, self.Dh = (A2, cross_section(e["to"])[1]) if t == "contraction" else (A1, cross_section(e["from"])[1])
        else:
            self.A, self.Dh = cross_section(e)
        if t == "duct":
            self.L = e["L_m"]
            self.eps = e.get("roughness_mm", 0.0) / 1000
            if "roughness_mm" not in e:
                self.notes.append("roughness not given, computed as smooth")
        elif t == "bend" and e.get("shape", "rounded") == "rounded" and "R_over_D" not in e:
            raise ValueError(f"{self.name}: a rounded bend needs R_over_D")

    def Re(self, v):
        return max(self.rho * v * self.Dh / self.mu, 1e-9)

    def K(self, Q):
        """Loss coefficient referred to the velocity in self.A."""
        e, t = self.e, self.type
        v = abs(Q) / self.A
        if t == "opening":
            return 1.0 / e.get("Cd", 0.61) ** 2
        if t == "K":
            return e["K"]
        if t == "grille":
            f = fluids.round_edge_grill if e.get("edge", "sharp") == "rounded" else fluids.square_edge_grill
            return f(e["free_area"])
        if t == "screen":
            return fluids.square_edge_screen(e["free_area"])
        if t == "inlet":
            if e.get("r_mm"):
                return fluids.entrance_rounded(Di=self.Dh, rc=e["r_mm"] / 1000)
            return fluids.entrance_sharp()
        if t == "outlet":
            return fluids.exit_normal()
        if t == "duct":
            if v == 0:
                return 0.0
            fd = fluids.friction_factor(Re=self.Re(v), eD=self.eps / self.Dh)
            return fd * self.L / self.Dh
        if t == "bend":
            Re = self.Re(max(v, 1e-6))
            if e.get("shape", "rounded") == "miter":
                return fluids.bend_miter(angle=e["angle_deg"], Di=self.Dh, Re=Re)
            return fluids.bend_rounded(Di=self.Dh, angle=e["angle_deg"], bend_diameters=e["R_over_D"], Re=Re)
        if t == "contraction":
            return fluids.contraction_sharp(Di1=d_equiv(self.A1), Di2=d_equiv(self.A2), Re=self.Re(max(v, 1e-6)))
        if t == "expansion":
            return fluids.diffuser_sharp(Di1=d_equiv(self.A1), Di2=d_equiv(self.A2), Re=self.Re(max(v, 1e-6)))
        raise ValueError(f"unknown element type: {t}")

    def dp(self, Q):
        if self.type == "fan":
            return 0.0
        if self.type == "resistance":
            return math.copysign(self.dp0 * (abs(Q) / self.Q0) ** self.exp, Q)
        v = abs(Q) / self.A
        return math.copysign(self.K(Q) * self.rho * v * v / 2, Q)

    def gain(self, Q):
        if self.type != "fan":
            return 0.0
        q, g = self.q, self.g
        if Q <= q[0]:
            return g[0]
        for i in range(len(q) - 1):
            if Q <= q[i + 1]:
                return g[i] + (g[i + 1] - g[i]) * (Q - q[i]) / (q[i + 1] - q[i])
        return g[-1] + (g[-1] - g[-2]) * (Q - q[-1]) / (q[-1] - q[-2])

    def report(self, Q):
        r = {"name": self.name, "type": self.type}
        if self.type == "fan":
            r["gain_Pa"] = self.gain(Q)
            r["Q_per_fan_m3h"] = Q * M3H / self.e.get("count", 1)
            if Q < self.q[0] or Q > self.q[-1]:
                r["warning"] = "operating point outside the curve (extrapolation)"
            if self.e.get("source"):
                r["source"] = self.e["source"]
        else:
            r["dp_Pa"] = self.dp(Q)
            if self.type != "resistance":
                r["v_m_s"] = abs(Q) / self.A
                r["K"] = self.K(Q)
        if self.notes:
            r["notes"] = self.notes
        return r


class Connection:
    """A series of elements between two nodes. Q > 0 means flow from 'from' to 'to'."""

    def __init__(self, p, rho, mu):
        self.name = p.get("name", f"{p['from']}->{p['to']}")
        self.src, self.dst = p["from"], p["to"]
        self.h = p.get("h_m", 0.0)
        self.el = [Element(e, rho, mu) for e in p["elements"]]
        if not self.el:
            raise ValueError(f"{self.name}: no elements")

    def resistance(self, Q):
        """Sum of drops minus fan gains [Pa]; increases with Q."""
        return sum(e.dp(Q) for e in self.el) - sum(e.gain(Q) for e in self.el)

    def flow(self, dp_drive):
        """Q [m3/s] at the pressure difference dp_drive = p_from - p_to at the height of the connection."""
        lo, hi = -1e-4, 1e-4
        while self.resistance(hi) < dp_drive:
            hi *= 2
            if hi > 1e3:
                raise RuntimeError(f"{self.name}: no solution (flow > 1000 m3/s)")
        while self.resistance(lo) > dp_drive:
            lo *= 2
            if lo < -1e3:
                raise RuntimeError(f"{self.name}: no solution (flow < -1000 m3/s)")
        for _ in range(100):
            mid = (lo + hi) / 2
            if self.resistance(mid) < dp_drive:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2


def solve_network(m):
    air = m.get("air", {})
    T0, p0 = air.get("T_C", 20.0), air.get("p_Pa", 101325.0)
    rho, mu = air_properties(T0, p0)
    nodes = {"outside": {"p_Pa": 0.0}}
    nodes.update(m.get("nodes", {}))
    conns = [Connection(p, rho, mu) for p in m["connections"]]
    for c in conns:
        for n in (c.src, c.dst):
            if n not in nodes:
                raise ValueError(f"{c.name}: node '{n}' is not defined in 'nodes'")
    fixed = {k for k, v in nodes.items() if "p_Pa" in v}
    unknown = [k for k in nodes if k not in fixed]
    rho_n = {k: air_properties(v.get("T_C", T0), p0)[0] for k, v in nodes.items()}

    def pressures(x):
        p = {k: nodes[k]["p_Pa"] for k in fixed}
        p.update(dict(zip(unknown, x)))
        return p

    def flows(x):
        p = pressures(x)
        # pressure at the height h of the connection, nodes referred to the level h = 0 (buoyancy at different T)
        return [c.flow((p[c.src] - rho_n[c.src] * G * c.h) - (p[c.dst] - rho_n[c.dst] * G * c.h)) for c in conns]

    def balance(x):
        Q = flows(x)
        r = {k: 0.0 for k in unknown}
        for c, q in zip(conns, Q):
            if c.src in r:
                r[c.src] -= q
            if c.dst in r:
                r[c.dst] += q
        return [r[k] * M3H for k in unknown]

    if unknown:
        sol = root(balance, [0.0] * len(unknown), method="hybr", options={"xtol": 1e-12})
        if not sol.success or max(abs(v) for v in balance(sol.x)) > 1e-3:
            sol = root(balance, [0.0] * len(unknown), method="lm")
        x = list(sol.x)
        err = max(abs(v) for v in balance(x))
        if err > 1e-3:
            raise RuntimeError(f"the node balance did not converge (residual {err:.3g} m3/h)")
    else:
        x = []
    p = pressures(x)
    Q = flows(x)

    out = {"air": {"T_C": T0, "rho_kg_m3": rho},
           "nodes": {}, "connections": []}
    for k in nodes:
        inflow = sum(q if c.dst == k and q > 0 else -q if c.src == k and q < 0 else 0.0 for c, q in zip(conns, Q))
        n = {"p_Pa": p[k], "inflow_m3h": inflow * M3H if k not in fixed else None}
        power = nodes[k].get("power_W")
        if power is not None and k not in fixed:
            n["power_W"] = power
            n["air_dT_K"] = power / (rho * CP_AIR * inflow) if inflow > 0 else None
        out["nodes"][k] = n
    for c, q in zip(conns, Q):
        out["connections"].append({"name": c.name, "from": c.src, "to": c.dst, "Q_m3h": q * M3H,
                                   "elements": [e.report(q) for e in c.el]})
    return out


def f(x, n=1):
    return "-" if x is None else f"{x:.{n}f}"


def print_report(out):
    air = out["air"]
    print(f"Air: {f(air['T_C'])} C, rho {air['rho_kg_m3']:.3f} kg/m3")
    print("\nNodes:")
    for k, n in out["nodes"].items():
        line = f"  {k:<16} p = {n['p_Pa']:+.2f} Pa"
        if n["inflow_m3h"] is not None:
            line += f"   inflow {f(n['inflow_m3h'])} m3/h"
        if "air_dT_K" in n:
            line += f"   power {f(n['power_W'], 0)} W -> air dT {f(n['air_dT_K'])} K"
        print(line)
    print("\nConnections (Q > 0: from -> to):")
    for c in out["connections"]:
        print(f"  {c['name']}: {c['from']} -> {c['to']}   Q = {f(c['Q_m3h'])} m3/h")
        for e in c["elements"]:
            if e["type"] == "fan":
                s = f"      + {e['name']:<22} gain {f(e['gain_Pa'])} Pa, {f(e['Q_per_fan_m3h'])} m3/h per fan"
            else:
                s = f"      - {e['name']:<22} dp {f(e['dp_Pa'], 2)} Pa"
                if "v_m_s" in e:
                    s += f", v {f(e['v_m_s'], 2)} m/s, K {f(e['K'], 2)}"
            for u in ([e["warning"]] if "warning" in e else []) + e.get("notes", []):
                s += f"   [!] {u}"
            print(s)


def heat(power, dT=None, q=None, T_C=20.0):
    rho, _ = air_properties(T_C)
    if dT is not None:
        return {"power_W": power, "dT_K": dT, "Q_m3h": power / (rho * CP_AIR * dT) * M3H, "rho": rho}
    return {"power_W": power, "Q_m3h": q, "dT_K": power / (rho * CP_AIR * q / M3H), "rho": rho}


def run_tests():
    """Cases with an analytical solution. Exit code 1 on a deviation > 0.5%."""
    rho, _ = air_properties(20.0)
    results = []

    def check(name, got, expected):
        ok = abs(got - expected) <= 0.005 * abs(expected)
        results.append(ok)
        print(f"  {'OK  ' if ok else 'FAIL'} {name}: {got:.4f} (expected {expected:.4f})")

    # 1. opening 100 x 10 mm, Cd 0.61, 5 Pa: Q = Cd A sqrt(2 dp / rho)
    m = {"nodes": {"room": {"p_Pa": 5.0}},
         "connections": [{"from": "room", "to": "outside", "elements": [{"type": "opening", "a_mm": 100, "b_mm": 10}]}]}
    check("opening at 5 Pa [m3/h]", solve_network(m)["connections"][0]["Q_m3h"], 0.61 * 0.001 * math.sqrt(2 * 5 / rho) * M3H)

    # 2. linear fan (100 m3/h, 20 Pa) + resistance dp = 10 Pa at 50 m3/h (quadratic)
    #    20 (1 - Q/100) = 10 (Q/50)^2  ->  Q^2 + 50 Q - 5000 = 0
    m = {"connections": [{"from": "outside", "to": "outside", "elements": [
        {"type": "fan", "curve": [[0, 20], [100, 0]]}, {"type": "resistance", "point": [50, 10]}]}]}
    check("fan operating point [m3/h]", solve_network(m)["connections"][0]["Q_m3h"], (-50 + math.sqrt(2500 + 20000)) / 2)

    # 3. room: supply fan, exhaust through two identical openings -> equal split
    m = {"nodes": {"room": {}}, "connections": [
        {"from": "outside", "to": "room", "elements": [{"type": "fan", "curve": [[0, 30], [120, 0]]}]},
        {"name": "o1", "from": "room", "to": "outside", "elements": [{"type": "opening", "a_mm": 200, "b_mm": 10}]},
        {"name": "o2", "from": "room", "to": "outside", "elements": [{"type": "opening", "a_mm": 200, "b_mm": 10}]}]}
    o = solve_network(m)
    check("split over 2 equal openings [-]", o["connections"][1]["Q_m3h"] / o["connections"][0]["Q_m3h"], 0.5)

    # 4. heat balance: 700 W at dT 8 K, 20 C
    check("700 W / 8 K [m3/h]", heat(700, dT=8)["Q_m3h"], 700 / (rho * CP_AIR * 8) * M3H)

    # 5. buoyancy: two equal openings at h 0 and 2 m, 30 C inside, 0 C outside (neutral plane halfway)
    #    dp at an opening = (rho_out - rho_in) g H / 2
    ro, ri = air_properties(0.0)[0], air_properties(30.0)[0]
    opening = {"type": "opening", "a_mm": 100, "b_mm": 100}
    m = {"air": {"T_C": 0.0}, "nodes": {"room": {"T_C": 30.0}}, "connections": [
        {"from": "outside", "to": "room", "h_m": 0.0, "elements": [opening]},
        {"from": "room", "to": "outside", "h_m": 2.0, "elements": [opening]}]}
    check("buoyancy, flow through the lower opening [m3/h]", solve_network(m)["connections"][0]["Q_m3h"],
          0.61 * 0.01 * math.sqrt(2 * (ro - ri) * G * 1.0 / ro) * M3H)

    # 6. smooth pipe 160 mm, 3 m, 100 m3/h: Darcy with friction_factor (consistency with fluids)
    A = math.pi * 0.16 ** 2 / 4
    v = 100 / M3H / A
    mu = air_properties(20.0)[1]
    fd = fluids.friction_factor(Re=rho * v * 0.16 / mu)
    m = {"connections": [{"from": "outside", "to": "outside", "elements": [
        {"type": "fan", "curve": [[0, 1000], [100, fd * 3 / 0.16 * rho * v * v / 2], [200, -1000]]},
        {"type": "duct", "d_mm": 160, "L_m": 3, "roughness_mm": 0}]}]}
    check("pipe 160 mm, 3 m [m3/h]", solve_network(m)["connections"][0]["Q_m3h"], 100.0)

    print(f"Result: {sum(results)}/{len(results)} OK")
    return all(results)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Airflow: node network, operating point, heat balance")
    sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("network", help="solve a JSON model")
    s.add_argument("model")
    s.add_argument("--json", action="store_true", help="result as JSON")
    c = sp.add_parser("heat", help="flow from power and dT, or dT from power and flow")
    c.add_argument("--power", type=float, required=True, help="W released to the air")
    g = c.add_mutually_exclusive_group(required=True)
    g.add_argument("--dT", type=float, help="K")
    g.add_argument("--q", type=float, help="m3/h")
    c.add_argument("--T", type=float, default=20.0, help="inlet air temperature, C")
    sp.add_parser("test", help="control cases")
    a = ap.parse_args()
    if a.cmd == "test":
        sys.exit(0 if run_tests() else 1)
    if a.cmd == "heat":
        r = heat(a.power, a.dT, a.q, a.T)
        print(f"power {r['power_W']:.0f} W, dT {r['dT_K']:.2f} K, flow {r['Q_m3h']:.1f} m3/h (rho {r['rho']:.3f})")
        return
    with open(a.model, encoding="utf-8") as fh:
        m = json.load(fh)
    out = solve_network(m)
    if a.json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        print_report(out)


if __name__ == "__main__":
    main()
