"""Run two versions of the Python tool (e.g. the faithful 1.2.1 port and 1.3.0) on a corpus
and list every changed output with its reason.

Usage
  python compare/compare_versions.py run   --corpus LIST --tool-dir DIR --out OUTDIR [--parallel 4]
  python compare/compare_versions.py diff  --base OUTDIR_A --new OUTDIR_B --reasons compare/reasons.py > changes.md

LIST lines: case|input|method|extra   (extra = shell-quoted options)
Runs on the host as the calling user with GALAXY_SLOTS=4, GALAXY_MEMORY_MB=8192.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import shlex
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(__file__))
import compare as cmp  # noqa: E402


def read_corpus(path):
    out = []
    for line in open(path):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        case, inp, method, extra = (line.split("|") + ["", "", ""])[:4]
        out.append((case, inp, method or "single_file", extra))
    return out


def run_one(tool_dir, outdir, case, inp, method, extra, python):
    d = os.path.join(outdir, case)
    os.makedirs(os.path.join(d, "out"), exist_ok=True)
    for f in os.listdir(os.path.join(d, "out")):
        os.remove(os.path.join(d, "out", f))
    cmd = [python, "-m", "pc_standard", "--dataset-path", inp, "--output-dir", os.path.join(d, "out"),
           "--method", method] + shlex.split(extra)
    env = dict(os.environ, PYTHONPATH=tool_dir, GALAXY_SLOTS="4", GALAXY_MEMORY_MB="8192")
    t0 = time.time()
    p = subprocess.run(cmd, capture_output=True, text=True, env=env)
    info = {"rc": p.returncode, "wall_s": round(time.time() - t0, 2), "stderr_tail": p.stderr[-1500:],
            "error": cmp._last_error(p.stderr)}
    json.dump(info, open(os.path.join(d, "run.json"), "w"), indent=1)
    return case, info["rc"]


def cmd_run(a):
    cases = read_corpus(a.corpus)
    with ThreadPoolExecutor(a.parallel) as ex:
        for case, rc in ex.map(lambda c: run_one(a.tool_dir, a.out, *c, sys.executable), cases):
            print(f"{case}: rc={rc}", flush=True)


def diff_case(base, new, case):
    d = cmp.Diffs()
    rb = cmp._load(os.path.join(base, case, "run.json")) or {}
    rn = cmp._load(os.path.join(new, case, "run.json")) or {}
    if rb.get("rc") != rn.get("rc"):
        d.add("exit status", "rc", rb.get("rc"), rn.get("rc"), "exit")
    if (rb.get("error") or "") != (rn.get("error") or ""):
        d.add("exit status", "error", rb.get("error"), rn.get("error"), "error")
    ob, on = os.path.join(base, case, "out"), os.path.join(new, case, "out")
    fb = sorted(os.listdir(ob)) if os.path.isdir(ob) else []
    fn = sorted(os.listdir(on)) if os.path.isdir(on) else []
    for f in fb:
        if f not in fn:
            d.add(f, "(file)", "present", "absent", "file")
    for f in fn:
        if f not in fb:
            d.add(f, "(file)", "absent", "present", "file")
    for f in fb:
        if f not in fn:
            continue
        a, b = os.path.join(ob, f), os.path.join(on, f)
        low = f.lower()
        try:
            if low.endswith((".laz", ".las")):
                cmp.compare_laz(a, b, f, d)
            elif low.endswith(".geojson"):
                cmp.compare_geojson(a, b, f, d)
            elif low.endswith(".log.jsonl"):
                cmp.compare_logs(a, b, f, d)
            elif low.endswith(".json"):
                cmp.compare_json(json.load(open(a)), json.load(open(b)), "", f, d)
        except Exception as e:  # noqa: BLE001
            d.add(f, "(compare error)", "", repr(e), "compare")
    return d.items


def load_reasons(path):
    spec = importlib.util.spec_from_file_location("reasons", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.REASONS


def classify(reasons, case, item):
    """All matching reasons (a change can have several causes), or None."""
    text = f"{item['file']} {item['key']}"
    hits = []
    for rc, rk, why in reasons:
        if re.search(rc, case) and re.search(rk, text) and why not in hits:
            hits.append(why)
    if not hits:
        return None
    labels = sorted({m for h in hits for m in re.findall(r"fix \d+", h)}, key=lambda x: int(x.split()[1]))
    return " + ".join(labels)


def cmd_diff(a):
    reasons = load_reasons(a.reasons)
    cases = sorted(c for c in os.listdir(a.new) if os.path.isdir(os.path.join(a.new, c)))
    total = unexplained = 0
    lines = ["| case | output | key | 1.2.1 port | 1.3.0 | reason |", "|---|---|---|---|---|---|"]
    summary = {}
    for case in cases:
        items = diff_case(a.base, a.new, case)
        for it in items:
            why = classify(reasons, case, it)
            total += 1
            if why is None:
                unexplained += 1
                why = "**UNEXPLAINED**"
            summary.setdefault(why, set()).add(case)
            rv = str(it["r"]).replace("|", "\\|").replace("\n", " ")[:120]
            pv = str(it["py"]).replace("|", "\\|").replace("\n", " ")[:120]
            lines.append(f"| {case} | {it['file']} | {it['key'][:80]} | {rv} | {pv} | {why} |")
    print(f"{total} changed outputs in {len(cases)} cases, {unexplained} unexplained.\n")
    print("Reasons:\n")
    for _, _, why in reasons:
        print(f"- {why}")
    print()
    print("| reason | cases |\n|---|---|")
    for why, cs in sorted(summary.items()):
        print(f"| {why} | {len(cs)}: {', '.join(sorted(cs))[:400]} |")
    print("\n" + "\n".join(lines))
    sys.exit(1 if unexplained else 0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "diff"])
    ap.add_argument("--corpus")
    ap.add_argument("--tool-dir")
    ap.add_argument("--out")
    ap.add_argument("--parallel", type=int, default=4)
    ap.add_argument("--base")
    ap.add_argument("--new")
    ap.add_argument("--reasons", default=os.path.join(os.path.dirname(__file__), "reasons.py"))
    a = ap.parse_args()
    cmd_run(a) if a.cmd == "run" else cmd_diff(a)


if __name__ == "__main__":
    main()
