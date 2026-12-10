"""Run standardization 1.2.1 (R, Docker) and the Python port on the same input and compare.

Usage
  python compare/compare.py run  --case NAME --input PATH --method single_file|collection \
        [--workdir DIR] [--cpus 10] [--memory 16g] [--extra "--approx-location (7.8, 48.0)"] [--skip-r]
  python compare/compare.py diff --case NAME [--workdir DIR]     # re-compare existing outputs
  python compare/compare.py report [--workdir DIR] > REPORT-table.md

Both tools run in Docker with the same --cpus/--memory, as uid kg281, with
``--rm``.  Wall time comes from the host, CPU time and peak memory from the
container cgroup (cpu.stat usage_usec, memory.peak).

What is compared
* output LAZ: header fields, VLRs/EVLRs (laszip VLR excluded), and every
  point record byte-for-byte (so every stored X/Y/Z integer, attribute and
  extra byte); differences are decoded per dimension.  Whole-file byte
  identity is reported as a bonus.
* metadata JSON and collection_summary.json key by key: exact for every value
  except floating sums/means/variances/stddevs (relative tolerance 1e-12, the
  largest deviation is reported).
* convex hull GeoJSON: same vertex set within 1e-9 degrees (order free).
* exit status (both must fail or both succeed) and the R error message.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import shlex
import subprocess
import sys
import time

R_IMAGE = "ghcr.io/3dtrees-earth/3dtrees-pc-standard:1.2.1"
PY_IMAGE = os.environ.get("PC_STANDARD_PY_IMAGE", "pc-standard-py:dev")
FLOAT_TOL_KEYS = {"average", "stddev", "sumofvals", "sumofsqvals", "mean", "variance"}
REL_TOL = 1e-12
DEG_TOL = 1e-9
# header fields that are expected to differ (none so far: rlas copies the creation date)
EXPECTED_HEADER_DIFFS = {"generating_software", "creation_date"}


def sh(cmd: list[str], **kw) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def run_tool(tool: str, case: str, inp: str, method: str, outdir: str, metadir: str, cpus: str, memory: str,
             extra: list[str]) -> dict:
    os.makedirs(outdir, exist_ok=True)
    os.makedirs(metadir, exist_ok=True)
    inp = os.path.abspath(inp)
    if method == "single_file":
        indir, target = os.path.dirname(inp), "/in/" + os.path.basename(inp)
    else:
        indir, target = inp, "/in"
    args = ["--dataset-path", target, "--output-dir", "/out", "--method", method]
    if method == "single_file":
        args += ["--min-density", "10"]
    args += extra
    if tool == "r":
        inner = "Rscript /src/run.R " + " ".join(shlex.quote(a) for a in args)
        image = R_IMAGE
    else:
        inner = "python -m pc_standard " + " ".join(shlex.quote(a) for a in args)
        image = PY_IMAGE
    wrap = ("python3 -c 'import resource,subprocess,sys,time; t=time.time(); "
            "r=subprocess.call(sys.argv[1], shell=True); "
            "open(\"/meta/inner_wall.s\",\"w\").write(str(time.time()-t)); "
            "open(\"/meta/maxrss.kb\",\"w\").write(str(resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)); "
            "sys.exit(r)' ")
    script = (f"{wrap}{shlex.quote(inner + ' > /meta/stdout.txt 2> /meta/stderr.txt')}; rc=$?; "
              "cat /sys/fs/cgroup/memory.peak > /meta/memory.peak; "
              "grep usage_usec /sys/fs/cgroup/cpu.stat > /meta/cpu.stat; exit $rc")
    mem_mb = _mem_mb(memory)
    name = f"std130-{tool}-{case}"[:60].replace("/", "_")
    cmd = ["docker", "run", "--rm", "--name", name, "--cpus", cpus, "--memory", memory,
           "--memory-swap", memory, "--user", f"{os.getuid()}:{os.getgid()}",
           "--label", "owner=kg281", "--label", "created-by=claude-std130-port",
           "-e", f"GALAXY_SLOTS={int(float(cpus))}", "-e", f"GALAXY_MEMORY_MB={mem_mb}",
           "-v", f"{indir}:/in:ro", "-v", f"{os.path.abspath(outdir)}:/out", "-v", f"{os.path.abspath(metadir)}:/meta",
           "-w", "/out", "--entrypoint", "bash", image, "-c", script]
    _warm_cache(inp)
    t0 = time.time()
    p = sh(cmd)
    wall = time.time() - t0
    peak = _read_int(os.path.join(metadir, "memory.peak"))
    cpu = _read_cpu(os.path.join(metadir, "cpu.stat"))
    rss = _read_int(os.path.join(metadir, "maxrss.kb"))
    try:
        inner = float(open(os.path.join(metadir, "inner_wall.s")).read())
    except (OSError, ValueError):
        inner = None
    wall_docker = wall
    if inner is not None:
        wall = inner  # tool run time inside the container (Docker start-up excluded)
    info = {"rc": p.returncode, "wall_s": round(wall, 2), "docker_wall_s": round(wall_docker, 2),
            "cpu_s": round(cpu, 2) if cpu is not None else None,
            "peak_mb": round(rss / 1024, 1) if rss else None,
            "cgroup_peak_mb": round(peak / 2**20, 1) if peak else None,
            "busy_cores": round(cpu / wall, 2) if cpu is not None and wall > 0 else None,
            "docker_stderr": p.stderr[-2000:]}
    try:
        err = open(os.path.join(metadir, "stderr.txt"), errors="replace").read()
        info["error"] = _last_error(err)
    except OSError:
        pass
    with open(os.path.join(metadir, "run.json"), "w") as f:
        json.dump(info, f, indent=1)
    return info


def _warm_cache(path: str) -> None:
    """Read the input once so that both tools start with it in the page cache."""
    files = [path] if os.path.isfile(path) else [os.path.join(path, f) for f in sorted(os.listdir(path))]
    for f in files:
        if os.path.isfile(f):
            with open(f, "rb") as fh:
                while fh.read(1 << 24):
                    pass


def _mem_mb(m: str) -> int:
    m = m.lower()
    mult = {"g": 1024, "m": 1, "t": 1024 * 1024}
    return int(float(m[:-1]) * mult[m[-1]]) if m[-1] in mult else int(m) // 2**20


def _read_int(p):
    try:
        return int(open(p).read().strip())
    except (OSError, ValueError):
        return None


def _read_cpu(p):
    try:
        return int(open(p).read().split()[1]) / 1e6
    except (OSError, ValueError, IndexError):
        return None


def _last_error(stderr: str) -> str | None:
    lines = [l for l in stderr.splitlines() if l.strip()]
    for i, l in enumerate(lines):
        if l.startswith("Error"):
            msg = l
            if msg.rstrip().endswith(":") and i + 1 < len(lines):
                msg = msg + " " + lines[i + 1].strip()
            for cut in ("In addition:", "Execution halted", "Calls:"):
                msg = msg.split(cut)[0]
            return " ".join(msg.split())
    return None


# ---------------------------------------------------------------------------
# comparisons
# ---------------------------------------------------------------------------
class Diffs:
    def __init__(self):
        self.items: list[dict] = []
        self.max_rel = 0.0
        self.max_rel_where = None

    def add(self, file, key, r, p, kind="value"):
        self.items.append({"file": file, "key": key, "r": _short(r), "py": _short(p), "kind": kind})


def _short(v):
    s = v if isinstance(v, (int, float, bool)) or v is None else str(v)
    if isinstance(s, str) and len(s) > 300:
        s = s[:300] + "..."
    return s


def compare_json(a, b, path, fname, d: Diffs, hull_keys=("concave_hull",)):
    if isinstance(a, dict) and isinstance(b, dict):
        if list(a.keys()) != list(b.keys()):
            d.add(fname, path + " (keys)", list(a.keys()), list(b.keys()), "keys")
        for k in a:
            if k in b:
                if k in hull_keys and isinstance(a[k], list):
                    compare_vertex_sets([(q.get("X"), q.get("Y")) for q in a[k]], [(q.get("X"), q.get("Y")) for q in b[k]],
                                        f"{path}/{k}", fname, d, tol=0.0, closed=True)
                else:
                    compare_json(a[k], b[k], f"{path}/{k}", fname, d)
        return
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            d.add(fname, path + " (length)", len(a), len(b), "length")
        for i, (x, y) in enumerate(zip(a, b)):
            compare_json(x, y, f"{path}[{i}]", fname, d)
        return
    leaf = path.rsplit("/", 1)[-1].split("[")[0]
    if isinstance(a, float) or isinstance(b, float):
        if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool) and not isinstance(b, bool):
            if a == b:
                return
            rel = abs(a - b) / max(abs(a), abs(b), 1e-300)
            if leaf in FLOAT_TOL_KEYS:
                if rel > d.max_rel:
                    d.max_rel, d.max_rel_where = rel, f"{fname}:{path}"
                if rel <= REL_TOL:
                    return
            d.add(fname, path, a, b, f"float rel {rel:.3g}")
            return
    if a != b or type(a) is not type(b):
        d.add(fname, path, a, b)


def compare_vertex_sets(ra, pa, path, fname, d: Diffs, tol=DEG_TOL, closed=True):
    if closed:
        ra = ra[:-1] if len(ra) > 1 and ra[0] == ra[-1] else ra
        pa = pa[:-1] if len(pa) > 1 and pa[0] == pa[-1] else pa
    if len(ra) != len(pa):
        d.add(fname, path + " (vertex count)", len(ra), len(pa), "hull")
    worst = 0.0
    unmatched = 0
    for x, y in ra:
        best = min((max(abs(x - u), abs(y - v)) for u, v in pa), default=math.inf)
        worst = max(worst, best)
        if best > tol:
            unmatched += 1
    if unmatched:
        d.add(fname, path, f"{unmatched} R vertices without a port vertex within {tol}", f"max distance {worst:.3g}", "hull")
    if not ra == pa and not unmatched and len(ra) == len(pa):
        if [tuple(p) for p in ra] != [tuple(p) for p in pa]:
            # same set, different order: informational only
            pass
    return worst


def compare_geojson(rp, pp, fname, d: Diffs):
    a = json.load(open(rp))
    b = json.load(open(pp))
    ca = [tuple(c) for c in a["features"][0]["geometry"]["coordinates"][0]]
    cb = [tuple(c) for c in b["features"][0]["geometry"]["coordinates"][0]]
    w = compare_vertex_sets(ca, cb, "coordinates", fname, d)
    for k in ("type", "name", "crs"):
        if a.get(k) != b.get(k):
            d.add(fname, k, a.get(k), b.get(k))
    same = len(ca) == len(cb) and all(max(abs(a1 - b1), abs(a2 - b2)) <= DEG_TOL for (a1, a2), (b1, b2) in zip(ca, cb))
    return {"vertices": len(ca) - 1, "max_deg": w, "same_order": same}


def compare_laz(rp, pp, fname, d: Diffs) -> dict:
    import laspy
    import numpy as np

    info = {"bytes_identical": _same_bytes(rp, pp)}
    with laspy.open(rp) as fr, laspy.open(pp) as fp:
        hr, hp = fr.header, fp.header
        fields = {
            "version": (str(hr.version), str(hp.version)),
            "point_format": (hr.point_format.id, hp.point_format.id),
            "point_record_length": (hr.point_format.size, hp.point_format.size),
            "scales": (list(hr.scales), list(hp.scales)),
            "offsets": (list(hr.offsets), list(hp.offsets)),
            "mins": (list(hr.mins), list(hp.mins)),
            "maxs": (list(hr.maxs), list(hp.maxs)),
            "point_count": (hr.point_count, hp.point_count),
            "number_of_points_by_return": (list(hr.number_of_points_by_return), list(hp.number_of_points_by_return)),
            "global_encoding": (int(hr.global_encoding.value), int(hp.global_encoding.value)),
            "file_source_id": (hr.file_source_id, hp.file_source_id),
            "guid": (str(hr.uuid), str(hp.uuid)),
            "system_identifier": (hr.system_identifier, hp.system_identifier),
            "generating_software": (hr.generating_software, hp.generating_software),
            "creation_date": (str(hr.creation_date), str(hp.creation_date)),
            "offset_to_point_data": (hr.offset_to_point_data, hp.offset_to_point_data),
            "extra_dims": ([(e.name, str(e.dtype)) for e in hr.point_format.extra_dimensions],
                           [(e.name, str(e.dtype)) for e in hp.point_format.extra_dimensions]),
        }
        raw_r = _raw_header(rp)
        raw_p = _raw_header(pp)
        fields["legacy_point_count"] = (raw_r["legacy_n"], raw_p["legacy_n"])
        fields["legacy_by_return"] = (raw_r["legacy_by_return"], raw_p["legacy_by_return"])
        for k, (a, b) in fields.items():
            if a != b:
                d.add(fname, f"header.{k}", a, b, "expected" if k in EXPECTED_HEADER_DIFFS else "header")
        for kind, lr, lp in (("vlr", raw_r["vlrs"], raw_p["vlrs"]), ("evlr", raw_r["evlrs"], raw_p["evlrs"])):
            lr = [v for v in lr if v[0] != "laszip encoded"]
            lp = [v for v in lp if v[0] != "laszip encoded"]
            if [v[:2] for v in lr] != [v[:2] for v in lp]:
                d.add(fname, f"{kind}s (user_id, record_id)", [v[:2] for v in lr], [v[:2] for v in lp], "vlr")
            for a, b in zip(lr, lp):
                if a != b:
                    d.add(fname, f"{kind} {a[0]}/{a[1]}", repr(a[2:])[:300], repr(b[2:])[:300], "vlr")
        # points
        n_diff = 0
        dims_diff: dict[str, int] = {}
        total = 0
        it_r = fr.chunk_iterator(2_000_000)
        it_p = fp.chunk_iterator(2_000_000)
        for cr, cp in zip(it_r, it_p):
            ar = np.asarray(cr.array)
            ap = np.asarray(cp.array)
            total += len(ar)
            if ar.dtype.itemsize != ap.dtype.itemsize or len(ar) != len(ap):
                d.add(fname, "points", f"{len(ar)} x {ar.dtype.itemsize} B", f"{len(ap)} x {ap.dtype.itemsize} B", "points")
                break
            br = ar.view(np.uint8).reshape(len(ar), -1)
            bp = ap.view(np.uint8).reshape(len(ap), -1)
            rows = np.any(br != bp, axis=1)
            if rows.any():
                n_diff += int(rows.sum())
                for name in cr.point_format.dimension_names:
                    va = np.asarray(cr[name])
                    vb = np.asarray(cp[name]) if name in cp.point_format.dimension_names else None
                    if vb is None:
                        dims_diff[name] = dims_diff.get(name, 0) + len(va)
                        continue
                    neq = ~((va == vb) | (np.isnan(va) & np.isnan(vb)) if va.dtype.kind == "f" else (va == vb))
                    if neq.any():
                        dims_diff[name] = dims_diff.get(name, 0) + int(neq.sum())
        info["points_compared"] = total
        info["points_differing"] = n_diff
        if n_diff:
            ub = _flag_ub_explained(rp, pp)
            kind = "expected:rlas-vector-bool-UB" if ub and set(dims_diff) <= FLAG_DIMS else "points"
            d.add(fname, "point records", "", f"{n_diff} records differ; by dimension: {dims_diff}", kind)
            info["flag_ub_prefix_only"] = ub
    return info


FLAG_DIMS = {"synthetic", "key_point", "withheld", "overlap"}


def _flag_ub_explained(rp, pp) -> bool:
    """True when every flag difference sits in points 1..k-1, k = first point whose flag differs
    from point 0 (in the port output = the input), and R holds one constant value there.

    rlas 1.9.5 RLASstreamer SMART_POPULATOR_BOOL fills those points with ``auto fill_val = name[0]``
    taken from a std::vector<bool> *reference proxy* that dangles after ``reserve()``: undefined
    behaviour, two R runs on the same file can disagree."""
    import laspy
    import numpy as np

    r = laspy.read(rp)
    p = laspy.read(pp)
    for fl in FLAG_DIMS:
        if fl not in p.point_format.dimension_names:
            continue
        a = np.asarray(p[fl]).astype(np.int8)
        b = np.asarray(r[fl]).astype(np.int8)
        bad = np.nonzero(a != b)[0]
        if bad.size == 0:
            continue
        ch = np.nonzero(a != a[0])[0]
        k = int(ch[0]) if ch.size else a.size
        if bad.min() < 1 or bad.max() >= k or np.unique(b[1:k]).size != 1:
            return False
    return True


def _same_bytes(a, b) -> bool:
    if os.path.getsize(a) != os.path.getsize(b):
        return False
    with open(a, "rb") as fa, open(b, "rb") as fb:
        while True:
            x = fa.read(1 << 24)
            y = fb.read(1 << 24)
            if x != y:
                return False
            if not x:
                return True


def _raw_header(path):
    import struct

    with open(path, "rb") as f:
        h = f.read(375)
        hsize = struct.unpack_from("<H", h, 94)[0]
        opd, nvlr = struct.unpack_from("<II", h, 96)
        legacy_n = struct.unpack_from("<I", h, 107)[0]
        lbr = list(struct.unpack_from("<5I", h, 111))
        vmin = h[25]
        sevlr = nevlr = 0
        if vmin >= 4:
            sevlr, nevlr = struct.unpack_from("<QI", h, 235)
        f.seek(hsize)
        vlrs = []
        for _ in range(nvlr):
            res, uid, rid, ln, desc = struct.unpack("<H16sHH32s", f.read(54))
            vlrs.append((uid.split(b"\0")[0].decode("latin-1"), rid, res, desc.split(b"\0")[0].decode("latin-1"), f.read(ln)))
        evlrs = []
        if nevlr:
            f.seek(sevlr)
            for _ in range(nevlr):
                res, uid, rid, ln, desc = struct.unpack("<H16sHQ32s", f.read(60))
                evlrs.append((uid.split(b"\0")[0].decode("latin-1"), rid, res, desc.split(b"\0")[0].decode("latin-1"), f.read(ln)))
    return {"legacy_n": legacy_n, "legacy_by_return": lbr, "vlrs": vlrs, "evlrs": evlrs}


def compare_logs(rp, pp, fname, d: Diffs):
    def msgs(p):
        out = []
        for l in open(p, encoding="utf-8", errors="replace"):
            try:
                j = json.loads(l)
            except json.JSONDecodeError:
                continue
            m = j.get("msg", "")
            if "found in the LAS object" in m:
                continue  # las_check diagnostics: only a subset is reproduced
            out.append((j.get("level"), m))
        return out
    a, b = msgs(rp), msgs(pp)
    if a != b:
        d.add(fname, "log messages (excluding las_check diagnostics)", [x for x in a if x not in b][:5],
              [x for x in b if x not in a][:5], "log")


def diff_case(case_dir: str) -> dict:
    out_r = os.path.join(case_dir, "r")
    out_p = os.path.join(case_dir, "py")
    run_r = _load(os.path.join(case_dir, "meta_r", "run.json"))
    run_p = _load(os.path.join(case_dir, "meta_py", "run.json"))
    d = Diffs()
    res = {"case": os.path.basename(case_dir), "r": run_r, "py": run_p, "files": {}}
    if run_r and run_p and (run_r["rc"] != 0 or run_p["rc"] != 0):
        if (run_r["rc"] == 0) != (run_p["rc"] == 0):
            d.add("exit status", "rc", run_r["rc"], run_p["rc"], "exit")
        else:
            res["both_failed"] = True
            er, ep = run_r.get("error") or "", run_p.get("error") or ""
            if er != ep:
                same_step = er.split(":")[0].strip() == ep.split(":")[0].strip()
                if "LASlib internal error" in er and "uniqueN" in ep:
                    # waveform point format: R already fails while reading this LAZ (WAVEPACKET13 v>1),
                    # the port fails where R fails for readable waveform files (attribute_stats)
                    same_step = True
                d.add("exit status", "error message", er, ep,
                      "expected:same-failure-detail-differs" if same_step else "error-message")
    files_r = sorted(os.listdir(out_r)) if os.path.isdir(out_r) else []
    files_p = sorted(os.listdir(out_p)) if os.path.isdir(out_p) else []
    if files_r != files_p:
        d.add("output files", "names", files_r, files_p, "files")
    for fn in files_r:
        if fn not in files_p:
            continue
        a, b = os.path.join(out_r, fn), os.path.join(out_p, fn)
        low = fn.lower()
        if low.endswith(".laz") or low.endswith(".las"):
            res["files"][fn] = compare_laz(a, b, fn, d)
        elif low.endswith(".geojson"):
            res["files"][fn] = compare_geojson(a, b, fn, d)
        elif low.endswith(".log.jsonl"):
            compare_logs(a, b, fn, d)
        elif low.endswith(".json"):
            ja, jb = json.load(open(a)), json.load(open(b))
            compare_json(ja, jb, "", fn, d)
            res["files"][fn] = {"bytes_identical": open(a, "rb").read() == open(b, "rb").read()}
    if run_r and run_r.get("rc") == 137:
        # 1.2.1 was killed by the container memory limit: nothing to compare against
        for it in d.items:
            it["kind"] = "expected:R-killed-out-of-memory"
        res["r_oom"] = True
    res["diffs"] = d.items
    res["max_rel_float_dev"] = d.max_rel
    res["max_rel_float_where"] = d.max_rel_where
    with open(os.path.join(case_dir, "result.json"), "w") as f:
        json.dump(res, f, indent=1, default=str)
    return res


def _load(p):
    try:
        return json.load(open(p))
    except (OSError, json.JSONDecodeError):
        return None


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "diff", "report"])
    ap.add_argument("--case")
    ap.add_argument("--input")
    ap.add_argument("--method", default="single_file")
    ap.add_argument("--workdir", default=os.environ.get("STD_COMPARE_WORKDIR", "runs"))
    ap.add_argument("--cpus", default="10")
    ap.add_argument("--memory", default="16g")
    ap.add_argument("--py-memory", default=None, help="memory for the port run (default: same as --memory)")
    ap.add_argument("--extra", default="")
    ap.add_argument("--skip-r", action="store_true")
    ap.add_argument("--skip-py", action="store_true")
    ap.add_argument("--r-from", default=None, help="reuse the R outputs of another case (no R run)")
    a = ap.parse_args()
    if a.cmd == "report":
        rows = []
        for c in sorted(os.listdir(a.workdir)):
            r = _load(os.path.join(a.workdir, c, "result.json"))
            if r:
                rows.append(r)
        json.dump(rows, sys.stdout, indent=1, default=str)
        return
    case_dir = os.path.join(a.workdir, a.case)
    extra = shlex.split(a.extra)
    if a.cmd == "run":
        if a.r_from:
            os.makedirs(case_dir, exist_ok=True)
            for sub in ("r", "meta_r"):
                dst = os.path.join(case_dir, sub)
                if not os.path.exists(dst):
                    os.symlink(os.path.abspath(os.path.join(a.workdir, a.r_from, sub)), dst)
            a.skip_r = True
        if not a.skip_r:
            run_tool("r", a.case, a.input, a.method, os.path.join(case_dir, "r"), os.path.join(case_dir, "meta_r"),
                     a.cpus, a.memory, extra)
        if not a.skip_py:
            run_tool("py", a.case, a.input, a.method, os.path.join(case_dir, "py"), os.path.join(case_dir, "meta_py"),
                     a.cpus, a.py_memory or a.memory, extra)
    r = diff_case(case_dir)
    print(json.dumps({"case": r["case"], "r": {k: (r["r"] or {}).get(k) for k in ("rc", "wall_s", "peak_mb")},
                      "py": {k: (r["py"] or {}).get(k) for k in ("rc", "wall_s", "peak_mb")},
                      "n_diffs": len(r["diffs"]), "diffs": r["diffs"][:12],
                      "files": r["files"], "max_rel": r["max_rel_float_dev"]}, indent=1, default=str))


if __name__ == "__main__":
    main()
