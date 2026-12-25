#!/usr/bin/env python3
"""Bramka drukowalnosci dla czesci ulozonych do druku (STL, os Z w gore, stol na z = 0).

Uzycie:
  python kontrola_druku.py czesc.stl [czesc2.stl ...] --warstwa 0.30 --dysza 0.6
         [--pierwsza 0.30] [--linia 0.62] [--pole 256x256x256] [--gestosc 1.24]
         [--progi progi.json] [--json wynik.json] [--trimf plik.3mf]

Kontrole zaimplementowane: K01 pole druku, K02 wyspy 1. warstwy, K03 elementy ciensze
niz warstwa, K04 nawisy, K05 mostek a wspornik, K06 stropy otworow od stolu,
K07 skorki, K08 grubosci a warstwa, K09 detal a dysza, K10 smuklosc, K15 masa,
K16 nazwy w 3MF, a z opisem zlozenia (--zlozenie) K11 kolizje, K12 droga montazu,
K13 strefa uzytkowa, K14 Gridfinity. Bez opisu zlozenia K11-K14 maja status BRAK:
to nie jest PASS.

Progi sa danymi (progi.json obok skryptu), nie stalymi w kodzie.
Kod wyjscia: 0 = bez FAIL, 1 = jest FAIL, 2 = blad wejscia.
"""
import argparse, json, math, os, sys, time, zipfile, re
import numpy as np
import trimesh
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union
from scipy import ndimage
from PIL import Image, ImageDraw

PX = 0.1  # mm na piksel rastra


def wczytaj_progi(sciezka):
    with open(sciezka, encoding="utf-8") as f:
        return json.load(f)


def przekroj(mesh, z):
    """Przekroj siatki na wysokosci z jako geometria shapely (albo None)."""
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
    # to_2D przesuwa uklad: wracamy do wspolrzednych stolu
    a, b, d, e = T[0, 0], T[0, 1], T[1, 0], T[1, 1]
    xo, yo = T[0, 3], T[1, 3]
    polys = [affinity.affine_transform(p, [a, b, d, e, xo, yo]) for p in polys]
    return unary_union(polys).buffer(0)


def lista_poly(g):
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
    for p in lista_poly(g):
        dr.polygon([((x - x0) / PX, (y - y0) / PX) for x, y in p.exterior.coords], fill=1)
        for r in p.interiors:
            dr.polygon([((x - x0) / PX, (y - y0) / PX) for x, y in r.coords], fill=0)
    return np.array(img, dtype=bool)


def _przeslo_wiersze(stan):
    """stan: 0 poza warstwa, 1 bez podparcia, 2 podparte. Zwraca przeslo w pikselach
    wzdluz wierszy dla pikseli bez podparcia (inf, gdy z ktorejs strony brak podparcia
    przed wyjsciem z warstwy)."""
    h, w = stan.shape
    idx = np.broadcast_to(np.arange(w), (h, w))
    def w_lewo(s):
        ost_p = np.maximum.accumulate(np.where(s == 2, idx, -1), axis=1)
        ost_0 = np.maximum.accumulate(np.where(s == 0, idx, -1), axis=1)
        d = (idx - ost_p).astype(float)
        d[(ost_p < 0) | (ost_0 > ost_p)] = np.inf
        return d
    dl = w_lewo(stan)
    dp = w_lewo(stan[:, ::-1])[:, ::-1]
    return dl + dp


def przesla(stan):
    """Najmniejsze przeslo (px) po 4 kierunkach: 0, 90, 45, 135 stopni."""
    s0 = _przeslo_wiersze(stan)
    s90 = _przeslo_wiersze(stan.T).T
    wynik = np.minimum(s0, s90)
    rot = ndimage.rotate(stan, 45, order=0, reshape=True, mode="constant", cval=0)
    for arr in (_przeslo_wiersze(rot), _przeslo_wiersze(rot.T).T):
        fin = np.where(np.isfinite(arr), arr, 1e9)
        back = ndimage.rotate(fin, -45, order=0, reshape=True, mode="constant", cval=1e9)
        cy, cx = (np.array(back.shape) - np.array(stan.shape)) // 2
        back = back[cy:cy + stan.shape[0], cx:cx + stan.shape[1]]
        back = np.where(back >= 1e8, np.inf, back)
        wynik = np.minimum(wynik, back)
    return wynik


