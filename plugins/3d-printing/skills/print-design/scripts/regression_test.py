#!/usr/bin/env python3
"""Gate regression: runs print_check.py on the cases from regression.json and compares the statuses.

Usage: python regression_test.py --root <prints folder> [--only R01,R05] [--cases regression.json]
Exit code: 0 = all cases that ran match, 1 = there is a mismatch, 2 = nothing ran.
A case without its files on disk gets the result NO FILE and does not count as matching.
"""
import argparse, json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
RANK = {"PASS": 0, "INFO": 0, "WARN": 1, "FAIL": 2}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--cases", default=os.path.join(HERE, "regression.json"))
    ap.add_argument("--only")
    a = ap.parse_args()
    with open(a.cases, encoding="utf-8") as f:
        data = json.load(f)
    selected = set(a.only.split(",")) if a.only else None
    matching = mismatched = missing = 0
    for p in data["cases"]:
        if selected and p["id"] not in selected:
            continue
        files = [os.path.join(a.root, x) for x in p["files"]]
        arg = list(p["args"])
        for i, x in enumerate(arg):  # paths in the --assembly and --threemf arguments
            if i and arg[i - 1] in ("--assembly", "--threemf"):
                arg[i] = os.path.join(a.root, x); files.append(arg[i])
        if not all(os.path.exists(x) for x in files):
            print(f"{p['id']:5} NO FILE     {p['what']}"); missing += 1; continue
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as tf:
            out = tf.name
        stl = [os.path.join(a.root, x) for x in p["files"]]
        r = subprocess.run([sys.executable, "-I", os.path.join(HERE, "print_check.py"), *stl, *arg, "--json", out],
                           capture_output=True, text=True)
        try:
            with open(out, encoding="utf-8") as f:
                result = json.load(f)
        except Exception:
            print(f"{p['id']:5} ERROR       {p['what']}: {r.stderr.strip()[-200:]}"); mismatched += 1; continue
        finally:
            os.unlink(out)
        worst = {}
        for rows in result.values():
            for w in rows:
                if w["status"] in RANK:
                    k = w["check"]
                    if k not in worst or RANK[w["status"]] > RANK[worst[k]]:
                        worst[k] = w["status"]
        bad = [(k, worst.get(k, "none"), allowed) for k, allowed in p["expected"].items() if worst.get(k) not in allowed]
        if bad:
            mismatched += 1
            print(f"{p['id']:5} MISMATCH    {p['what']}: " + "; ".join(f"{k} is {j}, expected {'/'.join(d)}" for k, j, d in bad))
        else:
            matching += 1
            print(f"{p['id']:5} match       {p['what']}: " + ", ".join(f"{k} {worst[k]}" for k in p["expected"]))
    for n in data.get("not_reproduced", []):
        if not selected or n["id"] in selected:
            print(f"{n['id']:5} NOT REPRODUCED {n['what']}: {n['reason']}")
    print(f"\nmatch {matching}, mismatch {mismatched}, no file {missing}, not reproduced {len(data.get('not_reproduced', []))}")
    sys.exit(1 if mismatched else (0 if matching else 2))


if __name__ == "__main__":
    main()
