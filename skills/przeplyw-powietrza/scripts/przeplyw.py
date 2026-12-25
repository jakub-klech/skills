#!/usr/bin/env python3
"""przeplyw.py: przeplyw powietrza w sieci wezlow (pomieszczenia, obudowy, skrzynie, kanaly).

Polecenia: siec <model.json> [--json] | cieplo --moc W (--dT K | --q m3/h) | test
Uruchomienie i wersja fluids: SKILL.md, sekcja "Uruchomienie". Format modelu: sekcja "Model".
Jednostki wejscia: mm, m, m3/h, Pa, W, C.
"""
import argparse
import json
import math
import sys

try:
    import fluids
    from scipy.optimize import root
except ImportError:
    sys.exit("Brak fluids/scipy. Uruchom przez uv wedlug SKILL.md, sekcja Uruchomienie.")

R_POW = 287.05   # J/(kg K), powietrze suche
CP_POW = 1005.0  # J/(kg K)
G = 9.80665      # m/s2
M3H = 3600.0


def wlasciwosci(T_C=20.0, p_Pa=101325.0):
    """Gestosc (gaz doskonaly) i lepkosc dynamiczna (Sutherland) powietrza suchego."""
    T = T_C + 273.15
    return p_Pa / (R_POW * T), 1.458e-6 * T ** 1.5 / (T + 110.4)


def przekroj(s):
    """(A [m2], Dh [m]) z pol: d_mm | a_mm + b_mm | A_mm2 (opcjonalnie Dh_mm)."""
    if s.get("d_mm"):
        D = s["d_mm"] / 1000
        return math.pi * D * D / 4, D
    if s.get("a_mm") and s.get("b_mm"):
        a, b = s["a_mm"] / 1000, s["b_mm"] / 1000
        return a * b, 2 * a * b / (a + b)
    if s.get("A_mm2"):
        A = s["A_mm2"] / 1e6
        return A, (s["Dh_mm"] / 1000 if s.get("Dh_mm") else math.sqrt(4 * A / math.pi))
    raise ValueError(f"brak przekroju (d_mm | a_mm+b_mm | A_mm2): {s}")


def d_rown(A):
    """Srednica rownowazna polu (do stosunku przekrojow w zwezeniach)."""
    return math.sqrt(4 * A / math.pi)