def wczytaj(sciezka):
    """Zwraca (siatka laczna w mm, lista czesci (nazwa, zmin, zmax, pole_xy)).
    trimesh czyta 3MF w metrach: przeliczamy na mm. 3MF bywa zapisany z przesunieciem stolu."""
    sc = trimesh.load(sciezka)
    czesci = []
    if isinstance(sc, trimesh.Scene):
        geo = list(sc.geometry.items())
        siatki = sc.dump() if not hasattr(sc, "to_geometry") else [g for g in sc.dump()]
        m = None
        if len(siatki) > 1:
            try:  # czesci jednego obiektu zachodza na siebie (wkladki kolorow): liczy sie suma bryl
                m = trimesh.boolean.union(list(siatki), engine="manifold")
            except Exception:
                m = None
        if m is None or len(m.faces) == 0:
            m = trimesh.util.concatenate(list(siatki))
    else:
        m = sc; geo = []
    skala = 1.0
    if sciezka.lower().endswith(".3mf") and max(m.extents) < 2.0:
        skala = 1000.0
        m.apply_scale(skala)
    if sciezka.lower().endswith(".3mf") and abs(m.bounds[0][2]) > 0.05:
        m.apply_translation([0, 0, -m.bounds[0][2]])
    if len(geo) > 1:
        for n, g in geo:
            b = g.bounds * skala
            czesci.append((n, float(b[0][2]), float(b[1][2]), float((b[1][0] - b[0][0]) * (b[1][1] - b[0][1]))))
    return m, czesci


class Leniwe:
    def __init__(self, mesh, zs):
        self.m, self.zs, self.c = mesh, zs, {}
    def __len__(self):
        return len(self.zs)
    def __getitem__(self, i):
        if i < 0:
            i += len(self.zs)
        if i not in self.c:
            self.c[i] = przekroj(self.m, self.zs[i])
        return self.c[i]


def podobne(P, D):
    """Tani test: przekroje dwoch warstw praktycznie identyczne (sciany pionowe)."""
    if P is None or D is None:
        return False
    if abs(P.area - D.area) > 1e-3:
        return False
    return all(abs(x - y) < 1e-4 for x, y in zip(P.bounds, D.bounds)) and abs(P.length - D.length) < 1e-3


