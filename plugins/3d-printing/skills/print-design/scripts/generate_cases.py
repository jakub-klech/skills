#!/usr/bin/env python3
"""Creates synthetic models for the gate regression (regression.json).

Usage: python generate_cases.py --root <folder>, then python regression_test.py --root <folder>
"""
import argparse, os
import trimesh


def block(x, y, z, x0=0.0, y0=0.0, z0=0.0):
    m = trimesh.creation.box(extents=(x, y, z))
    m.apply_translation((x0 + x / 2, y0 + y / 2, z0 + z / 2))
    return m


def union(*m):
    return trimesh.boolean.union(list(m), engine="manifold")


MODELS = {
    "cube": lambda: block(20, 20, 20),
    "bridge_40": lambda: union(block(10, 20, 20), block(10, 20, 20, x0=50), block(60, 20, 4, z0=20)),
    "bridge_10": lambda: union(block(10, 20, 20), block(10, 20, 20, x0=20), block(30, 20, 4, z0=20)),
    "cantilever_8": lambda: union(block(20, 20, 20), block(28, 20, 4, z0=20)),
    "plate_1_1": lambda: block(30, 30, 1.1),
    "tall_wall": lambda: union(block(60, 20, 2), block(60, 1.2, 90, y0=9.4)),
}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    a = ap.parse_args()
    os.makedirs(a.root, exist_ok=True)
    for name, f in MODELS.items():
        f().export(os.path.join(a.root, name + ".stl"))
        print(name + ".stl")