class Element:
    """Element drogi powietrza. dp(Q) = spadek cisnienia [Pa] przy przeplywie Q [m3/s] (znak jak Q).
    Wentylator ma przyrost(Q) zamiast dp."""

    def __init__(self, e, rho, mu):
        self.e, self.rho, self.mu = e, rho, mu
        self.typ = e["typ"]
        self.nazwa = e.get("nazwa", self.typ)
        self.uwagi = []
        t = self.typ
        if t == "wentylator":
            pts = sorted(e["krzywa"])
            n = e.get("liczba", 1)
            r = e.get("skala_obrotow", 1.0)
            self.q = [p[0] / M3H * n * r for p in pts]
            self.g = [p[1] * r * r for p in pts]
            if any(self.g[i + 1] > self.g[i] for i in range(len(self.g) - 1)):
                self.uwagi.append("krzywa ma odcinek rosnacy (obszar niestabilny), punkt pracy moze nie byc jednoznaczny")
            return
        if t == "opor":
            self.Q0 = e["punkt"][0] / M3H
            self.dp0 = e["punkt"][1]
            self.wyk = e.get("wykladnik", 2.0)
            return
        if t in ("zwezenie", "rozszerzenie"):
            A1, _ = przekroj(e["z"])
            A2, _ = przekroj(e["do"])
            self.A1, self.A2 = A1, A2
            self.A, self.Dh = (A2, przekroj(e["do"])[1]) if t == "zwezenie" else (A1, przekroj(e["z"])[1])
        else:
            self.A, self.Dh = przekroj(e)
        if t == "kanal":
            self.L = e["L_m"]
            self.eps = e.get("chropowatosc_mm", 0.0) / 1000
            if "chropowatosc_mm" not in e:
                self.uwagi.append("chropowatosc nie podana, liczone jak gladki")
        elif t == "kolano" and e.get("ksztalt", "luk") == "luk" and "R_do_D" not in e:
            raise ValueError(f"{self.nazwa}: kolano luk wymaga R_do_D")

    def Re(self, v):
        return max(self.rho * v * self.Dh / self.mu, 1e-9)

    def K(self, Q):
        """Wspolczynnik strat odniesiony do predkosci w self.A."""
        e, t = self.e, self.typ
        v = abs(Q) / self.A
        if t == "otwor":
            return 1.0 / e.get("Cd", 0.61) ** 2
        if t == "K":
            return e["K"]
        if t == "kratka":
            f = fluids.round_edge_grill if e.get("krawedz", "ostra") == "zaokraglona" else fluids.square_edge_grill
            return f(e["wolne_pole"])
        if t == "siatka":
            return fluids.square_edge_screen(e["wolne_pole"])
        if t == "wlot":
            if e.get("r_mm"):
                return fluids.entrance_rounded(Di=self.Dh, rc=e["r_mm"] / 1000)
            return fluids.entrance_sharp()
        if t == "wylot":
            return fluids.exit_normal()
        if t == "kanal":
            if v == 0:
                return 0.0
            fd = fluids.friction_factor(Re=self.Re(v), eD=self.eps / self.Dh)
            return fd * self.L / self.Dh
        if t == "kolano":
            Re = self.Re(max(v, 1e-6))
            if e.get("ksztalt", "luk") == "ostre":
                return fluids.bend_miter(angle=e["kat_deg"], Di=self.Dh, Re=Re)
            return fluids.bend_rounded(Di=self.Dh, angle=e["kat_deg"], bend_diameters=e["R_do_D"], Re=Re)
        if t == "zwezenie":
            return fluids.contraction_sharp(Di1=d_rown(self.A1), Di2=d_rown(self.A2), Re=self.Re(max(v, 1e-6)))
        if t == "rozszerzenie":
            return fluids.diffuser_sharp(Di1=d_rown(self.A1), Di2=d_rown(self.A2), Re=self.Re(max(v, 1e-6)))
        raise ValueError(f"nieznany typ elementu: {t}")

    def dp(self, Q):
        if self.typ == "wentylator":
            return 0.0
        if self.typ == "opor":
            return math.copysign(self.dp0 * (abs(Q) / self.Q0) ** self.wyk, Q)
        v = abs(Q) / self.A
        return math.copysign(self.K(Q) * self.rho * v * v / 2, Q)

    def przyrost(self, Q):
        if self.typ != "wentylator":
            return 0.0
        q, g = self.q, self.g
        if Q <= q[0]:
            return g[0]
        for i in range(len(q) - 1):
            if Q <= q[i + 1]:
                return g[i] + (g[i + 1] - g[i]) * (Q - q[i]) / (q[i + 1] - q[i])
        return g[-1] + (g[-1] - g[-2]) * (Q - q[-1]) / (q[-1] - q[-2])

    def raport(self, Q):
        r = {"nazwa": self.nazwa, "typ": self.typ}
        if self.typ == "wentylator":
            r["przyrost_Pa"] = self.przyrost(Q)
            r["Q_na_wentylator_m3h"] = Q * M3H / self.e.get("liczba", 1)
            if Q < self.q[0] or Q > self.q[-1]:
                r["uwaga"] = "punkt pracy poza krzywa (ekstrapolacja)"
            if self.e.get("zrodlo"):
                r["zrodlo"] = self.e["zrodlo"]
        else:
            r["dp_Pa"] = self.dp(Q)
            if self.typ != "opor":
                r["v_m_s"] = abs(Q) / self.A
                r["K"] = self.K(Q)
        if self.uwagi:
            r["uwagi"] = self.uwagi
        return r


