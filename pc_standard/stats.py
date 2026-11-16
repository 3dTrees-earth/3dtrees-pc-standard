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

EXACT_SUMMARY_LIMIT = 10_000_000
_I32_MAX = 2147483647
_I32_MIN = -2147483647  # R_INT_MIN; -2^31 is NA


class ColumnStats:
    __slots__ = ("name", "kind", "count", "nulls", "mn", "mx", "isum", "lsum", "lsumsq",
                 "keep", "parts", "known_total")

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
        self.keep = known_total <= EXACT_SUMMARY_LIMIT
        self.parts: list[np.ndarray] = []

    def add(self, v: np.ndarray) -> None:
        n = v.shape[0]
        if n == 0:
            return
        self.count += n
        if self.kind == "lgl":
            if self.keep:
                self.parts.append(v)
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
            if self.keep:
                self.parts.append(vv)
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
        if self.keep:
            self.parts.append(vv)

    # ------------------------------------------------------------------
    def result(self) -> dict:
        """Values with R types: ('int'|'dbl'|'lgl', value or None)."""
        cnt = self.count
        nulls = self.nulls
        non_na = cnt - nulls
        exact = cnt <= EXACT_SUMMARY_LIMIT
        allv = None
        if exact:
            allv = np.concatenate(self.parts) if self.parts else np.empty(0)
        distinct = None
        if exact:
            distinct = int(np.unique(allv).size) if allv.size else 0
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
        if exact:
            med = _r_median(allv, self.kind)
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
        return RList(items, ["name"] + keys)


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
