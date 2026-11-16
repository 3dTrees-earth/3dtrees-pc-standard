"""Minimal emulation of the R values and jsonlite 2.0.0 serialisation used by 1.2.1.

The R tool writes its JSON with ``jsonlite::write_json(x, pretty = TRUE,
auto_unbox = TRUE, na = "null")`` and therefore with jsonlite's default
``digits = 4``.  Numbers are formatted by jsonlite's C routine ``num_to_char``
(``modp_dtoa2`` for |x| in (1e-5, 2^31-1), ``%.*g`` otherwise).  The values are
typed like R (integer vs double vs logical vs character) because the R type
decides the formatting.
"""
from __future__ import annotations

import builtins
import math
from typing import Any, Iterable

__all__ = [
    "RVec", "RList", "RDataFrame", "NULL",
    "int_", "dbl", "lgl", "chr", "fmt_double", "dumps_pretty", "dumps_compact",
]


class _Null:
    def __repr__(self) -> str:  # pragma: no cover
        return "NULL"


NULL = _Null()


class RVec:
    """An atomic R vector. ``None`` elements are NA."""

    __slots__ = ("kind", "values", "asis")

    def __init__(self, kind: str, values: Iterable[Any], asis: bool = False):
        assert kind in ("int", "dbl", "lgl", "chr")
        self.kind = kind
        self.values = list(values)
        self.asis = asis  # like I(x) in R: always an array, even with one element

    def __len__(self) -> int:
        return len(self.values)

    def __repr__(self) -> str:  # pragma: no cover
        return f"RVec({self.kind}, {self.values!r})"


class RList:
    """An R list. ``names`` is None for an unnamed list."""

    __slots__ = ("items", "names")

    def __init__(self, items: list[Any], names: list[str] | None = None):
        self.items = list(items)
        self.names = list(names) if names is not None else None

    @classmethod
    def named(cls, pairs: Iterable[tuple[str, Any]]) -> "RList":
        pairs = list(pairs)
        return cls([v for _, v in pairs], [k for k, _ in pairs])

    def get(self, name: str, default: Any = None) -> Any:
        if self.names is None:
            return default
        for k, v in zip(self.names, self.items):
            if k == name:
                return v
        return default


class RDataFrame:
    """A data.frame of atomic columns, serialised row-wise by jsonlite."""

    __slots__ = ("columns",)

    def __init__(self, columns: list[tuple[str, RVec]]):
        self.columns = columns


def int_(*v: Any) -> RVec:
    return RVec("int", v)


def dbl(*v: Any) -> RVec:
    return RVec("dbl", v)


def lgl(*v: Any) -> RVec:
    return RVec("lgl", v)


def chr(*v: Any) -> RVec:
    return RVec("chr", v)


# ---------------------------------------------------------------------------
# number formatting (port of jsonlite/src/num_to_char.c + modp_numtoa.c)
# ---------------------------------------------------------------------------
_POW10 = [1, 10, 100, 1000, 10000, 100000, 1000000, 10000000, 100000000, 1000000000]
_U32 = 1 << 32


def _modp_dtoa2(value: float, prec: int) -> str:
    if value != value:
        return "nan"
    thres_max = float(0x7FFFFFFF)
    if prec < 0:
        prec = 0
    elif prec > 9:
        prec = 9
    neg = False
    if value < 0:
        neg = True
        value = -value
    whole = int(value)  # (int) cast truncates toward zero, value >= 0 here
    tmp = (value - whole) * _POW10[prec]
    frac = int(tmp) % _U32  # (uint32_t)(tmp)
    diff = tmp - frac
    if diff > 0.5:
        frac += 1
        if frac >= _POW10[prec]:
            frac = 0
            whole += 1
    elif diff == 0.5 and prec > 0 and (frac & 1):
        frac += 1
        if frac >= _POW10[prec]:
            frac = 0
            whole += 1
    elif diff == 0.5 and prec == 0 and (whole & 1):
        frac += 1
        if frac >= _POW10[prec]:
            frac = 0
            whole += 1
    if value > thres_max:
        return ("%e" % (-value if neg else value))[:12]
    out: list[str] = []
    count = prec
    if prec > 0:
        while count > 0 and (frac % 10) == 0:
            count -= 1
            frac //= 10
    has_decimal = False
    while count > 0:
        count -= 1
        out.append(chr_(48 + (frac % 10)))
        frac //= 10
        has_decimal = True
    if frac > 0:
        whole += 1
    if has_decimal:
        out.append(".")
    while True:
        out.append(chr_(48 + (whole % 10)))
        whole //= 10
        if whole == 0:
            break
    if neg:
        out.append("-")
    return "".join(reversed(out))