def analizuj(sciezka, a, progi):
    m, czesci = wczytaj(sciezka)
    wyn = []
    t0 = time.time()
    def etap(n):
        if a.czas:
            print(f"   [{n}: {time.time() - t0:.1f} s]", file=sys.stderr)
    def dodaj(k, status, opis, **kw):
        wyn.append(dict(kontrola=k, status=status, opis=opis, **kw))
    h, h1, lw = a.warstwa, a.pierwsza, a.linia
    (x0, y0, z0), (x1, y1, z1) = m.bounds
    # K01
    px, py, pz = a.pole
    if z0 < -0.05 or abs(z0) > 0.05:
        dodaj("K01", "FAIL", f"czesc nie lezy na stole: z min = {z0:.2f}")
    if (x1 - x0) > px or (y1 - y0) > py or (z1 - z0) > pz:
        dodaj("K01", "FAIL", f"gabaryt {x1-x0:.1f} x {y1-y0:.1f} x {z1-z0:.1f} wiekszy niz pole {px:g} x {py:g} x {pz:g}")
    else:
        zapas = min(px - (x1 - x0), py - (y1 - y0)) / 2
        st = "WARN" if zapas < progi["K01_margines_warn_mm"] else "PASS"
        dodaj("K01", st, f"gabaryt {x1-x0:.1f} x {y1-y0:.1f} x {z1-z0:.1f}, zapas na strone {zapas:.1f} mm")
    # warstwy: srodki
    zs = [h1 / 2]
    z = h1 + h / 2
    while z < z1:
        zs.append(z); z += h
    warstwy = Leniwe(m, zs)  # przekroje liczone przy pierwszym uzyciu
    def chce(*k):
        return not a.tylko or any(x in a.tylko for x in k)
    def pominieta(*k):
        for x in k:
            dodaj(x, "POMINIETA", "wylaczona opcja --tylko: to nie jest PASS")
    # K02 wyspy 1. warstwy
    w1 = warstwy[0]
    wyspy = lista_poly(w1)
    zle = []; slabe = []
    for p in wyspy:
        er = p.buffer(-progi["K02_min_szer_linie"] * lw / 2)
        mrr = p.minimum_rotated_rectangle
        xs, ys = mrr.exterior.coords.xy
        boki = sorted([math.dist((xs[i], ys[i]), (xs[i + 1], ys[i + 1])) for i in range(2)])
        waska, krotka = er.is_empty, boki[1] < progi["K02_min_dlugosc_mm"]
        wpis = (round(p.centroid.x, 1), round(p.centroid.y, 1), round(boki[0], 2), round(boki[1], 2))
        if waska and krotka:
            zle.append(wpis)
        elif waska or krotka:
            slabe.append(wpis)
    wysoka = (z1 - z0) > progi["K02_min_wysokosc_czesci_mm"]
    if not wyspy:
        dodaj("K02", "FAIL", "brak przekroju na 1. warstwie")
    elif zle and wysoka:
        dodaj("K02", "FAIL", f"{len(zle)} z {len(wyspy)} wysp 1. warstwy jednoczesnie za waskie i za krotkie (x, y, szer, dl): {zle[:8]}")
    elif (zle or slabe) and wysoka:
        dodaj("K02", "WARN", f"{len(zle) + len(slabe)} z {len(wyspy)} wysp 1. warstwy za waskie albo za krotkie, jeden warunek (x, y, szer, dl): {(zle + slabe)[:8]}")
    else:
        dodaj("K02", "PASS", f"wysp 1. warstwy: {len(wyspy)}")
    # K03 elementy ciensze niz warstwa (pierwsze 3 warstwy): przekroj w srodku a przekroje przy dole i gorze warstwy
    k03 = []; k03w = []
    dol = 0.0
    for i in range(min(3, len(zs))):
        gr = h1 if i == 0 else h
        s_mid = warstwy[i]
        for zz, sasiad in ((dol + 0.02, i - 1), (dol + gr - 0.02, i + 1)):
            s = przekroj(m, zz)
            if s is None or s_mid is None:
                continue
            # element, ktory jest przy krawedzi warstwy, a nie ma go w srodku tej ani sasiedniej
            # warstwy: slicer go zgubi
            roz = s.difference(s_mid)
            if 0 <= sasiad < len(warstwy) and warstwy[sasiad] is not None:
                roz = roz.difference(warstwy[sasiad])
            roz = roz.buffer(-lw * 0.25)
            if roz.area > progi["K03_roznica_mm2"]:
                k03.append((i + 1, round(zz, 2), round(roz.area, 1)))
            # wglebienie plytsze niz warstwa: zniknie (erozja o cala linie pomija fazy i zaokraglenia)
            wgl = s_mid.difference(s).buffer(-lw)
            if wgl.area > progi["K03_roznica_mm2"]:
                k03w.append((i + 1, round(zz, 2), round(wgl.area, 1)))
        dol += gr
    cienkie_cz = [(n, round(zb - za, 3), round(za, 2)) for n, za, zb, pole in czesci
                  if (zb - za) < (h1 if za < h1 else h) - 1e-6 and za < h1 + 2 * h and pole > 1.0]
    if cienkie_cz:
        dodaj("K03", "FAIL", f"czesci 3MF ciensze niz warstwa w pierwszych 3 warstwach (nazwa, grubosc mm, z): {cienkie_cz[:6]}")
    if k03:
        dodaj("K03", "FAIL", f"geometria zmienia sie wewnatrz warstwy (warstwa, z, roznica mm2): {k03[:6]}")
    if k03w:
        dodaj("K03", "WARN", f"wglebienie plytsze niz warstwa zniknie w druku (warstwa, z, pole mm2): {k03w[:6]}")
    if not k03 and not cienkie_cz and not k03w:
        dodaj("K03", "PASS", "pierwsze 3 warstwy bez elementow cienszych niz warstwa")
    # K04, K05, K06
    suma_mostow = 0.0; maks_przeslo = 0.0; maks_wsp = 0.0; maks_pier = 0.0; maks_pustka = 0.0
    miejsca = {"most": None, "wsp": None, "pier": None, "pustka": None}; pow_nawisu = 0.0
    for i in (range(1, len(zs)) if chce("K04", "K05", "K06") else ()):
        P, D = warstwy[i], warstwy[i - 1]
        if P is None or podobne(P, D):
            continue
        S = D.buffer(lw / 2) if D is not None else None
        U = P if S is None else P.difference(S)
        U = U.buffer(-0.02).buffer(0.02)
        if U.is_empty or U.area < 0.05:
            continue
        pow_nawisu += U.area
        bx0, by0, bx1, by1 = U.bounds
        mar = progi["K05_margines_rastra_mm"]
        gx0, gy0 = bx0 - mar, by0 - mar
        gw, gh = int((bx1 - bx0 + 2 * mar) / PX) + 1, int((by1 - by0 + 2 * mar) / PX) + 1
        if gw * gh > 40_000_000:
            dodaj("K05", "WARN", f"z {zs[i]:.2f}: obszar nawisu za duzy na raster, pominiety"); continue
        rp = raster(P, gx0, gy0, gw, gh)
        rs = raster(P.intersection(S), gx0, gy0, gw, gh) if S is not None else np.zeros_like(rp)
        stan = np.where(rp, np.where(rs, 2, 1), 0).astype(np.int8)
        nie = stan == 1
        if not nie.any():
            continue
        sp = przesla(stan) * PX
        odl = ndimage.distance_transform_edt(stan != 2) * PX + lw / 2  # od krawedzi warstwy nizej
        # szerokosc pustki: srednica kola wpisanego w obszar warstwy bez materialu pod spodem
        # (P minus D, bez bufora); pustka miedzy narozami 4 stopek 3,8 mm przeszla jako krotki most
        if D is not None:
            V = P.difference(D)
            if progi.get("K05_pustka_tylko_pod_skorka", False) and i + 2 < len(zs):
                # tylko pustka przykryta skorka najwyzej 2 warstw (nad nia powietrze w warstwie i+2);
                # strop gniazda magnesu pod pelnym materialem zostaje przy kryterium przesla
                G2 = warstwy[i + 2]
                V = V if G2 is None else V.difference(G2)
            rb = raster(V, gx0, gy0, gw, gh)
            if rb.any():
                ed = ndimage.distance_transform_edt(rb) * PX
                wpu = float(2 * ed.max())
                if wpu > maks_pustka:
                    maks_pustka = wpu; yy, xx = np.unravel_index(np.argmax(ed), ed.shape)
                    miejsca["pustka"] = (float(round(zs[i], 2)), float(round(gx0 + xx * PX, 1)), float(round(gy0 + yy * PX, 1)))
        most = nie & np.isfinite(sp)
        wsp = nie & ~np.isfinite(sp)
        if most.any():
            pm = float(sp[most].max())
            plaskie = most & (sp >= progi["K05_most_min_przeslo_mm"])
            suma_mostow += plaskie.sum() * PX * PX
            if pm > maks_przeslo:
                maks_przeslo = pm; yy, xx = np.unravel_index(np.argmax(np.where(most, sp, 0)), sp.shape)
                miejsca["most"] = (float(round(zs[i], 2)), float(round(gx0 + xx * PX, 1)), float(round(gy0 + yy * PX, 1)))
        if wsp.any():
            # K06: wspornik przy otworze warstwy (strop pierscieniowy)
            # pierscien = wspornik lezacy nad zamknieta pustka warstwy nizej (otwor albo poglebienie)
            # i dotykajacy otworu tej warstwy
            def otwory(g):
                r = [Polygon(x) for p in lista_poly(g) for x in p.interiors]
                return unary_union(r) if r else None
            otw, otw_d = otwory(P), otwory(D)
            przy_otw = np.zeros_like(wsp)
            if otw is not None and otw_d is not None and not otw.is_empty and not otw_d.is_empty:
                ro = raster(otw.buffer(lw), gx0, gy0, gw, gh)
                rd = raster(otw_d.buffer(0.05), gx0, gy0, gw, gh)
                etyk, n = ndimage.label(wsp)
                for e in range(1, n + 1):
                    k = etyk == e
                    if (ro & k).any() and (rd & k).sum() >= 0.8 * k.sum():
                        przy_otw |= k
            for maska, klucz in ((wsp & przy_otw, "pier"), (wsp & ~przy_otw, "wsp")):
                if maska.any():
                    d = float(odl[maska].max())
                    cur = maks_pier if klucz == "pier" else maks_wsp
                    if d > cur:
                        yy, xx = np.unravel_index(np.argmax(np.where(maska, odl, 0)), odl.shape)
                        miejsca[klucz] = (float(round(zs[i], 2)), float(round(gx0 + xx * PX, 1)), float(round(gy0 + yy * PX, 1)))
                        if klucz == "pier": maks_pier = d
                        else: maks_wsp = d
    etap("K04-K06")
    if not chce("K04", "K05", "K06"):
        pominieta("K04", "K05", "K06")
    else:
      dodaj("K04", "PASS" if pow_nawisu < 1 else "WARN", f"laczna powierzchnia nawisow powyzej ok. 45 stopni: {pow_nawisu/100:.1f} cm2")
      wl = maks_wsp / lw
      if wl > progi["K05_wspornik_fail_linie"]:
          dodaj("K05", "FAIL", f"wspornik bez podparcia: wysiag {maks_wsp:.2f} mm ({wl:.1f} linii)", miejsce=miejsca["wsp"])
      elif wl > progi["K05_wspornik_warn_linie"]:
          dodaj("K05", "WARN", f"wspornik bez podparcia: wysiag {maks_wsp:.2f} mm ({wl:.1f} linii)", miejsce=miejsca["wsp"])
      if maks_przeslo > progi["K05_przeslo_fail_mm"]:
          dodaj("K05", "FAIL", f"mostek o przesle {maks_przeslo:.1f} mm (prog {progi['K05_przeslo_fail_mm']} mm)", miejsce=miejsca["most"])
      if maks_pustka > progi["K05_pustka_fail_mm"]:
          dodaj("K05", "FAIL", f"pustka bez podparcia szeroka na {maks_pustka:.2f} mm (kolo wpisane; prog {progi['K05_pustka_fail_mm']} mm)", miejsce=miejsca["pustka"])
      elif maks_pustka > progi["K05_pustka_warn_linie"] * lw:
          dodaj("K05", "WARN", f"pustka bez podparcia szeroka na {maks_pustka:.2f} mm ({maks_pustka / lw:.1f} linii; kolo wpisane)", miejsce=miejsca["pustka"])
      if suma_mostow / 100 > progi["K05_mosty_warn_cm2"]:
          dodaj("K05", "WARN", f"suma plaskich mostow {suma_mostow/100:.1f} cm2 (prog {progi['K05_mosty_warn_cm2']} cm2)", miejsce=miejsca["most"])
      if not any(w["kontrola"] == "K05" for w in wyn):
          dodaj("K05", "PASS", f"najdluzsze przeslo {maks_przeslo:.1f} mm, najdluzszy wspornik {maks_wsp:.2f} mm, najszersza pustka {maks_pustka:.2f} mm, plaskie mosty {suma_mostow/100:.1f} cm2")
      pl = maks_pier / lw
      if pl > progi["K06_pierscien_fail_linie"]:
          dodaj("K06", "FAIL", f"plaski strop nad otworem albo poglebieniem z warstwy nizej: pierscien {maks_pier:.2f} mm ({pl:.1f} linii)", miejsce=miejsca["pier"])
      else:
          dodaj("K06", "PASS", f"stropy przy otworach: najwiekszy pierscien {maks_pier:.2f} mm")
    # K07 skorki: material o grubosci 1 albo 2 warstw z powietrzem pod i nad (bez 1. warstwy, to K03)
    sk1 = sk2 = 0.0; l1 = []; l2 = []
    def rdz(g):
        return g.buffer(-lw / 2) if g is not None and not g.is_empty else None
    for i in (range(1, len(zs) - 1) if chce("K07") else ()):
        P, D = warstwy[i], warstwy[i - 1]
        if P is None or D is None or podobne(P, D):
            continue
        spod = P.difference(D.buffer(0.01))
        if spod.is_empty or spod.area < 0.5:
            continue
        for k, nazwa in ((1, "sk1"), (2, "sk2")):
            if i + k >= len(zs):
                continue
            G = warstwy[i + k]
            wierzch = spod if G is None else spod.difference(G.buffer(0.01))
            if k == 2 and warstwy[i + 1] is not None:
                wierzch = wierzch.intersection(warstwy[i + 1])
            r = rdz(wierzch)
            if r is not None and not r.is_empty and r.area > 0:
                for q in lista_poly(r):
                    wpis = (round(q.area, 1), float(round(zs[i], 2)), round(q.centroid.x, 1), round(q.centroid.y, 1))
                    if k == 1:
                        sk1 += q.area; l1.append(wpis)
                    else:
                        sk2 += q.area; l2.append(wpis)
    if chce("K07") and len(zs) > 2 and warstwy[0] is not None:
        g1, g2 = warstwy[1], warstwy[2]
        d1 = rdz(warstwy[0] if g1 is None else warstwy[0].difference(g1.buffer(0.01)))
        for q in lista_poly(d1):
            sk1 += q.area; l1.append((round(q.area, 1), float(round(zs[0], 2)), round(q.centroid.x, 1), round(q.centroid.y, 1)))
        if g1 is not None:
            wsp12 = warstwy[0].intersection(g1)
            d2 = rdz(wsp12 if g2 is None else wsp12.difference(g2.buffer(0.01)))
            for q in lista_poly(d2):
                sk2 += q.area; l2.append((round(q.area, 1), float(round(zs[0], 2)), round(q.centroid.x, 1), round(q.centroid.y, 1)))
    etap("K07")
    if not chce("K07"):
        pominieta("K07")
    elif sk1 > progi["K07_min_pole_mm2"]:
        dodaj("K07", "FAIL", f"skorka o grubosci 1 warstwy (pustka nad i pod albo dno kieszeni przy stole): {sk1:.1f} mm2; najwieksze (pole, z, x, y): {sorted(l1, reverse=True)[:6]}")
    elif sk2 > progi["K07_min_pole_mm2"]:
        dodaj("K07", "WARN", f"skorka o grubosci 2 warstw (pustka nad i pod albo dno kieszeni przy stole): {sk2:.1f} mm2; najwieksze (pole, z, x, y): {sorted(l2, reverse=True)[:6]}")
    else:
        dodaj("K07", "PASS", "brak skorek cienszych niz 3 warstwy")
    # K09 detal a dysza i K10 smuklosc: co ktoras warstwe
    krok = max(1, int(round(progi["K09_co_mm"] / h)), int(math.ceil(len(zs) / progi["K09_maks_probek"])))
    cienkie = 0.0; rowki = 0.0; ostrza = 0.0; mc = mr = mo = None
    grub = progi["K10_grubosci_mm"]; licz = {g: 0 for g in grub}
    for i in (range(1, len(zs), krok) if chce("K09", "K10") else ()):
        P = warstwy[i]
        if P is None:
            continue
        P = P.simplify(0.01)
        r = 0.48 * lw
        det = P.difference(P.buffer(-r).buffer(r * 1.02)).buffer(-0.03)
        if not det.is_empty and det.area > 0.3:
            # trwaly detal (cienka scianka, zebro, napis) jest tez 2 warstwy nizej albo wyzej;
            # ostrze fazy albo zaokraglenia trwa 1-2 warstwy i idzie do K09 jako WARN
            trwaly = False
            for j in (i - 2, i + 2):
                if 0 <= j < len(zs) and warstwy[j] is not None:
                    Q = warstwy[j].simplify(0.01)
                    dq = Q.difference(Q.buffer(-r).buffer(r * 1.02)).buffer(-0.03)
                    if not dq.is_empty and det.intersection(dq.buffer(0.15)).area > 0.3:
                        trwaly = True
            if trwaly:
                cienkie = max(cienkie, det.area); mc = mc or (float(round(zs[i], 2)), round(det.centroid.x, 1), round(det.centroid.y, 1))
            else:
                ostrza = max(ostrza, det.area); mo = mo or (float(round(zs[i], 2)), round(det.centroid.x, 1), round(det.centroid.y, 1))
        rr = 0.6 * lw
        szc = P.buffer(rr).buffer(-rr * 1.02).difference(P).buffer(-0.03)
        if not szc.is_empty and szc.area > 0.3:
            rowki = max(rowki, szc.area); mr = mr or (float(round(zs[i], 2)), round(szc.centroid.x, 1), round(szc.centroid.y, 1))
        for g in grub:
            cz = P.difference(P.buffer(-g / 2).buffer(g / 2 * 1.02))
            if cz.area > progi["K10_min_pole_mm2"]:
                licz[g] += krok
    etap("K09-K10")
    if not chce("K09", "K10"):
        pominieta("K09", "K10")
    elif cienkie > progi["K09_min_pole_mm2"]:
        dodaj("K09", "WARN", f"detal wezszy niz linia {lw} mm: do {cienkie:.1f} mm2 w warstwie (wyglad, nie drukowalnosc)", miejsce=mc)
    elif ostrza > progi["K09_min_pole_mm2"]:
        dodaj("K09", "WARN", f"krawedz wezsza niz linia na 1-2 warstwach (ostrze fazy albo zaokraglenia): do {ostrza:.1f} mm2 w warstwie", miejsce=mo)
    elif rowki > progi["K09_min_pole_mm2"]:
        dodaj("K09", "WARN", f"szczeliny wezsze niz 1,2 linii (moga sie zalac): do {rowki:.1f} mm2 w warstwie", miejsce=mr)
    else:
        dodaj("K09", "PASS", "brak detali wezszych niz linia")
    sm = [] if not chce("K09", "K10") else [(g, licz[g] * h, licz[g] * h / g) for g in grub if licz[g] * h / g > progi["K10_smuklosc_warn"]]
    if sm:
        g, wys, st = sm[0]
        dodaj("K10", "WARN", f"scianki ciensze niz {g} mm na wysokosci ok. {wys:.0f} mm (smuklosc {st:.0f}); wolny koniec do sprawdzenia na modelu")
    elif chce("K09", "K10"):
        dodaj("K10", "PASS", "brak wysokich cienkich scian")
    # K08 grubosci a warstwa: plaskie sciany poziome skierowane w gore
    fn = m.face_normals; fa = m.area_faces
    gora = fn[:, 2] > 0.999
    zc = m.triangles_center[:, 2]
    k08 = []
    if gora.any():
        zr = np.round(zc[gora], 2)
        for zz in np.unique(zr):
            pole = fa[gora][zr == zz].sum()
            if pole < progi["K08_min_pole_mm2"] or zz < h1 - 1e-6:
                continue
            n = (zz - h1) / h
            if abs(n - round(n)) > progi["K08_tolerancja_warstw"]:
                k08.append((float(zz), round(float(pole), 0)))
    if k08:
        dodaj("K08", "WARN", f"plaskie powierzchnie poza siatka warstw (z, pole mm2): {k08[:8]}")
    else:
        dodaj("K08", "PASS", "plaskie powierzchnie na wielokrotnosciach warstwy")
    # K15
    obj = abs(m.volume) / 1000.0
    dodaj("K15", "INFO", f"objetosc {obj:.1f} cm3, masa bryly pelnej {obj * a.gestosc:.0f} g, szczelna: {bool(m.is_watertight)}")
    return wyn