class Polaczenie:
    """Szereg elementow miedzy dwoma wezlami. Q > 0 oznacza przeplyw z 'z' do 'do'."""

    def __init__(self, p, rho, mu):
        self.nazwa = p.get("nazwa", f"{p['z']}->{p['do']}")
        self.z, self.do = p["z"], p["do"]
        self.h = p.get("h_m", 0.0)
        self.el = [Element(e, rho, mu) for e in p["elementy"]]
        if not self.el:
            raise ValueError(f"{self.nazwa}: brak elementow")

    def opor(self, Q):
        """Suma spadkow minus przyrosty wentylatorow [Pa]; rosnie z Q."""
        return sum(e.dp(Q) for e in self.el) - sum(e.przyrost(Q) for e in self.el)

    def przeplyw(self, dp_napedowe):
        """Q [m3/s] przy roznicy cisnien dp_napedowe = p_z - p_do na wysokosci polaczenia."""
        lo, hi = -1e-4, 1e-4
        while self.opor(hi) < dp_napedowe:
            hi *= 2
            if hi > 1e3:
                raise RuntimeError(f"{self.nazwa}: brak rozwiazania (przeplyw > 1000 m3/s)")
        while self.opor(lo) > dp_napedowe:
            lo *= 2
            if lo < -1e3:
                raise RuntimeError(f"{self.nazwa}: brak rozwiazania (przeplyw < -1000 m3/s)")
        for _ in range(100):
            mid = (lo + hi) / 2
            if self.opor(mid) < dp_napedowe:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2


def licz_siec(m):
    pw = m.get("powietrze", {})
    T0, p0 = pw.get("T_C", 20.0), pw.get("p_Pa", 101325.0)
    rho, mu = wlasciwosci(T0, p0)
    wezly = {"otoczenie": {"p_Pa": 0.0}}
    wezly.update(m.get("wezly", {}))
    pol = [Polaczenie(p, rho, mu) for p in m["polaczenia"]]
    for p in pol:
        for w in (p.z, p.do):
            if w not in wezly:
                raise ValueError(f"{p.nazwa}: wezel '{w}' nie jest zdefiniowany w 'wezly'")
    stale = {k for k, v in wezly.items() if "p_Pa" in v}
    niewiad = [k for k in wezly if k not in stale]
    rho_w = {k: wlasciwosci(v.get("T_C", T0), p0)[0] for k, v in wezly.items()}

    def cisnienia(x):
        p = {k: wezly[k]["p_Pa"] for k in stale}
        p.update(dict(zip(niewiad, x)))
        return p

    def przeplywy(x):
        p = cisnienia(x)
        # cisnienie na wysokosci h polaczenia, wezly odniesione do poziomu h = 0 (wypor przy roznych T)
        return [pl.przeplyw((p[pl.z] - rho_w[pl.z] * G * pl.h) - (p[pl.do] - rho_w[pl.do] * G * pl.h)) for pl in pol]

    def bilans(x):
        Q = przeplywy(x)
        r = {k: 0.0 for k in niewiad}
        for pl, q in zip(pol, Q):
            if pl.z in r:
                r[pl.z] -= q
            if pl.do in r:
                r[pl.do] += q
        return [r[k] * M3H for k in niewiad]

    if niewiad:
        wyn = root(bilans, [0.0] * len(niewiad), method="hybr", options={"xtol": 1e-12})
        if not wyn.success or max(abs(v) for v in bilans(wyn.x)) > 1e-3:
            wyn = root(bilans, [0.0] * len(niewiad), method="lm")
        x = list(wyn.x)
        blad = max(abs(v) for v in bilans(x))
        if blad > 1e-3:
            raise RuntimeError(f"bilans wezlow nie zbiegl sie (niedomkniecie {blad:.3g} m3/h)")
    else:
        x = []
    p = cisnienia(x)
    Q = przeplywy(x)

    out = {"powietrze": {"T_C": T0, "rho_kg_m3": rho},
           "wezly": {}, "polaczenia": []}
    for k in wezly:
        nap = sum(q if pl.do == k and q > 0 else -q if pl.z == k and q < 0 else 0.0 for pl, q in zip(pol, Q))
        w = {"p_Pa": p[k], "naplyw_m3h": nap * M3H if k not in stale else None}
        moc = wezly[k].get("moc_W")
        if moc is not None and k not in stale:
            w["moc_W"] = moc
            w["dT_powietrza_K"] = moc / (rho * CP_POW * nap) if nap > 0 else None
        out["wezly"][k] = w
    for pl, q in zip(pol, Q):
        out["polaczenia"].append({"nazwa": pl.nazwa, "z": pl.z, "do": pl.do, "Q_m3h": q * M3H,
                                  "elementy": [e.raport(q) for e in pl.el]})
    return out


