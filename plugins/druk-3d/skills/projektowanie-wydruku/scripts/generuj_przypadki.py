#!/usr/bin/env python3
"""Tworzy syntetyczne modele do regresji bramki (regresja.json).

Uzycie: python generuj_przypadki.py --korzen <folder>, potem python test_regresji.py --korzen <folder>
"""
import argparse, os
import trimesh


def klocek(x, y, z, x0=0.0, y0=0.0, z0=0.0):
    m = trimesh.creation.box(extents=(x, y, z))
    m.apply_translation((x0 + x / 2, y0 + y / 2, z0 + z / 2))
    return m


def suma(*m):
    return trimesh.boolean.union(list(m), engine="manifold")


MODELE = {
    "kostka": lambda: klocek(20, 20, 20),
    "most_40": lambda: suma(klocek(10, 20, 20), klocek(10, 20, 20, x0=50), klocek(60, 20, 4, z0=20)),
    "most_10": lambda: suma(klocek(10, 20, 20), klocek(10, 20, 20, x0=20), klocek(30, 20, 4, z0=20)),
    "wspornik_8": lambda: suma(klocek(20, 20, 20), klocek(28, 20, 4, z0=20)),
    "plytka_1_1": lambda: klocek(30, 30, 1.1),
    "scianka_wysoka": lambda: suma(klocek(60, 20, 2), klocek(60, 1.2, 90, y0=9.4)),
}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--korzen", required=True)
    a = ap.parse_args()
    os.makedirs(a.korzen, exist_ok=True)
    for nazwa, f in MODELE.items():
        f().export(os.path.join(a.korzen, nazwa + ".stl"))
        print(nazwa + ".stl")