def _siatka(sciezka):
    return wczytaj(sciezka)[0]


def _wspolna(a_, b_):
    try:
        w = trimesh.boolean.intersection([a_, b_], engine="manifold")
        return abs(float(w.volume)) if len(w.faces) else 0.0
    except Exception:
        return float("nan")


def zaokr_kwadrat(cx, cy, bok, r):
    from shapely.geometry import box
    return box(cx - bok / 2 + r, cy - bok / 2 + r, cx + bok / 2 - r, cy + bok / 2 - r).buffer(r, 32)


def kontrola_zlozenia(sciezka, progi):
    """K11 kolizje, K12 droga montazu, K13 strefa uzytkowa, K14 Gridfinity wg opisu zlozenia (JSON).
    Sciezki plikow w opisie sa wzgledne do folderu opisu. Format: references/narzedzia.md."""
    with open(sciezka, encoding="utf-8") as f:
        z = json.load(f)
    baza = os.path.dirname(os.path.abspath(sciezka))
    def sc(p):
        return p if os.path.isabs(p) else os.path.join(baza, p)
    wyn = []
    def dodaj(k, status, opis, **kw):
        wyn.append(dict(kontrola=k, status=status, opis=opis, **kw))
    cz = {n: _siatka(sc(d["plik"])) for n, d in z.get("czesci", {}).items()}
    # K11
    for para in z.get("pary_kolizji", []):
        an, bn = para["a"], para["b"]
        v = _wspolna(cz[an], cz[bn])
        if not (v == v):
            dodaj("K11", "FAIL", f"{an} + {bn}: nie da sie policzyc czesci wspolnej (siatka nieszczelna?)"); continue
        st = "FAIL" if v > progi["K11_fail_mm3"] else "PASS"
        dodaj("K11", st, f"{an} + {bn}: czesc wspolna {v:.2f} mm3 w stanie zlozonym")
        luz = para.get("luz_mm")
        if luz is not None:  # kontrola negatywna: przesuniecie o luz + 0,1 musi dac kolizje
            trafienia = 0
            for kier in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
                k = cz[an].copy(); k.apply_translation(np.array(kier) * (luz + 0.1))
                if _wspolna(k, cz[bn]) > 0.01:
                    trafienia += 1
            if trafienia == 0:
                dodaj("K11", "FAIL", f"{an} + {bn}: kontrola negatywna nic nie wykrywa (przesuniecie o {luz + 0.1:.2f} mm w 6 kierunkach bez kolizji): czesci sie nie stykaja albo zly uklad")
            else:
                dodaj("K11", "PASS", f"{an} + {bn}: kontrola negatywna wykrywa kolizje w {trafienia} z 6 kierunkow")
    # K12
    for mo in z.get("montaz", []):
        r, s = mo["ruchoma"], mo["stala"]
        d = np.array(mo["kierunek"], float); d /= np.linalg.norm(d)
        droga = float(mo["droga_mm"]); zle = []
        for tt in (0.0, 0.25, 0.5, 0.75):
            k = cz[r].copy(); k.apply_translation(-d * droga * (1 - tt))
            v = _wspolna(k, cz[s])
            if v > progi["K11_fail_mm3"] or not (v == v):
                zle.append((int(tt * 100), round(v, 2)))
        if zle:
            dodaj("K12", "FAIL", f"{r} wsuwana w {s} wzdluz {mo['kierunek']}: kolizja na drodze (procent drogi, mm3): {zle}")
        else:
            dodaj("K12", "PASS", f"{r} wsuwana w {s} wzdluz {mo['kierunek']}: droga {droga:g} mm bez kolizji")
    # K13
    for su in z.get("strefa_uzytkowa", []):
        m = _siatka(sc(su["plik"]))
        d = np.array(su["kierunek_wkladania"], float); d /= np.linalg.norm(d)
        lo, hi = np.array(su["min"], float), np.array(su["max"], float)
        c = m.triangles_center
        w = np.all((c >= lo) & (c <= hi), axis=1) & (m.face_normals @ d < -progi["K13_cos_czola"])
        if not w.any():
            dodaj("K13", "PASS", f"{su['plik']}: brak czol prostopadlych do kierunku wkladania w strefie"); continue
        # grupy scian stykajacych sie: wymiar czola w plaszczyznie prostopadlej do kierunku
        idx = np.where(w)[0]
        adj = m.face_adjacency[np.isin(m.face_adjacency, idx).all(axis=1)]
        grupy = trimesh.graph.connected_components(adj, nodes=idx)
        zle = []
        for g in grupy:
            pole = float(m.area_faces[g].sum())
            v = m.triangles[g].reshape(-1, 3)
            rozm = sorted((v.max(0) - v.min(0)).tolist(), reverse=True)
            if pole > progi["K13_min_pole_mm2"] and rozm[1] > progi["K13_min_wysokosc_mm"]:
                zle.append((round(pole, 1), [round(float(x), 1) for x in v.mean(0)]))
        zle.sort(reverse=True)
        if zle:
            dodaj("K13", "FAIL", f"{su['plik']}: {len(zle)} czol bez skosu w strefie uzytkowej (pole mm2, srodek xyz): {zle[:6]}")
        else:
            dodaj("K13", "PASS", f"{su['plik']}: czola w strefie mniejsze niz progi")
    # K14
    for gf in z.get("gridfinity", []):
        m = _siatka(sc(gf["plik"]))
        pod = float(gf.get("podzialka", 42.0)); bok = pod - 2 * float(gf.get("luz_na_strone", 0.25))
        obw = unary_union([zaokr_kwadrat(gf["x0"] + (i + 0.5) * pod, gf["y0"] + (j + 0.5) * pod, bok, 3.75)
                           for i in range(int(gf["nx"])) for j in range(int(gf["ny"]))]).buffer(progi["K14_tolerancja_mm"])
        zle = []
        for zz in (0.4, 2.4, 4.6):
            s = przekroj(m, zz)
            if s is None:
                continue
            poza = s.difference(obw)
            if poza.area > progi["K14_min_pole_mm2"]:
                zle.append((zz, round(poza.area, 1), round(poza.centroid.x, 1), round(poza.centroid.y, 1)))
        if zle:
            dodaj("K14", "FAIL", f"{gf['plik']}: material ponizej z 4,75 poza obwiednia stopek (z, pole mm2, x, y): {zle}")
        else:
            dodaj("K14", "PASS", f"{gf['plik']}: ponizej z 4,75 wszystko w obwiedni {gf['nx']} x {gf['ny']} stopek")
    return wyn


