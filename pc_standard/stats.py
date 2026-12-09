"""Streaming port of ``attribute_stats()`` from helper_functions.R (1.2.1).

R semantics reproduced:
* ``sum`` of an integer vector accumulates exactly and returns an R integer,
  or an R double when the total leaves the int32 range (R >= 4.x).
* ``sum`` of doubles accumulates sequentially in x87 long double
  (``LDOUBLE``), as does ``sum((as.numeric(vec))^2)``.  Sequential order is
  kept with ``np.cumsum`` in ``np.longdouble`` across chunks.
* ``median`` and ``data.table::uniqueN`` only when ``count <= 1e7``
  (``exact_summary_limit``); they need the full column, which is kept in
  memory only below that limit.
* logical columns are not numeric: min/max/mean/... are NA, ``n`` is NA.
"""
from __future__ import annotations

import atexit
import math
import os
import shutil
import tempfile
import threading

import numpy as np

from .lasio import INT_NA
from .rjson import RList, RVec

EXACT_SUMMARY_LIMIT = 10_000_000  # 1.2.1 only
# Distinct values one column keeps in memory before its sorted counting table goes to
# scratch disk. Statistics stay exact at any size: the tables on disk are merged in
# bounded blocks at the end. configure() sets it from the memory grant.
MEMORY_DISTINCT = 12_000_000
_MERGE_BLOCK_BYTES = 256 * 1024 * 1024
_scratch = {"dir": None, "files": 0, "bytes": 0}
_scratch_lock = threading.Lock()


def configure(memory_mb: int, scratch_dir: str | None = None) -> None:
    """Size the in-memory counting tables from the memory grant (about 30 % of it).

    A table entry costs 16 bytes, and compacting a table briefly needs about three
    times that; up to eight columns are large at once (X, Y, Z, GPS time, ...)."""
    global MEMORY_DISTINCT, _MERGE_BLOCK_BYTES
    budget = int(memory_mb) * 1024 * 1024 * 0.30
    MEMORY_DISTINCT = max(1_000_000, int(budget / (16 * 3 * 8)))
    _MERGE_BLOCK_BYTES = max(32 * 1024 * 1024, int(budget / 4))
    if scratch_dir:
        _scratch["base"] = scratch_dir


def scratch_usage() -> tuple[int, int]:
    """(files, bytes) the counting tables wrote to scratch disk in this run."""
    return _scratch["files"], _scratch["bytes"]


class _DiskRun:
    """A sorted table on scratch disk, read in explicit blocks (no memory map, so the pages
    read do not stay resident and count against the job's memory)."""

    def __init__(self, path: str):
        with open(path, "rb") as f:
            version = np.lib.format.read_magic(f)
            shape, _, dtype = np.lib.format._read_array_header(f, version)
            self.offset = f.tell()
        self.path, self.dtype, self.shape = path, dtype, shape
        self.f = open(path, "rb")

    def read(self, start: int, stop: int) -> np.ndarray:
        self.f.seek(self.offset + start * self.dtype.itemsize)
        return np.fromfile(self.f, dtype=self.dtype, count=stop - start)

    def close(self) -> None:
        self.f.close()


def _scratch_dir() -> str:
    with _scratch_lock:
        if _scratch["dir"] is None:
            d = tempfile.mkdtemp(prefix="pc_standard_stats_", dir=_scratch.get("base"))
            _scratch["dir"] = d
            atexit.register(shutil.rmtree, d, True)
        return _scratch["dir"]
_I32_MAX = 2147483647
_I32_MIN = -2147483647  # R_INT_MIN; -2^31 is NA