def chr_(c: int) -> str:  # ``chr`` is the R constructor above
    return builtins.chr(c)


def fmt_double(val: float | None, digits: int = 4) -> str:
    """jsonlite num_to_char for one double with na = "null"."""
    if val is None or not math.isfinite(val):
        return "null"
    a = abs(val)
    if -1 < digits < 10 and a < 2147483647 and a > 1e-5:
        return _modp_dtoa2(val, digits)
    lg = math.log10(a) if a > 0 else -math.inf
    decimals = math.ceil(min(17.0, max(1.0, lg) + digits))
    return "%.*g" % (decimals, val)


def _fmt_int(v: int | None) -> str:
    return "null" if v is None else str(int(v))


def _escape(s: str) -> str:
    out = ['"']
    for ch in s:
        o = ord(ch)
        if ch == '"':
            out.append('\\"')
        elif ch == "\\":
            out.append("\\\\")
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            out.append("\\r")
        elif ch == "\t":
            out.append("\\t")
        elif ch == "\b":
            out.append("\\b")
        elif ch == "\f":
            out.append("\\f")
        elif o < 0x20:
            out.append("\\u%04x" % o)
        else:
            out.append(ch)
    out.append('"')
    return "".join(out)


def _scalar(kind: str, v: Any, digits: int) -> str:
    if kind == "int":
        return _fmt_int(v)
    if kind == "dbl":
        return fmt_double(v, digits)
    if kind == "lgl":
        return "null" if v is None else ("true" if v else "false")
    return "null" if v is None else _escape(str(v))


# ---------------------------------------------------------------------------
# serialisation
# ---------------------------------------------------------------------------
def _to_node(x: Any, auto_unbox: bool, digits: int):
    """Convert to an intermediate tree: ('raw', text) | ('arr', [..]) | ('obj', [(k, node)])."""
    if x is NULL or x is None:
        return ("obj", [])
    if isinstance(x, RVec):
        vals = [_scalar(x.kind, v, digits) for v in x.values]
        if auto_unbox and len(vals) == 1 and not x.asis:
            return ("raw", vals[0])
        return ("parr", vals)
    if isinstance(x, RDataFrame):
        nrow = len(x.columns[0][1]) if x.columns else 0
        rows = []
        for i in range(nrow):
            pairs = []
            for name, col in x.columns:
                v = col.values[i]
                if v is None:  # jsonlite drops NA cells in row-wise data frames
                    continue
                pairs.append((name, ("raw", _scalar(col.kind, v, digits))))
            rows.append(("obj", pairs))
        return ("arr", rows)
    if isinstance(x, RList):
        if x.names is not None:
            return ("obj", [(k, _to_node(v, auto_unbox, digits)) for k, v in zip(x.names, x.items)])
        return ("arr", [_to_node(v, auto_unbox, digits) for v in x.items])
    raise TypeError(f"cannot serialise {type(x)!r}")


def _render_pretty(node, indent: int) -> str:
    kind = node[0]
    pad = "  " * (indent + 1)
    end = "  " * indent
    if kind == "raw":
        return node[1]
    if kind == "parr":
        return "[" + ", ".join(node[1]) + "]"
    if kind == "arr":
        if not node[1]:
            return "[]"
        return "[\n" + ",\n".join(pad + _render_pretty(c, indent + 1) for c in node[1]) + "\n" + end + "]"
    if kind == "obj":
        if not node[1]:
            return "{}"
        return "{\n" + ",\n".join(pad + _escape(k) + ": " + _render_pretty(v, indent + 1) for k, v in node[1]) + "\n" + end + "}"
    raise ValueError(kind)


def _render_compact(node) -> str:
    kind = node[0]
    if kind == "raw":
        return node[1]
    if kind == "parr":
        return "[" + ",".join(node[1]) + "]"
    if kind == "arr":
        return "[" + ",".join(_render_compact(c) for c in node[1]) + "]"
    return "{" + ",".join(_escape(k) + ":" + _render_compact(v) for k, v in node[1]) + "}"


def dumps_pretty(x: Any, digits: int = 4) -> str:
    """jsonlite::write_json(x, pretty = TRUE, auto_unbox = TRUE, na = "null")."""
    return _render_pretty(_to_node(x, True, digits), 0)


def dumps_compact(x: Any, digits: int = 4) -> str:
    """jsonlite::toJSON(x) with defaults (no auto_unbox)."""
    return _render_compact(_to_node(x, False, digits))
