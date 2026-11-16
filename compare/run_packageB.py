"""Run std-1.3.0 on the package B originals and write compare/packageB.md.

Usage: python compare/run_packageB.py INPUTS_DIR RUNS_DIR OUT_MD
Each file runs once as is; datasets that need a stored CRS run a second time with
--source-crs <expected EPSG> --source-crs-origin uploader.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

EXPECTED = ("223:~32632 404:~32632 1214:~32617 1285:~32617 1290:~32617 1291:~32617 1292:~32617 1368:~31983 "
            "1796:~32611 1797:~32611 1798:~32611 1920:28356 1938:28356 1940:28356 1942:28356 1943:28356 1944:28356 "
            "1945:28356 1946:28356 1947:28356 1948:28356 1949:28356 1950:28356 1951:28356 1957:28356 1958:28356 "
            "1959:28356 1961:28356 1983:32632 1984:~32632 1985:~32632 1986:~32632 1987:~32632 1988:~32632 "
            "1989:~32632 1990:~32632 2002:28356 2003:28356 2004:28356 2005:32632 2006:~32632 2007:~32632 "
            "2008:~32632 2009:~32632 2351:~8353 2577:~4326 3248:2056 3643:4326 3650:4326 3684:4326 3782:~32632")
EXP = {int(k): (v.lstrip("~"), v.startswith("~")) for k, v in (t.split(":") for t in EXPECTED.split())}
NEEDS_SOURCE = {1214, 1285, 1290, 1291, 1292, 1368, 2351, 3248}
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run(inp, out, extra):
    os.makedirs(out, exist_ok=True)
    env = dict(os.environ, PYTHONPATH=REPO, GALAXY_SLOTS="8", GALAXY_MEMORY_MB="24000")
    p = subprocess.run([sys.executable, "-m", "pc_standard", "--dataset-path", inp, "--output-dir", out] + extra,
                       capture_output=True, text=True, env=env)
    err = [l for l in p.stderr.splitlines() if l.startswith("Error")]
    return p.returncode, (err[0] if err else "")


def summarise(ds, f, out, rc, err, mode):
    exp, approx = EXP[ds]
    row = {"ds": ds, "file": f, "mode": mode, "expected": ("~" if approx else "") + exp, "rc": rc}
    if rc != 0:
        row.update(found="–", source="–", plausible="–", converted="–", result="FAIL", note=err)
        return row
    name = os.path.splitext(f)[0]
    d = json.load(open(os.path.join(out, name + ".json")))
    crs = d["crs"]
    conv = d["conversion"] or {}
    problems = [r for r in d["repairs"] if r.startswith("File CRS not usable")]
    before = json.loads(d["before_standardization"]["crs"])["input"][0][0] if d["before_standardization"]["crs"] else None
    found_epsg = None
    if crs["source"] != "local":
        found_epsg = (conv and None) or crs["epsg"]
        if conv:  # the CRS that was found is the source of the conversion
            found_epsg = before[5:] if isinstance(before, str) and before.startswith("EPSG:") else conv.get("source_crs")
    row.update(found=str(found_epsg) if found_epsg else "none", source=crs["source"],
               plausible="no: " + problems[0][len("File CRS not usable: "):] if problems else "yes",
               converted=f"EPSG:{conv['target_epsg']}" if conv else "no")
    row["result"] = "PASS" if str(found_epsg) == exp else "FAIL"
    row["note"] = "; ".join(x for x in crs.get("repairs", [])[:2])
    return row


def main(inputs, runs, out_md):
    jobs = []
    for ds in sorted(int(x) for x in os.listdir(inputs)):
        for f in sorted(os.listdir(os.path.join(inputs, str(ds)))):
            inp = os.path.join(inputs, str(ds), f)
            jobs.append((ds, f, inp, os.path.join(runs, str(ds), f, "plain"), [], "as is"))
            if ds in NEEDS_SOURCE:
                jobs.append((ds, f, inp, os.path.join(runs, str(ds), f, "uploader"),
                             ["--source-crs", EXP[ds][0], "--source-crs-origin", "uploader"], "uploader CRS"))

    def go(j):
        ds, f, inp, out, extra, mode = j
        rc, err = run(inp, out, extra)
        r = summarise(ds, f, out, rc, err, mode)
        print(f"{ds} {f} {mode}: {r['result']}", flush=True)
        return r

    with ThreadPoolExecutor(4) as ex:
        rows = list(ex.map(go, jobs))
    lines = ["| dataset | file | run | expected EPSG | CRS found | where | plausible | converted | result | note |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['ds']} | {r['file']} | {r['mode']} | {r['expected']} | {r['found']} | {r['source']} | "
                     f"{r['plausible']} | {r['converted']} | **{r['result']}** | {str(r['note']).replace('|', '/')[:160]} |")
    plain = [r for r in rows if r["mode"] == "as is"]
    upl = [r for r in rows if r["mode"] != "as is"]
    head = (f"# Package B originals vs 1.3.0\n\n"
            f"- Runs as is: {sum(r['result'] == 'PASS' for r in plain)} of {len(plain)} files pass.\n"
            f"- Runs with the expected EPSG as uploader CRS: {sum(r['result'] == 'PASS' for r in upl)} of {len(upl)} pass.\n"
            f"- PASS means the CRS that 1.3.0 found (before any conversion) is the expected EPSG.\n"
            f"- ~ marks an EPSG that is expected but not named exactly in the file.\n\n")
    open(out_md, "w").write(head + "\n".join(lines) + "\n")


if __name__ == "__main__":
    main(*sys.argv[1:4])
