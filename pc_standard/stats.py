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

import math

import numpy as np

from .lasio import INT_NA
from .rjson import RList, RVec

EXACT_SUMMARY_LIMIT = 10_000_000  # 1.2.1 only
DISTINCT_CAP = 50_000_000  # distinct values per attribute kept in the counting table
_I32_MAX = 2147483647
_I32_MIN = -2147483647  # R_INT_MIN; -2^31 is NA


class ColumnStats:
    __slots__ = ("name", "kind", "count", "nulls", "mn", "mx", "isum", "lsum", "lsumsq",
                 "keep", "parts", "known_total", "_vals", "_cnts", "spilled", "runs", "run_size")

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

    # -- exact counting of the stored values (merged across chunks and files) -------------
    def _count(self, v: np.ndarray) -> None:
        if self.spilled or v.size == 0:
            return
        u, c = np.unique(v, return_counts=True)
        self._add_run(u, c.astype(np.int64))

    def _add_run(self, u, c) -> None:
        self.runs.append((u, c))
        self.run_size += u.size
        if self.run_size > DISTINCT_CAP:
            self._compact()
            if self._vals.size > DISTINCT_CAP:
                self.spilled = True
                self._vals = np.empty(0)
                self._cnts = np.empty(0, dtype=np.int64)
                self.runs = []
                self.run_size = 0
        elif len(self.runs) >= 16:
            self._compact()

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
        if other.spilled:
            self.spilled = True
        elif not self.spilled and other.vals.size:
            self._add_run(other.vals, other.cnts)

    def _value_at(self, rank: int):
        cum = np.cumsum(self.cnts)
        return self.vals[int(np.searchsorted(cum, rank + 1))]

    def quantile7(self, p: float):
        """R quantile(type = 7) from the counting table."""
        n = int(self.cnts.sum())
        if n == 0 or self.spilled:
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
        exact = not self.spilled
        distinct = int(self.vals.size) if exact else None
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
        if exact and self.vals.size:
            n_ = int(self.cnts.sum())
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
        if self.spilled:
            return (f"exact count/min/max/mean/sd; more than {DISTINCT_CAP} distinct values, so median, "
                    f"q05, q95 and distinct were not computed")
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