class ColumnStats:
    __slots__ = ("name", "kind", "count", "nulls", "mn", "mx", "isum", "lsum", "lsumsq",
                 "keep", "parts", "known_total", "_vals", "_cnts", "spilled", "runs", "run_size",
                 "disk", "_merged")

    def __init__(self, name: str, kind: str, known_total: int):
        self.name = name
        self.kind = kind
        self.count = 0
        self.nulls = 0
        self.mn = None
        self.mx = None
        self.isum = 0
        self.lsum = np.longdouble(0)
        self.lsumsq = np.longdouble(0)
        self.known_total = known_total
        self.keep = False  # 1.3.0: exact statistics come from the counting table at any size
        self.parts: list[np.ndarray] = []
        self._vals = np.empty(0)
        self._cnts = np.empty(0, dtype=np.int64)
        self.spilled = False
        self.runs: list = []  # sorted (values, counts) runs, merged lazily
        self.run_size = 0
        self.disk: list[tuple[str, str]] = []  # sorted (values, counts) tables on scratch disk
        self._merged: dict | None = None  # distinct and ranked values from a disk merge

    # -- exact counting of the stored values (merged across chunks and files) -------------
    def _count(self, v: np.ndarray) -> None:
        if v.size == 0:
            return
        u, c = np.unique(v, return_counts=True)
        self._add_run(u, c.astype(np.int64))

    def _add_run(self, u, c) -> None:
        self._merged = None
        self.runs.append((u, c))
        self.run_size += u.size
        if self.run_size > MEMORY_DISTINCT:
            self._compact()
            if self._vals.size > MEMORY_DISTINCT:
                self._to_disk()
        elif len(self.runs) >= 16:
            self._compact()

    def _to_disk(self) -> None:
        """Move the compacted counting table to scratch disk as one sorted run."""
        d = _scratch_dir()
        with _scratch_lock:
            k = _scratch["files"]
            _scratch["files"] += 2
        base = os.path.join(d, f"{k:06d}")
        cnts = self._cnts
        if cnts.size and int(cnts.max()) < 2**32:
            cnts = cnts.astype(np.uint32)
        np.save(base + "_v.npy", self._vals)
        np.save(base + "_c.npy", cnts)
        with _scratch_lock:
            _scratch["bytes"] += self._vals.nbytes + cnts.nbytes
        self.disk.append((base + "_v.npy", base + "_c.npy"))
        self._vals = np.empty(0)
        self._cnts = np.empty(0, dtype=np.int64)
        self.run_size = 0

    def _compact(self) -> None:
        if not self.runs:
            return
        parts_v = [self._vals] + [r[0] for r in self.runs] if self._vals.size else [r[0] for r in self.runs]
        parts_c = [self._cnts] + [r[1] for r in self.runs] if self._vals.size else [r[1] for r in self.runs]
        dt = np.result_type(*parts_v)
        allv = np.concatenate([p.astype(dt, copy=False) for p in parts_v])
        allc = np.concatenate(parts_c)
        order = np.argsort(allv, kind="stable")
        allv = allv[order]
        allc = allc[order]
        starts = np.flatnonzero(np.concatenate([[True], allv[1:] != allv[:-1]]))
        self._vals = allv[starts]
        self._cnts = np.add.reduceat(allc, starts)
        self.runs = []
        self.run_size = self._vals.size

    @property
    def vals(self):
        self._compact()
        return self._vals

    @property
    def cnts(self):
        self._compact()
        return self._cnts

    def merge_from(self, other: "ColumnStats") -> None:
        """Add the counting table of another file (collection statistics)."""
        self._merged = None
        self.disk.extend(other.disk)
        if other.vals.size:
            self._add_run(other.vals, other.cnts)

    def total(self) -> int:
        """Number of counted (non-missing) values."""
        if self.disk:
            return self._merge()["n"]
        return int(self.cnts.sum())

    def distinct(self) -> int:
        if self.disk:
            return self._merge()["distinct"]
        return int(self.vals.size)

    def _wanted_ranks(self, n: int) -> set[int]:
        half = (n + 1) // 2
        ranks = {half - 1, half} if n > 1 else {0}
        for p in (0.05, 0.95):
            h = (n - 1) * p
            ranks |= {math.floor(h), math.ceil(h)}
        return {r for r in ranks if 0 <= r < n}

    def _merge(self) -> dict:
        """Distinct count and the values at the median and quantile ranks, from the sorted
        tables on disk plus the one in memory, merged block by block (exact, bounded memory)."""
        if self._merged is not None:
            return self._merged
        disk = [(_DiskRun(v), _DiskRun(c)) for v, c in self.disk]
        mem = []
        if self.vals.size:
            mem.append((self.vals, self.cnts))
        sizes = [v.shape[0] for v, _ in disk] + [v.shape[0] for v, _ in mem]
        n = 0
        for _, c in disk:
            for s0 in range(0, c.shape[0], 8_000_000):
                n += int(c.read(s0, min(c.shape[0], s0 + 8_000_000)).sum(dtype=np.int64))
        n += sum(int(c.sum()) for _, c in mem)

        def vals_of(i, a, b):
            return disk[i][0].read(a, b) if i < len(disk) else mem[i - len(disk)][0][a:b]

        def cnts_of(i, a, b):
            return disk[i][1].read(a, b) if i < len(disk) else mem[i - len(disk)][1][a:b]

        def last_of(i, a, b):
            return vals_of(i, b - 1, b)[0]

        k = len(sizes)
        wanted = sorted(self._wanted_ranks(n))
        found: dict[int, object] = {}
        distinct = 0
        seen = 0
        item = 24
        block = max(65_536, _MERGE_BLOCK_BYTES // (item * max(1, k) * 3))
        pos = [0] * k
        wi = 0
        try:
            while True:
                active = [i for i in range(k) if pos[i] < sizes[i]]
                if not active:
                    break
                segs = {i: min(pos[i] + block, sizes[i]) for i in active}
                # everything up to the smallest block end that is not a run's end is complete
                bounds = [last_of(i, pos[i], segs[i]) for i in active if segs[i] < sizes[i]]
                bound = min(bounds) if bounds else None
                vs, cs = [], []
                for i in active:
                    v = np.asarray(vals_of(i, pos[i], segs[i]))
                    take = v.shape[0] if bound is None else int(np.searchsorted(v, bound, side="right"))
                    if take:
                        vs.append(v[:take])
                        cs.append(np.asarray(cnts_of(i, pos[i], pos[i] + take), dtype=np.int64))
                        pos[i] += take
                if not vs:
                    continue
                dt = np.result_type(*vs)
                allv = np.concatenate([x.astype(dt, copy=False) for x in vs])
                allc = np.concatenate(cs)
                order = np.argsort(allv, kind="stable")
                allv, allc = allv[order], allc[order]
                starts = np.flatnonzero(np.concatenate([[True], allv[1:] != allv[:-1]]))
                uv = allv[starts]
                uc = np.add.reduceat(allc, starts)
                distinct += uv.size
                cum = seen + np.cumsum(uc)
                while wi < len(wanted) and wanted[wi] < cum[-1]:
                    found[wanted[wi]] = uv[int(np.searchsorted(cum, wanted[wi] + 1))]
                    wi += 1
                seen = int(cum[-1])
        finally:
            for v, c in disk:
                v.close()
                c.close()
        self._merged = {"n": n, "distinct": distinct, "ranked": found}
        return self._merged

    def _value_at(self, rank: int):
        if self.disk:
            return self._merge()["ranked"][rank]
        cum = np.cumsum(self.cnts)
        return self.vals[int(np.searchsorted(cum, rank + 1))]

    def quantile7(self, p: float):
        """R quantile(type = 7) from the counting table."""
        n = self.total()
        if n == 0:
            return None
        h = (n - 1) * p
        lo = math.floor(h)
        hi = math.ceil(h)
        xlo = float(self._value_at(lo))
        xhi = float(self._value_at(hi))
        if hi == lo or xhi == xlo:
            return xlo
        w = h - lo
        return (1 - w) * xlo + w * xhi

    def add(self, v: np.ndarray) -> None:
        n = v.shape[0]
        if n == 0:
            return
        self.count += n
        if self.kind == "lgl":
            self._count(v.astype(np.int8))
            return
        if self.kind == "int":
            na = v == INT_NA
            nn = int(na.sum())
            vv = v[~na] if nn else v
            self.nulls += nn
            if vv.size:
                m1, m2 = int(vv.min()), int(vv.max())
                self.mn = m1 if self.mn is None else min(self.mn, m1)
                self.mx = m2 if self.mx is None else max(self.mx, m2)
                v64 = vv.astype(np.int64)
                self.isum += int(v64.sum())
                amax = max(abs(m1), abs(m2))
                if amax <= 3037000499 and v64.size * amax * amax < (1 << 62) and abs(int(self.lsumsq)) < (1 << 62):
                    # squares and all partial sums are exact integers below 2^63: the
                    # sequential long-double sum of R is exact, so any order gives it
                    self.lsumsq = np.longdouble(int(self.lsumsq) + int(np.dot(v64, v64)))
                else:
                    sq = vv.astype(np.float64)
                    sq = sq * sq
                    self.lsumsq = _seq_sum(self.lsumsq, sq)
            self._count(vv)
            return
        na = np.isnan(v)
        nn = int(na.sum())
        vv = v[~na] if nn else v
        self.nulls += nn
        if vv.size:
            m1, m2 = float(vv.min()), float(vv.max())
            self.mn = m1 if self.mn is None else min(self.mn, m1)
            self.mx = m2 if self.mx is None else max(self.mx, m2)
            self.lsum = _seq_sum(self.lsum, vv)
            self.lsumsq = _seq_sum(self.lsumsq, vv * vv)
        self._count(vv)

    # ------------------------------------------------------------------
    def result(self) -> dict:
        """Values with R types: ('int'|'dbl'|'lgl', value or None)."""
        cnt = self.count
        nulls = self.nulls
        non_na = cnt - nulls
        distinct = self.distinct()
        is_num = self.kind in ("int", "dbl")
        has_num = is_num and non_na > 0
        res = {"count": ("int", cnt), "nulls": ("int", nulls), "distinct": ("int", distinct)}
        if not has_num:
            res.update(minimum=("dbl", None), maximum=("dbl", None), average=("dbl", None),
                       median=("dbl", None), stddev=("dbl", None), sumofvals=("dbl", None),
                       sumofsqvals=("dbl", None))
            res["n"] = ("int", non_na) if is_num else ("dbl", None)
            return res
        if self.kind == "int":
            mn = ("int", self.mn)
            mx = ("int", self.mx)
            if _I32_MIN <= self.isum <= _I32_MAX:
                sov = ("int", self.isum)
                sov_d = float(self.isum)
            else:
                sov_d = float(np.longdouble(self.isum))  # irsum: long double accumulation, exact here
                sov = ("dbl", sov_d)
        else:
            mn = ("dbl", self.mn)
            mx = ("dbl", self.mx)
            sov_d = float(self.lsum)
            sov = ("dbl", sov_d)
        sosv = float(self.lsumsq)
        av = sov_d / non_na
        med = ("dbl", None)
        n_ = self.total()
        if n_:
            half = (n_ + 1) // 2
            if n_ % 2 == 1:
                v_ = self._value_at(half - 1)
                med = ("int", int(v_)) if self.kind == "int" else ("dbl", float(v_))
            else:
                med = _r_median(np.array([self._value_at(half - 1), self._value_at(half)]), self.kind)
        sdv = None
        if non_na > 1:
            with np.errstate(invalid="ignore"):
                var = (sosv - (sov_d * sov_d / non_na)) / (non_na - 1)
            sdv = math.sqrt(var) if var >= 0 else None  # sqrt of a negative -> NaN -> null
        res.update(minimum=mn, maximum=mx, average=("dbl", av), median=med, stddev=("dbl", sdv),
                   sumofvals=sov, sumofsqvals=("dbl", sosv), n=("int", non_na))
        return res

    def to_rlist(self) -> RList:
        r = self.result()
        keys = ["count", "nulls", "distinct", "minimum", "maximum", "average", "median", "stddev",
                "sumofvals", "sumofsqvals", "n"]
        items = [RVec("chr", [self.name])] + [RVec(r[k][0], [r[k][1]]) for k in keys]
        num = self.kind in ("int", "dbl")
        q05 = self.quantile7(0.05) if num else None
        q95 = self.quantile7(0.95) if num else None
        items += [RVec("dbl", [q05]), RVec("dbl", [q95]), RVec("chr", [self.method()])]
        return RList(items, ["name"] + keys + ["q05", "q95", "statistics_method"])

    def method(self) -> str:
        if self.disk:
            return ("exact: counting table of the stored values, kept on scratch disk and merged in "
                    "blocks; median as R median(), q05/q95 as R quantile(type = 7)")
        return ("exact: counting table of the stored values merged over all chunks; median as R median(), "
                "q05/q95 as R quantile(type = 7)")


def _seq_sum(acc: np.longdouble, v: np.ndarray) -> np.longdouble:
    """Sequential long-double accumulation, like R's rsum loop."""
    if v.size == 0:
        return acc
    a = np.empty(v.size + 1, dtype=np.longdouble)
    a[0] = acc
    a[1:] = v
    return np.cumsum(a)[-1]


def _r_median(v: np.ndarray, kind: str):
    n = v.size
    if n == 0:
        return ("dbl", None)
    half = (n + 1) // 2
    if n % 2 == 1:
        val = np.partition(v, half - 1)[half - 1]
        return ("int", int(val)) if kind == "int" else ("dbl", float(val))
    p = np.partition(v, [half - 1, half])
    a, b = p[half - 1], p[half]
    # mean(c(a, b)): long double sum / n, then the second-pass correction of R's mean()
    la, lb = np.longdouble(float(a)), np.longdouble(float(b))
    s = (la + lb) / 2
    t = (la - s) + (lb - s)
    s = s + t / 2
    return ("dbl", float(s))


class StatsSet:
    """Ordered collection of column accumulators (one per R column)."""

    def __init__(self, layout: list[tuple[str, str]], total: int):
        self.cols = [ColumnStats(n, k, total) for n, k in layout]
        self.by_name = {c.name: c for c in self.cols}

    def add_chunk(self, cols: dict[str, np.ndarray], pool=None) -> None:
        if pool is None:
            for c in self.cols:
                c.add(cols[c.name])
            return
        list(pool.map(lambda c: c.add(cols[c.name]), self.cols))

    def to_rlist(self, names: list[str] | None = None) -> RList:
        cs = self.cols if names is None else [self.by_name[n] for n in names]
        return RList([c.to_rlist() for c in cs])