def f(x, n=1):
    return "-" if x is None else f"{x:.{n}f}"


def drukuj(out):
    pw = out["powietrze"]
    print(f"Powietrze: {f(pw['T_C'])} C, rho {pw['rho_kg_m3']:.3f} kg/m3")
    print("\nWezly:")
    for k, w in out["wezly"].items():
        linia = f"  {k:<16} p = {w['p_Pa']:+.2f} Pa"
        if w["naplyw_m3h"] is not None:
            linia += f"   naplyw {f(w['naplyw_m3h'])} m3/h"
        if "dT_powietrza_K" in w:
            linia += f"   moc {f(w['moc_W'], 0)} W -> dT powietrza {f(w['dT_powietrza_K'])} K"
        print(linia)
    print("\nPolaczenia (Q > 0: z -> do):")
    for p in out["polaczenia"]:
        print(f"  {p['nazwa']}: {p['z']} -> {p['do']}   Q = {f(p['Q_m3h'])} m3/h")
        for e in p["elementy"]:
            if e["typ"] == "wentylator":
                s = f"      + {e['nazwa']:<22} przyrost {f(e['przyrost_Pa'])} Pa, {f(e['Q_na_wentylator_m3h'])} m3/h na sztuke"
            else:
                s = f"      - {e['nazwa']:<22} dp {f(e['dp_Pa'], 2)} Pa"
                if "v_m_s" in e:
                    s += f", v {f(e['v_m_s'], 2)} m/s, K {f(e['K'], 2)}"
            for u in ([e["uwaga"]] if "uwaga" in e else []) + e.get("uwagi", []):
                s += f"   [!] {u}"
            print(s)


def cieplo(moc, dT=None, q=None, T_C=20.0):
    rho, _ = wlasciwosci(T_C)
    if dT is not None:
        return {"moc_W": moc, "dT_K": dT, "Q_m3h": moc / (rho * CP_POW * dT) * M3H, "rho": rho}
    return {"moc_W": moc, "Q_m3h": q, "dT_K": moc / (rho * CP_POW * q / M3H), "rho": rho}


