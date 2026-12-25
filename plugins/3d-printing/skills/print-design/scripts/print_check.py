#!/usr/bin/env python3
"""Printability gate for parts placed for printing (STL, Z axis up, bed at z = 0).

Usage:
  python print_check.py part.stl [part2.stl ...] --layer 0.30 --nozzle 0.6
         [--first-layer 0.30] [--line 0.62] [--bed 256x256x256] [--density 1.24]
         [--thresholds thresholds.json] [--json result.json] [--threemf file.3mf]

Implemented checks: K01 print volume, K02 first layer islands, K03 features thinner
than a layer, K04 overhangs, K05 bridge versus cantilever, K06 ceilings of holes from the bed,
K07 skins, K08 thicknesses versus layer, K09 detail versus nozzle, K10 slenderness, K15 mass,
K16 names in 3MF, and with an assembly description (--assembly) K11 collisions, K12 assembly
path, K13 usable zone, K14 Gridfinity. Without an assembly description K11-K14 have the status
NOT_RUN: that is not a PASS.

Thresholds are data (thresholds.json next to the script), not constants in the code.
Exit code: 0 = no FAIL, 1 = there is a FAIL, 2 = input error.
"""
import argparse, json, math, os, sys, time, zipfile, re
import numpy as np
import trimesh
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union
from scipy import ndimage
from PIL import Image, ImageDraw

PX = 0.1  # mm per raster pixel


