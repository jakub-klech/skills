#!/usr/bin/env python3
"""Regresja bramki: uruchamia kontrola_druku.py na przypadkach z regresja.json i porownuje statusy.

Uzycie: python test_regresji.py --korzen <folder wydruki> [--tylko R01,R05] [--przypadki regresja.json]
Kod wyjscia: 0 = wszystkie uruchomione zgodne, 1 = jest niezgodnosc, 2 = nic nie uruchomiono.
Przypadek bez plikow na dysku ma wynik BRAK PLIKU i nie liczy sie jako zgodny.
"""
import argparse, json, os, subprocess, sys, tempfile

TU = os.path.dirname(os.path.abspath(__file__))
RANGA = {"PASS": 0, "INFO": 0, "WARN": 1, "FAIL": 2}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--korzen", required=True)
    ap.add_argument("--przypadki", default=os.path.join(TU, "regresja.json"))
    ap.add_argument("--tylko")
    a = ap.parse_args()
    with open(a.przypadki, encoding="utf-8") as f:
        dane = json.load(f)
    wybrane = set(a.tylko.split(",")) if a.tylko else None
    zgodne = niezgodne = brak = 0
    for p in dane["przypadki"]:
        if wybrane and p["id"] not in wybrane:
            continue
        pliki = [os.path.join(a.korzen, x) for x in p["pliki"]]
        arg = list(p["arg"])
        for i, x in enumerate(arg):  # sciezki w argumentach --zlozenie i --trimf
            if i and arg[i - 1] in ("--zlozenie", "--trimf"):
                arg[i] = os.path.join(a.korzen, x); pliki.append(arg[i])
        if not all(os.path.exists(x) for x in pliki):
            print(f"{p['id']:5} BRAK PLIKU  {p['co']}"); brak += 1; continue
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as tf:
            wyj = tf.name
        stl = [os.path.join(a.korzen, x) for x in p["pliki"]]
        r = subprocess.run([sys.executable, "-I", os.path.join(TU, "kontrola_druku.py"), *stl, *arg, "--json", wyj],
                           capture_output=True, text=True)
        try:
            with open(wyj, encoding="utf-8") as f:
                wynik = json.load(f)
        except Exception:
            print(f"{p['id']:5} BLAD        {p['co']}: {r.stderr.strip()[-200:]}"); niezgodne += 1; continue
        finally:
            os.unlink(wyj)
        naj = {}
        for wiersze in wynik.values():
            for w in wiersze:
                if w["status"] in RANGA:
                    k = w["kontrola"]
                    if k not in naj or RANGA[w["status"]] > RANGA[naj[k]]:
                        naj[k] = w["status"]
        zle = [(k, naj.get(k, "brak"), dozw) for k, dozw in p["oczekiwane"].items() if naj.get(k) not in dozw]
        if zle:
            niezgodne += 1
            print(f"{p['id']:5} NIEZGODNY   {p['co']}: " + "; ".join(f"{k} jest {j}, oczekiwane {'/'.join(d)}" for k, j, d in zle))
        else:
            zgodne += 1
            print(f"{p['id']:5} zgodny      {p['co']}: " + ", ".join(f"{k} {naj[k]}" for k in p["oczekiwane"]))
    for n in dane.get("nieodtworzone", []):
        if not wybrane or n["id"] in wybrane:
            print(f"{n['id']:5} NIEODTWORZONY {n['co']}: {n['powod']}")
    print(f"\nzgodne {zgodne}, niezgodne {niezgodne}, brak pliku {brak}, nieodtworzone {len(dane.get('nieodtworzone', []))}")
    sys.exit(1 if niezgodne else (0 if zgodne else 2))


if __name__ == "__main__":
    main()