def testy():
    """Przypadki z rozwiazaniem analitycznym. Kod wyjscia 1 przy rozbieznosci > 0,5%."""
    rho, _ = wlasciwosci(20.0)
    wyniki = []

    def sprawdz(nazwa, dostal, oczek):
        ok = abs(dostal - oczek) <= 0.005 * abs(oczek)
        wyniki.append(ok)
        print(f"  {'OK ' if ok else 'BLAD'} {nazwa}: {dostal:.4f} (oczekiwane {oczek:.4f})")

    # 1. otwor 100 x 10 mm, Cd 0,61, 5 Pa: Q = Cd A sqrt(2 dp / rho)
    m = {"wezly": {"pokoj": {"p_Pa": 5.0}},
         "polaczenia": [{"z": "pokoj", "do": "otoczenie", "elementy": [{"typ": "otwor", "a_mm": 100, "b_mm": 10}]}]}
    sprawdz("otwor 5 Pa [m3/h]", licz_siec(m)["polaczenia"][0]["Q_m3h"], 0.61 * 0.001 * math.sqrt(2 * 5 / rho) * M3H)

    # 2. wentylator liniowy (100 m3/h, 20 Pa) + opor dp = 10 Pa przy 50 m3/h (kwadratowy)
    #    20 (1 - Q/100) = 10 (Q/50)^2  ->  Q^2 + 50 Q - 5000 = 0
    m = {"polaczenia": [{"z": "otoczenie", "do": "otoczenie", "elementy": [
        {"typ": "wentylator", "krzywa": [[0, 20], [100, 0]]}, {"typ": "opor", "punkt": [50, 10]}]}]}
    sprawdz("punkt pracy wentylatora [m3/h]", licz_siec(m)["polaczenia"][0]["Q_m3h"], (-50 + math.sqrt(2500 + 20000)) / 2)

    # 3. pokoj: nawiew wentylatorem, wywiew dwoma identycznymi otworami -> rowny podzial
    m = {"wezly": {"pokoj": {}}, "polaczenia": [
        {"z": "otoczenie", "do": "pokoj", "elementy": [{"typ": "wentylator", "krzywa": [[0, 30], [120, 0]]}]},
        {"nazwa": "o1", "z": "pokoj", "do": "otoczenie", "elementy": [{"typ": "otwor", "a_mm": 200, "b_mm": 10}]},
        {"nazwa": "o2", "z": "pokoj", "do": "otoczenie", "elementy": [{"typ": "otwor", "a_mm": 200, "b_mm": 10}]}]}
    o = licz_siec(m)
    sprawdz("podzial na 2 rowne otwory [-]", o["polaczenia"][1]["Q_m3h"] / o["polaczenia"][0]["Q_m3h"], 0.5)

    # 4. bilans cieplny: 700 W przy dT 8 K, 20 C
    sprawdz("700 W / 8 K [m3/h]", cieplo(700, dT=8)["Q_m3h"], 700 / (rho * CP_POW * 8) * M3H)

    # 5. wypor: dwa rowne otwory na h 0 i 2 m, w srodku 30 C, na zewnatrz 0 C (obojetna plaszczyzna w polowie)
    #    dp na otworze = (rho_z - rho_w) g H / 2
    rz, rw = wlasciwosci(0.0)[0], wlasciwosci(30.0)[0]
    otw = {"typ": "otwor", "a_mm": 100, "b_mm": 100}
    m = {"powietrze": {"T_C": 0.0}, "wezly": {"pokoj": {"T_C": 30.0}}, "polaczenia": [
        {"z": "otoczenie", "do": "pokoj", "h_m": 0.0, "elementy": [otw]},
        {"z": "pokoj", "do": "otoczenie", "h_m": 2.0, "elementy": [otw]}]}
    sprawdz("wypor, przeplyw dolnym otworem [m3/h]", licz_siec(m)["polaczenia"][0]["Q_m3h"],
            0.61 * 0.01 * math.sqrt(2 * (rz - rw) * G * 1.0 / rz) * M3H)

    # 6. rura gladka 160 mm, 3 m, 100 m3/h: Darcy z friction_factor (spojnosc z fluids)
    A = math.pi * 0.16 ** 2 / 4
    v = 100 / M3H / A
    mu = wlasciwosci(20.0)[1]
    fd = fluids.friction_factor(Re=rho * v * 0.16 / mu)
    m = {"polaczenia": [{"z": "otoczenie", "do": "otoczenie", "elementy": [
        {"typ": "wentylator", "krzywa": [[0, 1000], [100, fd * 3 / 0.16 * rho * v * v / 2], [200, -1000]]},
        {"typ": "kanal", "d_mm": 160, "L_m": 3, "chropowatosc_mm": 0}]}]}
    sprawdz("rura 160 mm, 3 m [m3/h]", licz_siec(m)["polaczenia"][0]["Q_m3h"], 100.0)

    print(f"Wynik: {sum(wyniki)}/{len(wyniki)} OK")
    return all(wyniki)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Przeplyw powietrza: siec wezlow, punkt pracy, bilans cieplny")
    sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("siec", help="policz model JSON")
    s.add_argument("model")
    s.add_argument("--json", action="store_true", help="wynik jako JSON")
    c = sp.add_parser("cieplo", help="przeplyw na moc i dT albo dT na moc i przeplyw")
    c.add_argument("--moc", type=float, required=True, help="W oddane do powietrza")
    g = c.add_mutually_exclusive_group(required=True)
    g.add_argument("--dT", type=float, help="K")
    g.add_argument("--q", type=float, help="m3/h")
    c.add_argument("--T", type=float, default=20.0, help="temperatura powietrza na wlocie, C")
    sp.add_parser("test", help="przypadki kontrolne")
    a = ap.parse_args()
    if a.cmd == "test":
        sys.exit(0 if testy() else 1)
    if a.cmd == "cieplo":
        r = cieplo(a.moc, a.dT, a.q, a.T)
        print(f"moc {r['moc_W']:.0f} W, dT {r['dT_K']:.2f} K, przeplyw {r['Q_m3h']:.1f} m3/h (rho {r['rho']:.3f})")
        return
    with open(a.model, encoding="utf-8") as fh:
        m = json.load(fh)
    out = licz_siec(m)
    if a.json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        drukuj(out)


if __name__ == "__main__":
    main()
