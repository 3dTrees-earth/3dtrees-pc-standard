"""Literal port of R's grDevices chull (src/library/grDevices/src/chull.c, Eddy 1977).

R returns the hull vertices clockwise; the start vertex and the treatment of
nearly collinear points follow from this algorithm's floating-point tests, so
the port keeps its control flow, its index juggling and its arithmetic.
``split`` is vectorised with numpy but keeps the sequential semantics
(including ``>=``/``<=`` tie rules for the furthest point).
"""
from __future__ import annotations

import numpy as np


class _Mem:
    """Contiguous int memory as in R's chull(): ih | ia | ib | il, 1-based views."""

    def __init__(self, n: int):
        self.buf = np.zeros(4 * n + 8, dtype=np.int64)


def r_chull(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Indices (0-based) of the convex hull vertices in the order of R's ``chull(x, y)``."""
    n = int(x.size)
    if n == 0:
        return np.empty(0, dtype=np.int64)
    X = np.empty(2 * n + 1, dtype=np.float64)  # 1-based: X[k] = x, X[k + n] = y
    X[1:n + 1] = x
    X[n + 1:2 * n + 1] = y
    mem = np.zeros(4 * n + 8, dtype=np.int64)
    # pointers (as offsets into mem) after the 1-based "--ptr" adjustments
    IH = 0 - 1          # ih = block + 0
    IA = n - 1          # ia = block + n
    IB = 2 * n - 1      # ib = block + 2n
    IL = 3 * n - 1      # il = block + 3n
    inn = np.zeros(n + 2, dtype=np.int64)
    inn[1:n + 1] = np.arange(1, n + 1)
    nh = _in_chull(n, X, n, inn, mem, IA, IB, IH, IL)
    ih = _finis.result  # ih[1..nh]
    res = np.array([ih[nh - 1 - i] for i in range(nh)], dtype=np.int64) - 1
    if res.size < 2:
        return res
    # R-level grDevices::chull() then re-orders the C result (PR#15127):
    #   xx <- sweep(x[res, ], 2L, colMeans(x[res, ])); res[order(atan2(xx[, 2L], -xx[, 1L]))]
    hx = x[res]
    hy = y[res]
    mx = float(np.sum(hx.astype(np.longdouble)) / hx.size)
    my = float(np.sum(hy.astype(np.longdouble)) / hy.size)
    angs = np.arctan2(hy - my, -(hx - mx))
    return res[np.argsort(angs, kind="stable")]


def _split(n, X, m, mem, in_off, ii, jj, s, abv_off, bel_off):
    """Returns (na, maxa, nb, maxb); writes subscripts to mem[abv_off..], mem[bel_off..].

    ``in_off`` etc. are offsets of element 0 of the respective C arrays.
    """
    idx = mem[in_off:in_off + m].copy()
    xt = X[ii]
    vert = X[jj] == xt
    d1 = X[jj + n] - X[ii + n]
    if vert:
        neg_dir = (s > 0 and d1 < 0.0) or (s < 0 and d1 > 0.0)
        z = (xt - X[idx]) if neg_dir else (X[idx] - xt)
    else:
        a = d1 / (X[jj] - xt)
        b = X[ii + n] - a * xt
        z = X[idx + n] - a * X[idx] - b
    na = maxa = nb = maxb = 0
    if s != -2:
        above = z > 0.0
        sel = idx[above]
        na = int(sel.size)
        if na:
            mem[abv_off:abv_off + na] = sel
            za = z[above]
            mx = za.max()
            maxa = int(np.nonzero(za == mx)[0][-1]) + 1 if mx >= 0.0 else 0
    if s != 2:
        below = z < 0.0
        sel = idx[below]
        nb = int(sel.size)
        if nb:
            mem[bel_off:bel_off + nb] = sel
            zb = z[below]
            mn = zb.min()
            maxb = int(np.nonzero(zb == mn)[0][-1]) + 1 if mn <= 0.0 else 0
    return na, maxa, nb, maxb


def _in_chull(n, X, m, inn, mem, IA, IB, IH, IL):
    # 1-based accessors on the shared memory
    def ia(k):
        return int(mem[IA + k])

    def ib(k):
        return int(mem[IB + k])

    def ih(k):
        return int(mem[IH + k])

    def il(k):
        return int(mem[IL + k])

    def set_(base, k, v):
        mem[base + k] = v

    if m == 1:
        nh = 2
        set_(IH, 1, int(inn[1]))
        set_(IL, 1, 1)
        return _finis(nh, mem, IA, IH, IL)
    set_(IL, 1, 2)
    set_(IL, 2, 1)
    kn = int(inn[1])
    kx = int(inn[2])
    if m == 2:
        return _two_pts(X, n, kx, kn, mem, IA, IH, IL)
    mp1 = m + 1
    mn_i = 1
    mx = 1
    kx = int(inn[1])
    maxe = False
    mine = False
    for i in range(2, m + 1):
        j = int(inn[i])
        d1 = X[j] - X[kx]
        if d1 < 0.0:
            pass
        elif d1 == 0:
            maxe = True
        else:
            maxe = False
            mx = i
            kx = j
        d1 = X[j] - X[kn]
        if d1 < 0.0:
            mine = False
            mn_i = i
            kn = j
        elif d1 == 0:
            mine = True
    if kx == kn:
        return _vertical(X, n, m, inn, mem, IA, IH, IL)
    if maxe or mine:
        if maxe:
            for i in range(1, m + 1):
                j = int(inn[i])
                if X[j] != X[kx]:
                    continue
                if X[j + n] <= X[kx + n]:
                    continue
                mx = i
                kx = j
        if mine:
            for i in range(1, m + 1):
                j = int(inn[i])
                if X[j] != X[kn]:
                    continue
                if X[j + n] >= X[kn + n]:
                    continue
                mn_i = i
                kn = j
    set_(IH, 1, kx)
    set_(IH, 2, kn)
    nh = 3
    inh = 1
    nib = 1
    ma = m
    inn[mx] = inn[m]
    inn[m] = kx
    mm = m - 2
    if mn_i == m:
        mn_i = mx
    inn[mn_i] = inn[m - 1]
    inn[m - 1] = kn
    # the C "in" array is separate memory: append it behind the work arrays
    big = np.concatenate([mem, inn[1:m + 1]])
    IN0 = len(mem)  # offset of in[1] (C element 0)
    mem_ref = big
    na, mxa, nb, mxbb = _split(n, X, mm, mem_ref, IN0, ih(1) if False else int(big[IH + 1]), int(big[IH + 2]),
                               0, IA + 1, IB + 1)
    mb = na
    big[IA + ma] = nb
    mem = big

    def g(base, k):
        return int(mem[base + k])

    def s_(base, k, v):
        mem[base + k] = v

    state = "L8"
    mxb = 0
    nia = 0
    while True:
        if state == "L8":
            nib += g(IA, ma)
            ma -= 1
            state = "LOOP1"
        if state == "LOOP1":
            # do { ... } while(true) of the left half
            jumped = False
            if mxa != 0:
                s_(IL, nh, g(IL, inh))
                s_(IL, inh, nh)
                s_(IH, nh, g(IA, mxa))
                s_(IA, mxa, g(IA, mb))
                mb -= 1
                nh += 1
                if mb != 0:
                    ilinh = g(IL, inh)
                    na2, mxa2, nb2, mxb2 = _split(n, X, mb, mem, IA + 1, g(IH, inh), g(IH, ilinh), 1,
                                                  IA + 1, IB + nib)
                    mbb = na2
                    mxa = mxa2
                    s_(IA, ma, nb2)
                    mxb = mxb2
                    mb = mbb
                    state = "L8"
                    jumped = True
                else:
                    inh = g(IL, inh)
            if jumped:
                continue
            # do { inh = il[inh]; ++ma; nib -= ia[ma]; if (ma >= m) goto L12; } while (ia[ma] == 0)
            go12 = False
            while True:
                inh = g(IL, inh)
                ma += 1
                nib -= g(IA, ma)
                if ma >= m:
                    go12 = True
                    break
                if g(IA, ma) != 0:
                    break
            if go12:
                state = "L12"
                continue
            ilinh = g(IL, inh)
            na2, mxa2, nb2, mxb2 = _split(n, X, g(IA, ma), mem, IB + nib, g(IH, inh), g(IH, ilinh), 2,
                                          IA + 1, IB + nib)
            mb = na2
            mxa = mxa2
            mbb = nb2
            mxb = mxb2
            s_(IA, ma, mbb)
            state = "LOOP1"
            continue
        if state == "L12":
            mxb = mxbb
            ma = m
            mb = g(IA, ma)
            nia = 1
            s_(IA, ma, 0)
            state = "L13"
        if state == "L13":
            nia += g(IA, ma)
            ma -= 1
            state = "LOOP2"
        if state == "LOOP2":
            jumped = False
            if mxb != 0:
                s_(IL, nh, g(IL, inh))
                s_(IL, inh, nh)
                s_(IH, nh, g(IB, mxb))
                s_(IB, mxb, g(IB, mb))
                mb -= 1
                nh += 1
                if mb != 0:
                    ilinh = g(IL, inh)
                    na2, mxa2, nb2, mxb2 = _split(n, X, mb, mem, IB + nib, g(IH, inh), g(IH, ilinh), -1,
                                                  IA + nia, IB + nib)
                    s_(IA, ma, na2)
                    mxa = mxa2
                    mbb = nb2
                    mxb = mxb2
                    mb = mbb
                    state = "L13"
                    jumped = True
                else:
                    inh = g(IL, inh)
            if jumped:
                continue
            fin = False
            while True:
                inh = g(IL, inh)
                ma += 1
                if ma == mp1:
                    fin = True
                    break
                nia -= g(IA, ma)
                if g(IA, ma) != 0:
                    break
            if fin:
                return _finis(nh, mem, IA, IH, IL, out=None)
            ilinh = g(IL, inh)
            na2, mxa2, nb2, mxb2 = _split(n, X, g(IA, ma), mem, IA + nia, g(IH, inh), g(IH, ilinh), -2,
                                          IA + nia, IB + nib)
            mbb = na2
            mxa = mxa2
            mb = nb2
            mxb = mxb2
            state = "LOOP2"
            continue


def _vertical(X, n, m, inn, mem, IA, IH, IL):
    kx = int(inn[1])
    kn = int(inn[1])
    for i in range(1, m + 1):
        j = int(inn[i])
        if X[j + n] > X[kx + n]:
            kx = j
        if X[j + n] < X[kn + n]:
            kn = j
    if kx == kn:
        mem[IH + 1] = int(inn[1])
        mem[IL + 1] = 1
        return _finis(2, mem, IA, IH, IL)
    return _two_pts(X, n, kx, kn, mem, IA, IH, IL)


def _two_pts(X, n, kx, kn, mem, IA, IH, IL):
    mem[IH + 1] = kx
    mem[IH + 2] = kn
    nh = 2 if (X[kn] == X[kx] and X[kn + n] == X[kx + n]) else 3
    return _finis(nh, mem, IA, IH, IL)


def _finis(nh, mem, IA, IH, IL, out=None):
    nh -= 1
    for i in range(1, nh + 1):
        mem[IA + i] = mem[IH + i]
    j = int(mem[IL + 1])
    for i in range(2, nh + 1):
        mem[IH + i] = mem[IA + j]
        j = int(mem[IL + j])
    # results live in ih[1..nh] of whichever array object is passed in
    _finis.result = [int(mem[IH + i]) for i in range(1, nh + 1)]
    return nh
