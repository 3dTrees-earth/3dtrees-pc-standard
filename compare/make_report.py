"""Build the tables of compare/REPORT.md from <workdir>/<case>/result.json.

Usage: python compare/make_report.py WORKDIR > tables.md
"""
from __future__ import annotations

import json
import os
import sys


def load(workdir):
    rows = []
    for c in sorted(os.listdir(workdir)):
        p = os.path.join(workdir, c, "result.json")
        if os.path.isfile(p):
            rows.append(json.load(open(p)))
    return rows


def classify(diff):
    k = diff["kind"]
    if k.startswith("expected") or k == "log":
        return "explained"
    return "unexplained"


def fmt_s(x):
    return "–" if x is None else (f"{x:.0f}" if x >= 100 else f"{x:.1f}")


def main(workdir):
    rows = load(workdir)
    print("| case | method | R exit | port exit | LAZ bytes identical | point records differing | JSON identical | hull | differences (explained / unexplained) |")
    print("|---|---|---|---|---|---|---|---|---|")
    for r in rows:
        files = r.get("files", {})
        laz = [v for k, v in files.items() if k.lower().endswith((".laz", ".las"))]
        js = [v for k, v in files.items() if k.lower().endswith(".json") and not k.endswith(".log.jsonl")]
        gj = [v for k, v in files.items() if k.lower().endswith(".geojson")]
        diffs = r.get("diffs", [])
        exp = sum(1 for d in diffs if classify(d) == "explained")
        une = sum(1 for d in diffs if classify(d) == "unexplained")
        method = "collection" if r["case"].startswith("coll_") else "single_file"
        laz_s = "–" if not laz else ("yes" if all(v.get("bytes_identical") for v in laz) else "no")
        pts = "–" if not laz else ", ".join(f"{v.get('points_differing', 0)} / {v.get('points_compared', 0)}" for v in laz)
        js_s = "–" if not js else ("yes" if all(v.get("bytes_identical") for v in js) else "no")
        gj_s = "–" if not gj else ", ".join(f"{v['vertices']} vertices, Δ ≤ {v['max_deg']:.0e}°, order {'same' if v['same_order'] else 'differs'}" for v in gj)
        rr = r.get("r") or {}
        pp = r.get("py") or {}
        print(f"| {r['case']} | {method} | {rr.get('rc')} | {pp.get('rc')} | {laz_s} | {pts} | {js_s} | {gj_s} | {exp} / {une} |")
    print()
    print("### All differences")
    print()
    print("| case | file | key | R | port | class |")
    print("|---|---|---|---|---|---|")
    for r in rows:
        for d in r.get("diffs", []):
            rv = str(d["r"]).replace("|", "\\|").replace("\n", " ")[:160]
            pv = str(d["py"]).replace("|", "\\|").replace("\n", " ")[:160]
            print(f"| {r['case']} | {d['file']} | {d['key']} | {rv} | {pv} | {d['kind']} |")
    print()
    print("### Run times inside Docker (same --cpus/--memory for both)")
    print()
    print("| case | R wall s | R CPU s | R peak MB | port wall s | port CPU s | port peak MB |")
    print("|---|---|---|---|---|---|---|")
    for r in rows:
        rr = r.get("r") or {}
        pp = r.get("py") or {}
        print(f"| {r['case']} | {fmt_s(rr.get('wall_s'))} | {fmt_s(rr.get('cpu_s'))} | {fmt_s(rr.get('peak_mb'))} | "
              f"{fmt_s(pp.get('wall_s'))} | {fmt_s(pp.get('cpu_s'))} | {fmt_s(pp.get('peak_mb'))} |")


if __name__ == "__main__":
    main(sys.argv[1])
