"""Table of the CRS cases (tests/crs_cases.py) through 1.2.1, 1.3.0 and SmartTile 2.4.3.

Usage: python compare/run_crs_cases.py RUN_DIR OUT_TSV
RUN_DIR holds in/<case>.las, v121/<case>/, v130/<case>/ and smarttile/<case>/{tile,merged}.log.
"""
from __future__ import annotations

import csv
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tests"))
from crs_cases import CASES  # noqa: E402
from lasinfo_crs import describe, records  # noqa: E402

COLS = ["id", "real datasets", "input LAS + PF", "WKT bit", "WKT VLR", "GeoKeys", "CRS meant",
        "1.2.1 LAS", "1.2.1 records", "1.2.1 CRS", "1.2.1 shifted", "1.2.1 status",
        "1.3.0 LAS + PF", "1.3.0 records", "1.3.0 CRS", "1.3.0 EPSG", "1.3.0 shifted", "1.3.0 status",
        "SmartTile 2.4.3 on 1.3.0"]


def _out(d):
    f = [p for p in glob.glob(os.path.join(d, "*.la[sz]")) if "convex" not in p]
    return f[0] if f else None


def _status(d):
    txt = open(os.path.join(d, "stdout.txt"), errors="replace").read() if os.path.exists(os.path.join(d, "stdout.txt")) else ""
    err = [ln for ln in txt.splitlines() if ln.startswith("Error")]
    return ("stopped: " + err[0][:140]) if err else "ok"


def _shift(inp, o):
    return "yes" if abs(inp["mins"][0] - o["mins"][0]) > 1 or abs(inp["mins"][1] - o["mins"][1]) > 1 else "no"


def _smarttile(d):
    if not os.path.isdir(d):
        return "not run"
    res = []
    for step in ("tile", "merged"):
        p = os.path.join(d, f"{step}.log")
        if not os.path.exists(p):
            continue
        txt = open(p, errors="replace").read()
        rc = re.findall(r"^exit=(\d+)", txt, flags=re.M)
        bad = [ln for ln in txt.splitlines() if "differs from source CRS" in ln or "source CRS missing" in ln
               or "COPC conversion failed" in ln]
        ok = (rc and rc[-1] == "0") if rc else not bad
        res.append(f"{step} " + ("pass" if ok and not bad else "FAIL: " + (bad[0].strip()[:120] if bad else "exit " + (rc[-1] if rc else "?"))))
    return "; ".join(res) or "not run"


def row(run, k):
    real, meant = CASES[k][0], CASES[k][1]
    inp = describe(os.path.join(run, "in", f"{k}.las"))
    r = {"id": k, "real datasets": real, "input LAS + PF": f"{inp['version']} PF{inp['pf']}",
         "WKT bit": inp["wkt_bit"], "WKT VLR": inp["wkt"], "GeoKeys": inp["geokeys"], "CRS meant": meant}
    o121 = _out(os.path.join(run, "v121", k))
    if o121:
        d = describe(o121)
        r.update({"1.2.1 LAS": f"{d['version']} PF{d['pf']}", "1.2.1 records": f"{records(d)} [{d['wkt']}; {d['geokeys']}]",
                  "1.2.1 CRS": f"{d['crs_name']} ({d['epsg']})", "1.2.1 shifted": _shift(inp, d),
                  "1.2.1 status": _status(os.path.join(run, "v121", k))})
    else:
        r.update({"1.2.1 status": _status(os.path.join(run, "v121", k))})
    d130 = os.path.join(run, "v130", k)
    o130 = _out(d130)
    if o130:
        d = describe(o130)
        meta = json.load(open(glob.glob(os.path.join(d130, "*.json"))[0]))
        notes = [x for x in meta.get("repairs", []) if "WKT bit" in x or "Identified" in x or "not usable" in x]
        r.update({"1.3.0 LAS + PF": f"{d['version']} PF{d['pf']}", "1.3.0 records": f"{records(d)} [{d['wkt']}]",
                  "1.3.0 CRS": d["crs_name"], "1.3.0 EPSG": f"{d['epsg']} (metadata: {meta['crs'].get('epsg')}, "
                                                             f"{meta['crs'].get('source')})",
                  "1.3.0 shifted": _shift(inp, d), "1.3.0 status": "ok" + ("; " + " / ".join(notes) if notes else "")})
    else:
        r.update({"1.3.0 status": _status(d130)})
    r["SmartTile 2.4.3 on 1.3.0"] = _smarttile(os.path.join(run, "smarttile", k))
    return r


def main(run, out_tsv):
    rows = [row(run, k) for k in CASES]
    with open(out_tsv, "w", newline="") as f:
        w = csv.DictWriter(f, COLS, delimiter="\t", extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, "") for c in COLS})


if __name__ == "__main__":
    main(*sys.argv[1:3])