def load_thresholds(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def section(mesh, z):
    """Section of the mesh at height z as a shapely geometry (or None)."""
    try:
        sec = mesh.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    except Exception:
        return None
    if sec is None:
        return None
    p2, T = sec.to_2D()
    polys = [p for p in p2.polygons_full if p is not None and p.area > 1e-4]
    if not polys:
        return None
    from shapely import affinity
    # to_2D shifts the frame: go back to bed coordinates
    a, b, d, e = T[0, 0], T[0, 1], T[1, 0], T[1, 1]
    xo, yo = T[0, 3], T[1, 3]
    polys = [affinity.affine_transform(p, [a, b, d, e, xo, yo]) for p in polys]
    return unary_union(polys).buffer(0)


def poly_list(g):
    if g is None or g.is_empty:
        return []
    if isinstance(g, Polygon):
        return [g]
    if isinstance(g, MultiPolygon):
        return list(g.geoms)
    return [p for p in getattr(g, "geoms", []) if isinstance(p, Polygon)]


def raster(g, x0, y0, w, h):
    img = Image.new("1", (w, h), 0)
    dr = ImageDraw.Draw(img)
    for p in poly_list(g):
        dr.polygon([((x - x0) / PX, (y - y0) / PX) for x, y in p.exterior.coords], fill=1)
        for r in p.interiors:
            dr.polygon([((x - x0) / PX, (y - y0) / PX) for x, y in r.coords], fill=0)
    return np.array(img, dtype=bool)


def _span_rows(state):
    """state: 0 outside the layer, 1 unsupported, 2 supported. Returns the span in pixels
    along rows for unsupported pixels (inf when one side has no support
    before leaving the layer)."""
    h, w = state.shape
    idx = np.broadcast_to(np.arange(w), (h, w))
    def to_left(s):
        last_s = np.maximum.accumulate(np.where(s == 2, idx, -1), axis=1)
        last_0 = np.maximum.accumulate(np.where(s == 0, idx, -1), axis=1)
        d = (idx - last_s).astype(float)
        d[(last_s < 0) | (last_0 > last_s)] = np.inf
        return d
    dist_l = to_left(state)
    dist_r = to_left(state[:, ::-1])[:, ::-1]
    return dist_l + dist_r


def spans(state):
    """Smallest span (px) over 4 directions: 0, 90, 45, 135 degrees."""
    s0 = _span_rows(state)
    s90 = _span_rows(state.T).T
    result = np.minimum(s0, s90)
    rot = ndimage.rotate(state, 45, order=0, reshape=True, mode="constant", cval=0)
    for arr in (_span_rows(rot), _span_rows(rot.T).T):
        fin = np.where(np.isfinite(arr), arr, 1e9)
        back = ndimage.rotate(fin, -45, order=0, reshape=True, mode="constant", cval=1e9)
        cy, cx = (np.array(back.shape) - np.array(state.shape)) // 2
        back = back[cy:cy + state.shape[0], cx:cx + state.shape[1]]
        back = np.where(back >= 1e8, np.inf, back)
        result = np.minimum(result, back)
    return result


def load_model(path):
    """Returns (merged mesh in mm, list of parts (name, zmin, zmax, area_xy)).
    trimesh reads 3MF in meters: converted to mm. A 3MF may be saved with a bed offset."""
    sc = trimesh.load(path)
    parts = []
    if isinstance(sc, trimesh.Scene):
        geo = list(sc.geometry.items())
        meshes = sc.dump() if not hasattr(sc, "to_geometry") else [g for g in sc.dump()]
        m = None
        if len(meshes) > 1:
            try:  # parts of one object overlap (color inlays): the union of the solids counts
                m = trimesh.boolean.union(list(meshes), engine="manifold")
            except Exception:
                m = None
        if m is None or len(m.faces) == 0:
            m = trimesh.util.concatenate(list(meshes))
    else:
        m = sc; geo = []
    scale = 1.0
    if path.lower().endswith(".3mf") and max(m.extents) < 2.0:
        scale = 1000.0
        m.apply_scale(scale)
    if path.lower().endswith(".3mf") and abs(m.bounds[0][2]) > 0.05:
        m.apply_translation([0, 0, -m.bounds[0][2]])
    if len(geo) > 1:
        for n, g in geo:
            b = g.bounds * scale
            parts.append((n, float(b[0][2]), float(b[1][2]), float((b[1][0] - b[0][0]) * (b[1][1] - b[0][1]))))
    return m, parts


class LazySections:
    def __init__(self, mesh, zs):
        self.m, self.zs, self.c = mesh, zs, {}
    def __len__(self):
        return len(self.zs)
    def __getitem__(self, i):
        if i < 0:
            i += len(self.zs)
        if i not in self.c:
            self.c[i] = section(self.m, self.zs[i])
        return self.c[i]


def similar(P, D):
    """Cheap test: the sections of two layers are practically identical (vertical walls)."""
    if P is None or D is None:
        return False
    if abs(P.area - D.area) > 1e-3:
        return False
    return all(abs(x - y) < 1e-4 for x, y in zip(P.bounds, D.bounds)) and abs(P.length - D.length) < 1e-3


def analyze(path, a, thresholds):
    m, parts = load_model(path)
    results = []
    t0 = time.time()
    def stage(n):
        if a.timing:
            print(f"   [{n}: {time.time() - t0:.1f} s]", file=sys.stderr)
    def add(k, status, description, **kw):
        results.append(dict(check=k, status=status, description=description, **kw))
    h, h1, lw = a.layer, a.first_layer, a.line
    (x0, y0, z0), (x1, y1, z1) = m.bounds
    # K01
    px, py, pz = a.bed
    if z0 < -0.05 or abs(z0) > 0.05:
        add("K01", "FAIL", f"the part does not sit on the bed: z min = {z0:.2f}")
    if (x1 - x0) > px or (y1 - y0) > py or (z1 - z0) > pz:
        add("K01", "FAIL", f"size {x1-x0:.1f} x {y1-y0:.1f} x {z1-z0:.1f} exceeds the print volume {px:g} x {py:g} x {pz:g}")
    else:
        margin = min(px - (x1 - x0), py - (y1 - y0)) / 2
        st = "WARN" if margin < thresholds["K01_margin_warn_mm"] else "PASS"
        add("K01", st, f"size {x1-x0:.1f} x {y1-y0:.1f} x {z1-z0:.1f}, margin per side {margin:.1f} mm")
    # layers: mid-heights
    zs = [h1 / 2]
    z = h1 + h / 2
    while z < z1:
        zs.append(z); z += h
    layers = LazySections(m, zs)  # sections are computed on first use
    def wanted(*k):
        return not a.only or any(x in a.only for x in k)
    def skipped(*k):
        for x in k:
            add(x, "SKIPPED", "switched off by --only: this is not a PASS")
    # K02 first layer islands
    w1 = layers[0]
    islands = poly_list(w1)
    bad = []; weak = []
    for p in islands:
        er = p.buffer(-thresholds["K02_min_width_lines"] * lw / 2)
        mrr = p.minimum_rotated_rectangle
        xs, ys = mrr.exterior.coords.xy
        sides = sorted([math.dist((xs[i], ys[i]), (xs[i + 1], ys[i + 1])) for i in range(2)])
        narrow, short = er.is_empty, sides[1] < thresholds["K02_min_length_mm"]
        entry = (round(p.centroid.x, 1), round(p.centroid.y, 1), round(sides[0], 2), round(sides[1], 2))
        if narrow and short:
            bad.append(entry)
        elif narrow or short:
            weak.append(entry)
    tall = (z1 - z0) > thresholds["K02_min_part_height_mm"]
    if not islands:
        add("K02", "FAIL", "no section at the first layer")
    elif bad and tall:
        add("K02", "FAIL", f"{len(bad)} of {len(islands)} first layer islands are both too narrow and too short (x, y, width, length): {bad[:8]}")
    elif (bad or weak) and tall:
        add("K02", "WARN", f"{len(bad) + len(weak)} of {len(islands)} first layer islands are too narrow or too short, one condition (x, y, width, length): {(bad + weak)[:8]}")
    else:
        add("K02", "PASS", f"first layer islands: {len(islands)}")
    # K03 features thinner than a layer (first 3 layers): the mid-section versus sections near the bottom and top of the layer
    k03 = []; k03w = []
    bottom = 0.0
    for i in range(min(3, len(zs))):
        th = h1 if i == 0 else h
        s_mid = layers[i]
        for zz, neighbor in ((bottom + 0.02, i - 1), (bottom + th - 0.02, i + 1)):
            s = section(m, zz)
            if s is None or s_mid is None:
                continue
            # a feature that exists near the layer boundary but not in the middle of this or the neighboring
            # layer: the slicer will lose it
            diff = s.difference(s_mid)
            if 0 <= neighbor < len(layers) and layers[neighbor] is not None:
                diff = diff.difference(layers[neighbor])
            diff = diff.buffer(-lw * 0.25)
            if diff.area > thresholds["K03_diff_mm2"]:
                k03.append((i + 1, round(zz, 2), round(diff.area, 1)))
            # a recess shallower than a layer: it will disappear (eroding by a full line skips chamfers and fillets)
            recess = s_mid.difference(s).buffer(-lw)
            if recess.area > thresholds["K03_diff_mm2"]:
                k03w.append((i + 1, round(zz, 2), round(recess.area, 1)))
        bottom += th
    thin_parts = [(n, round(zb - za, 3), round(za, 2)) for n, za, zb, area in parts
                  if (zb - za) < (h1 if za < h1 else h) - 1e-6 and za < h1 + 2 * h and area > 1.0]
    if thin_parts:
        add("K03", "FAIL", f"3MF parts thinner than a layer in the first 3 layers (name, thickness mm, z): {thin_parts[:6]}")
    if k03:
        add("K03", "FAIL", f"the geometry changes inside a layer (layer, z, difference mm2): {k03[:6]}")
    if k03w:
        add("K03", "WARN", f"a recess shallower than a layer will disappear in print (layer, z, area mm2): {k03w[:6]}")
    if not k03 and not thin_parts and not k03w:
        add("K03", "PASS", "no features thinner than a layer in the first 3 layers")
    # K04, K05, K06
    bridge_sum = 0.0; max_span = 0.0; max_cant = 0.0; max_ring = 0.0; max_void = 0.0
    places = {"bridge": None, "cant": None, "ring": None, "void": None}; overhang_area = 0.0
    for i in (range(1, len(zs)) if wanted("K04", "K05", "K06") else ()):
        P, D = layers[i], layers[i - 1]
        if P is None or similar(P, D):
            continue
        S = D.buffer(lw / 2) if D is not None else None
        U = P if S is None else P.difference(S)
        U = U.buffer(-0.02).buffer(0.02)
        if U.is_empty or U.area < 0.05:
            continue
        overhang_area += U.area
        bx0, by0, bx1, by1 = U.bounds
        margin_mm = thresholds["K05_raster_margin_mm"]
        gx0, gy0 = bx0 - margin_mm, by0 - margin_mm
        gw, gh = int((bx1 - bx0 + 2 * margin_mm) / PX) + 1, int((by1 - by0 + 2 * margin_mm) / PX) + 1
        if gw * gh > 40_000_000:
            add("K05", "WARN", f"z {zs[i]:.2f}: the overhang area is too large for the raster, skipped"); continue
        rp = raster(P, gx0, gy0, gw, gh)
        rs = raster(P.intersection(S), gx0, gy0, gw, gh) if S is not None else np.zeros_like(rp)
        state = np.where(rp, np.where(rs, 2, 1), 0).astype(np.int8)
        unsup = state == 1
        if not unsup.any():
            continue
        sp = spans(state) * PX
        distance = ndimage.distance_transform_edt(state != 2) * PX + lw / 2  # from the edge of the layer below
        # void width: diameter of the circle inscribed in the layer area with no material underneath
        # (P minus D, no buffer); a 3.8 mm void between the corners of 4 feet once passed as a short bridge span
        if D is not None:
            V = P.difference(D)
            if thresholds.get("K05_void_only_under_skin", False) and i + 2 < len(zs):
                # only a void covered by a skin of at most 2 layers (air above it in layer i+2);
                # the ceiling of a magnet pocket under solid material stays with the span criterion
                G2 = layers[i + 2]
                V = V if G2 is None else V.difference(G2)
            rb = raster(V, gx0, gy0, gw, gh)
            if rb.any():
                ed = ndimage.distance_transform_edt(rb) * PX
                void_w = float(2 * ed.max())
                if void_w > max_void:
                    max_void = void_w; yy, xx = np.unravel_index(np.argmax(ed), ed.shape)
                    places["void"] = (float(round(zs[i], 2)), float(round(gx0 + xx * PX, 1)), float(round(gy0 + yy * PX, 1)))
        bridge = unsup & np.isfinite(sp)
        cant = unsup & ~np.isfinite(sp)
        if bridge.any():
            span_max = float(sp[bridge].max())
            flat = bridge & (sp >= thresholds["K05_bridge_min_span_mm"])
            bridge_sum += flat.sum() * PX * PX
            if span_max > max_span:
                max_span = span_max; yy, xx = np.unravel_index(np.argmax(np.where(bridge, sp, 0)), sp.shape)
                places["bridge"] = (float(round(zs[i], 2)), float(round(gx0 + xx * PX, 1)), float(round(gy0 + yy * PX, 1)))
        if cant.any():
            # K06: a cantilever at a hole of the layer (ring ceiling)
            # ring = a cantilever lying over a closed void of the layer below (a hole or counterbore)
            # and touching a hole of this layer
            def holes(g):
                r = [Polygon(x) for p in poly_list(g) for x in p.interiors]
                return unary_union(r) if r else None
            holes_p, holes_d = holes(P), holes(D)
            near_hole = np.zeros_like(cant)
            if holes_p is not None and holes_d is not None and not holes_p.is_empty and not holes_d.is_empty:
                ro = raster(holes_p.buffer(lw), gx0, gy0, gw, gh)
                rd = raster(holes_d.buffer(0.05), gx0, gy0, gw, gh)
                labels, n = ndimage.label(cant)
                for e in range(1, n + 1):
                    k = labels == e
                    if (ro & k).any() and (rd & k).sum() >= 0.8 * k.sum():
                        near_hole |= k
            for mask, key_ in ((cant & near_hole, "ring"), (cant & ~near_hole, "cant")):
                if mask.any():
                    d = float(distance[mask].max())
                    cur = max_ring if key_ == "ring" else max_cant
                    if d > cur:
                        yy, xx = np.unravel_index(np.argmax(np.where(mask, distance, 0)), distance.shape)
                        places[key_] = (float(round(zs[i], 2)), float(round(gx0 + xx * PX, 1)), float(round(gy0 + yy * PX, 1)))
                        if key_ == "ring": max_ring = d
                        else: max_cant = d
    stage("K04-K06")
    if not wanted("K04", "K05", "K06"):
        skipped("K04", "K05", "K06")
    else:
      add("K04", "PASS" if overhang_area < 1 else "WARN", f"total overhang area above about 45 degrees: {overhang_area/100:.1f} cm2")
      cant_lines = max_cant / lw
      if cant_lines > thresholds["K05_cantilever_fail_lines"]:
          add("K05", "FAIL", f"unsupported cantilever: reach {max_cant:.2f} mm ({cant_lines:.1f} lines)", location=places["cant"])
      elif cant_lines > thresholds["K05_cantilever_warn_lines"]:
          add("K05", "WARN", f"unsupported cantilever: reach {max_cant:.2f} mm ({cant_lines:.1f} lines)", location=places["cant"])
      if max_span > thresholds["K05_span_fail_mm"]:
          add("K05", "FAIL", f"bridge with a span of {max_span:.1f} mm (threshold {thresholds['K05_span_fail_mm']} mm)", location=places["bridge"])
      if max_void > thresholds["K05_void_fail_mm"]:
          add("K05", "FAIL", f"unsupported void {max_void:.2f} mm wide (inscribed circle; threshold {thresholds['K05_void_fail_mm']} mm)", location=places["void"])
      elif max_void > thresholds["K05_void_warn_lines"] * lw:
          add("K05", "WARN", f"unsupported void {max_void:.2f} mm wide ({max_void / lw:.1f} lines; inscribed circle)", location=places["void"])
      if bridge_sum / 100 > thresholds["K05_bridges_warn_cm2"]:
          add("K05", "WARN", f"total flat bridges {bridge_sum/100:.1f} cm2 (threshold {thresholds['K05_bridges_warn_cm2']} cm2)", location=places["bridge"])
      if not any(w["check"] == "K05" for w in results):
          add("K05", "PASS", f"longest span {max_span:.1f} mm, longest cantilever {max_cant:.2f} mm, widest void {max_void:.2f} mm, flat bridges {bridge_sum/100:.1f} cm2")
      ring_lines = max_ring / lw
      if ring_lines > thresholds["K06_ring_fail_lines"]:
          add("K06", "FAIL", f"flat ceiling over a hole or counterbore of the layer below: ring {max_ring:.2f} mm ({ring_lines:.1f} lines)", location=places["ring"])
      else:
          add("K06", "PASS", f"ceilings at holes: largest ring {max_ring:.2f} mm")
    # K07 skins: material 1 or 2 layers thick with air below and above (without the first layer, that is K03)
    skin1 = skin2 = 0.0; l1 = []; l2 = []
    def core(g):
        return g.buffer(-lw / 2) if g is not None and not g.is_empty else None
    for i in (range(1, len(zs) - 1) if wanted("K07") else ()):
        P, D = layers[i], layers[i - 1]
        if P is None or D is None or similar(P, D):
            continue
        underside = P.difference(D.buffer(0.01))
        if underside.is_empty or underside.area < 0.5:
            continue
        for k, name_ in ((1, "skin1"), (2, "skin2")):
            if i + k >= len(zs):
                continue
            G = layers[i + k]
            topside = underside if G is None else underside.difference(G.buffer(0.01))
            if k == 2 and layers[i + 1] is not None:
                topside = topside.intersection(layers[i + 1])
            r = core(topside)
            if r is not None and not r.is_empty and r.area > 0:
                for q in poly_list(r):
                    entry = (round(q.area, 1), float(round(zs[i], 2)), round(q.centroid.x, 1), round(q.centroid.y, 1))
                    if k == 1:
                        skin1 += q.area; l1.append(entry)
                    else:
                        skin2 += q.area; l2.append(entry)
    if wanted("K07") and len(zs) > 2 and layers[0] is not None:
        g1, g2 = layers[1], layers[2]
        d1 = core(layers[0] if g1 is None else layers[0].difference(g1.buffer(0.01)))
        for q in poly_list(d1):
            skin1 += q.area; l1.append((round(q.area, 1), float(round(zs[0], 2)), round(q.centroid.x, 1), round(q.centroid.y, 1)))
        if g1 is not None:
            common12 = layers[0].intersection(g1)
            d2 = core(common12 if g2 is None else common12.difference(g2.buffer(0.01)))
            for q in poly_list(d2):
                skin2 += q.area; l2.append((round(q.area, 1), float(round(zs[0], 2)), round(q.centroid.x, 1), round(q.centroid.y, 1)))
    stage("K07")
    if not wanted("K07"):
        skipped("K07")
    elif skin1 > thresholds["K07_min_area_mm2"]:
        add("K07", "FAIL", f"skin 1 layer thick (void above and below, or a pocket floor at the bed): {skin1:.1f} mm2; largest (area, z, x, y): {sorted(l1, reverse=True)[:6]}")
    elif skin2 > thresholds["K07_min_area_mm2"]:
        add("K07", "WARN", f"skin 2 layers thick (void above and below, or a pocket floor at the bed): {skin2:.1f} mm2; largest (area, z, x, y): {sorted(l2, reverse=True)[:6]}")
    else:
        add("K07", "PASS", "no skins thinner than 3 layers")
    # K09 detail versus nozzle and K10 slenderness: every n-th layer
    step = max(1, int(round(thresholds["K09_every_mm"] / h)), int(math.ceil(len(zs) / thresholds["K09_max_samples"])))
    thin = 0.0; grooves = 0.0; edges = 0.0; p_thin = p_groove = p_edge = None
    thicknesses = thresholds["K10_thicknesses_mm"]; counts = {g: 0 for g in thicknesses}
    for i in (range(1, len(zs), step) if wanted("K09", "K10") else ()):
        P = layers[i]
        if P is None:
            continue
        P = P.simplify(0.01)
        r = 0.48 * lw
        detail = P.difference(P.buffer(-r).buffer(r * 1.02)).buffer(-0.03)
        if not detail.is_empty and detail.area > 0.3:
            # a persistent detail (thin wall, rib, lettering) is also 2 layers lower or higher;
            # a sharp edge of a chamfer or fillet lasts 1-2 layers and goes to K09 as a WARN
            persistent = False
            for j in (i - 2, i + 2):
                if 0 <= j < len(zs) and layers[j] is not None:
                    Q = layers[j].simplify(0.01)
                    dq = Q.difference(Q.buffer(-r).buffer(r * 1.02)).buffer(-0.03)
                    if not dq.is_empty and detail.intersection(dq.buffer(0.15)).area > 0.3:
                        persistent = True
            if persistent:
                thin = max(thin, detail.area); p_thin = p_thin or (float(round(zs[i], 2)), round(detail.centroid.x, 1), round(detail.centroid.y, 1))
            else:
                edges = max(edges, detail.area); p_edge = p_edge or (float(round(zs[i], 2)), round(detail.centroid.x, 1), round(detail.centroid.y, 1))
        rr = 0.6 * lw
        gap = P.buffer(rr).buffer(-rr * 1.02).difference(P).buffer(-0.03)
        if not gap.is_empty and gap.area > 0.3:
            grooves = max(grooves, gap.area); p_groove = p_groove or (float(round(zs[i], 2)), round(gap.centroid.x, 1), round(gap.centroid.y, 1))
        for g in thicknesses:
            thin_wall = P.difference(P.buffer(-g / 2).buffer(g / 2 * 1.02))
            if thin_wall.area > thresholds["K10_min_area_mm2"]:
                counts[g] += step
    stage("K09-K10")
    if not wanted("K09", "K10"):
        skipped("K09", "K10")
    elif thin > thresholds["K09_min_area_mm2"]:
        add("K09", "WARN", f"detail narrower than the {lw} mm line: up to {thin:.1f} mm2 in a layer (looks, not printability)", location=p_thin)
    elif edges > thresholds["K09_min_area_mm2"]:
        add("K09", "WARN", f"edge narrower than a line on 1-2 layers (sharp edge of a chamfer or fillet): up to {edges:.1f} mm2 in a layer", location=p_edge)
    elif grooves > thresholds["K09_min_area_mm2"]:
        add("K09", "WARN", f"gaps narrower than 1.2 lines (they may fuse): up to {grooves:.1f} mm2 in a layer", location=p_groove)
    else:
        add("K09", "PASS", "no details narrower than a line")
    slender = [] if not wanted("K09", "K10") else [(g, counts[g] * h, counts[g] * h / g) for g in thicknesses if counts[g] * h / g > thresholds["K10_slenderness_warn"]]
    if slender:
        g, height, st = slender[0]
        add("K10", "WARN", f"walls thinner than {g} mm over a height of about {height:.0f} mm (slenderness {st:.0f}); check the free end on the model")
    elif wanted("K09", "K10"):
        add("K10", "PASS", "no tall thin walls")
    # K08 thicknesses versus layer: flat horizontal faces pointing up
    fn = m.face_normals; fa = m.area_faces
    up = fn[:, 2] > 0.999
    zc = m.triangles_center[:, 2]
    k08 = []
    if up.any():
        zr = np.round(zc[up], 2)
        for zz in np.unique(zr):
            area = fa[up][zr == zz].sum()
            if area < thresholds["K08_min_area_mm2"] or zz < h1 - 1e-6:
                continue
            n = (zz - h1) / h
            if abs(n - round(n)) > thresholds["K08_tolerance_layers"]:
                k08.append((float(zz), round(float(area), 0)))
    if k08:
        add("K08", "WARN", f"flat surfaces off the layer grid (z, area mm2): {k08[:8]}")
    else:
        add("K08", "PASS", "flat surfaces at multiples of the layer")
    # K15
    volume = abs(m.volume) / 1000.0
    add("K15", "INFO", f"volume {volume:.1f} cm3, mass of the solid body {volume * a.density:.0f} g, watertight: {bool(m.is_watertight)}")
    return results


def _mesh(path):
    return load_model(path)[0]


def _common_volume(a_, b_):
    try:
        w = trimesh.boolean.intersection([a_, b_], engine="manifold")
        return abs(float(w.volume)) if len(w.faces) else 0.0
    except Exception:
        return float("nan")


def rounded_square(cx, cy, side, r):
    from shapely.geometry import box
    return box(cx - side / 2 + r, cy - side / 2 + r, cx + side / 2 - r, cy + side / 2 - r).buffer(r, 32)


def check_assembly(path, thresholds):
    """K11 collisions, K12 assembly path, K13 usable zone, K14 Gridfinity according to the assembly description (JSON).
    File paths in the description are relative to its folder. Format: references/tools.md."""
    with open(path, encoding="utf-8") as f:
        z = json.load(f)
    base_dir = os.path.dirname(os.path.abspath(path))
    def sc(p):
        return p if os.path.isabs(p) else os.path.join(base_dir, p)
    results = []
    def add(k, status, description, **kw):
        results.append(dict(check=k, status=status, description=description, **kw))
    solids = {n: _mesh(sc(d["file"])) for n, d in z.get("parts", {}).items()}
    # K11
    for pair in z.get("collision_pairs", []):
        an, bn = pair["a"], pair["b"]
        v = _common_volume(solids[an], solids[bn])
        if not (v == v):
            add("K11", "FAIL", f"{an} + {bn}: the common volume cannot be computed (mesh not watertight?)"); continue
        st = "FAIL" if v > thresholds["K11_fail_mm3"] else "PASS"
        add("K11", st, f"{an} + {bn}: common volume {v:.2f} mm3 when assembled")
        clearance = pair.get("clearance_mm")
        if clearance is not None:  # negative control: a shift by the clearance + 0.1 must give a collision
            hits = 0
            for direction in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
                k = solids[an].copy(); k.apply_translation(np.array(direction) * (clearance + 0.1))
                if _common_volume(k, solids[bn]) > 0.01:
                    hits += 1
            if hits == 0:
                add("K11", "FAIL", f"{an} + {bn}: the negative control detects nothing (a shift by {clearance + 0.1:.2f} mm in 6 directions without a collision): the bodies do not touch or the frame is wrong")
            else:
                add("K11", "PASS", f"{an} + {bn}: the negative control detects a collision in {hits} of 6 directions")
    # K12
    for move in z.get("assembly", []):
        r, s = move["moving"], move["fixed"]
        d = np.array(move["insert_direction"], float); d /= np.linalg.norm(d)
        travel = float(move["travel_mm"]); bad = []
        for tt in (0.0, 0.25, 0.5, 0.75):
            k = solids[r].copy(); k.apply_translation(-d * travel * (1 - tt))
            v = _common_volume(k, solids[s])
            if v > thresholds["K11_fail_mm3"] or not (v == v):
                bad.append((int(tt * 100), round(v, 2)))
        if bad:
            add("K12", "FAIL", f"{r} inserted into {s} along {move['insert_direction']}: collision on the path (percent of the path, mm3): {bad}")
        else:
            add("K12", "PASS", f"{r} inserted into {s} along {move['insert_direction']}: {travel:g} mm path without a collision")
    # K13
    for uz in z.get("usable_zone", []):
        m = _mesh(sc(uz["file"]))
        d = np.array(uz["insert_direction"], float); d /= np.linalg.norm(d)
        lo, hi = np.array(uz["min"], float), np.array(uz["max"], float)
        c = m.triangles_center
        w = np.all((c >= lo) & (c <= hi), axis=1) & (m.face_normals @ d < -thresholds["K13_cos_front"])
        if not w.any():
            add("K13", "PASS", f"{uz['file']}: no faces perpendicular to the insert direction in the zone"); continue
        # clusters of adjacent faces: the size of the front in the plane perpendicular to the direction
        idx = np.where(w)[0]
        adj = m.face_adjacency[np.isin(m.face_adjacency, idx).all(axis=1)]
        groups = trimesh.graph.connected_components(adj, nodes=idx)
        bad = []
        for g in groups:
            area = float(m.area_faces[g].sum())
            v = m.triangles[g].reshape(-1, 3)
            dims = sorted((v.max(0) - v.min(0)).tolist(), reverse=True)
            if area > thresholds["K13_min_area_mm2"] and dims[1] > thresholds["K13_min_height_mm"]:
                bad.append((round(area, 1), [round(float(x), 1) for x in v.mean(0)]))
        bad.sort(reverse=True)
        if bad:
            add("K13", "FAIL", f"{uz['file']}: {len(bad)} fronts without a bevel in the usable zone (area mm2, center xyz): {bad[:6]}")
        else:
            add("K13", "PASS", f"{uz['file']}: fronts in the zone are below the limits")
    # K14
    for gf in z.get("gridfinity", []):
        m = _mesh(sc(gf["file"]))
        pitch = float(gf.get("pitch", 42.0)); side = pitch - 2 * float(gf.get("clearance_per_side", 0.25))
        outline = unary_union([rounded_square(gf["x0"] + (i + 0.5) * pitch, gf["y0"] + (j + 0.5) * pitch, side, 3.75)
                           for i in range(int(gf["nx"])) for j in range(int(gf["ny"]))]).buffer(thresholds["K14_tolerance_mm"])
        bad = []
        for zz in (0.4, 2.4, 4.6):
            s = section(m, zz)
            if s is None:
                continue
            outside = s.difference(outline)
            if outside.area > thresholds["K14_min_area_mm2"]:
                bad.append((zz, round(outside.area, 1), round(outside.centroid.x, 1), round(outside.centroid.y, 1)))
        if bad:
            add("K14", "FAIL", f"{gf['file']}: material below z 4.75 beyond the envelope of the feet (z, area mm2, x, y): {bad}")
        else:
            add("K14", "PASS", f"{gf['file']}: below z 4.75 everything is within the envelope of {gf['nx']} x {gf['ny']} feet")
    return results


FORBIDDEN = set('<>:/\\|?*"')

def check_3mf(path):
    results = []
    try:
        with zipfile.ZipFile(path) as z:
            names = []
            for n in z.namelist():
                if n.endswith(".model") or n.endswith("model_settings.config"):
                    t = z.read(n).decode("utf-8", "replace")
                    names += re.findall(r'<object[^>]*\sname="([^"]*)"', t)
                    names += re.findall(r'key="(?:name|plater_name)"\s+value="([^"]*)"', t)
    except Exception as e:
        return [dict(check="K16", status="FAIL", description=f"cannot open the 3MF: {e}")]
    bad = sorted({n for n in names if set(n) & FORBIDDEN})
    non_ascii = sorted({n for n in names if any(ord(c) > 127 for c in n)})
    if bad:
        results.append(dict(check="K16", status="FAIL", description=f"forbidden characters in names: {bad[:8]}"))
    if non_ascii:
        results.append(dict(check="K16", status="WARN", description=f"names with non-ASCII characters (they should be in English): {non_ascii[:8]}"))
    if not results:
        results.append(dict(check="K16", status="PASS", description=f"names in the 3MF: {len(set(names))}"))
    return results


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stl", nargs="*")
    ap.add_argument("--layer", type=float, required=True)
    ap.add_argument("--first-layer", type=float)
    ap.add_argument("--nozzle", type=float, required=True)
    ap.add_argument("--line", type=float)
    ap.add_argument("--bed", default="256x256x256")
    ap.add_argument("--density", type=float, default=1.24)
    ap.add_argument("--thresholds", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "thresholds.json"))
    ap.add_argument("--threemf", action="append", default=[])
    ap.add_argument("--assembly", help="assembly description (JSON): K11-K14")
    ap.add_argument("--json")
    ap.add_argument("--timing", action="store_true", help="stage times on stderr")
    ap.add_argument("--only", help="comma separated list of checks, e.g. K01,K10 (large models: the rest get the status SKIPPED)")
    a = ap.parse_args()
    a.only = [x.strip().upper() for x in a.only.split(",")] if a.only else []
    a.first_layer = a.first_layer or a.layer
    a.line = a.line or round(a.nozzle * 1.03, 2)
    a.bed = [float(x) for x in a.bed.lower().split("x")]
    if len(a.bed) == 2:
        a.bed.append(256.0)
    if not a.stl and not a.threemf and not a.assembly:
        print("no files"); sys.exit(2)
    thresholds = load_thresholds(a.thresholds)
    report = {}; fail = False
    for s in a.stl:
        report[s] = analyze(s, a, thresholds)
    for s in a.threemf:
        report[s + " [3MF]"] = check_3mf(s)
    if a.assembly:
        report[a.assembly + " [assembly]"] = check_assembly(a.assembly, thresholds)
    elif a.stl:
        report["assembly"] = [dict(check=k, status="NOT_RUN", description="--assembly not given: the check was not run, this is not a PASS") for k in ("K11", "K12", "K13", "K14")]
    for file_, results in report.items():
        print(f"\n== {os.path.basename(file_)} (layer {a.layer}, line {a.line})")
        for w in results:
            fail |= w["status"] == "FAIL"
            m = f"  at (z, x, y): {w['location']}" if w.get("location") else ""
            print(f"{w['check']:4} {w['status']:5} {w['description']}{m}")
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=1)
    sys.exit(1 if fail else 0)


if __name__ == "__main__":
    main()