ZAKAZANE = set('<>:/\\|?*"')

def kontrola_3mf(sciezka):
    wyn = []
    try:
        with zipfile.ZipFile(sciezka) as z:
            nazwy = []
            for n in z.namelist():
                if n.endswith(".model") or n.endswith("model_settings.config"):
                    t = z.read(n).decode("utf-8", "replace")
                    nazwy += re.findall(r'<object[^>]*\sname="([^"]*)"', t)
                    nazwy += re.findall(r'key="(?:name|plater_name)"\s+value="([^"]*)"', t)
    except Exception as e:
        return [dict(kontrola="K16", status="FAIL", opis=f"nie da sie otworzyc 3MF: {e}")]
    zle = sorted({n for n in nazwy if set(n) & ZAKAZANE})
    nieascii = sorted({n for n in nazwy if any(ord(c) > 127 for c in n)})
    if zle:
        wyn.append(dict(kontrola="K16", status="FAIL", opis=f"znaki niedozwolone w nazwach: {zle[:8]}"))
    if nieascii:
        wyn.append(dict(kontrola="K16", status="WARN", opis=f"nazwy ze znakami spoza ASCII (mialy byc po angielsku): {nieascii[:8]}"))
    if not wyn:
        wyn.append(dict(kontrola="K16", status="PASS", opis=f"nazw w 3MF: {len(set(nazwy))}"))
    return wyn


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stl", nargs="*")
    ap.add_argument("--warstwa", type=float, required=True)
    ap.add_argument("--pierwsza", type=float)
    ap.add_argument("--dysza", type=float, required=True)
    ap.add_argument("--linia", type=float)
    ap.add_argument("--pole", default="256x256x256")
    ap.add_argument("--gestosc", type=float, default=1.24)
    ap.add_argument("--progi", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "progi.json"))
    ap.add_argument("--trimf", action="append", default=[])
    ap.add_argument("--zlozenie", help="opis zlozenia (JSON): K11-K14")
    ap.add_argument("--json")
    ap.add_argument("--czas", action="store_true", help="czasy etapow na stderr")
    ap.add_argument("--tylko", help="lista kontroli po przecinku, np. K01,K10 (duze modele: reszta ma status POMINIETA)")
    a = ap.parse_args()
    a.tylko = [x.strip().upper() for x in a.tylko.split(",")] if a.tylko else []
    a.pierwsza = a.pierwsza or a.warstwa
    a.linia = a.linia or round(a.dysza * 1.03, 2)
    a.pole = [float(x) for x in a.pole.lower().split("x")]
    if len(a.pole) == 2:
        a.pole.append(256.0)
    if not a.stl and not a.trimf and not a.zlozenie:
        print("brak plikow"); sys.exit(2)
    progi = wczytaj_progi(a.progi)
    calosc = {}; fail = False
    for s in a.stl:
        calosc[s] = analizuj(s, a, progi)
    for s in a.trimf:
        calosc[s + " [3MF]"] = kontrola_3mf(s)
    if a.zlozenie:
        calosc[a.zlozenie + " [zlozenie]"] = kontrola_zlozenia(a.zlozenie, progi)
    elif a.stl:
        calosc["zlozenie"] = [dict(kontrola=k, status="BRAK", opis="nie podano --zlozenie: kontrola nieliczona, to nie jest PASS") for k in ("K11", "K12", "K13", "K14")]
    for plik, wyn in calosc.items():
        print(f"\n== {os.path.basename(plik)} (warstwa {a.warstwa}, linia {a.linia})")
        for w in wyn:
            fail |= w["status"] == "FAIL"
            m = f"  miejsce (z, x, y): {w['miejsce']}" if w.get("miejsce") else ""
            print(f"{w['kontrola']:4} {w['status']:5} {w['opis']}{m}")
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump(calosc, f, ensure_ascii=False, indent=1)
    sys.exit(1 if fail else 0)


if __name__ == "__main__":
    main()
