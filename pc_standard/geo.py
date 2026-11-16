"""CRS, convex hull and land checks with the semantics of lidR 4.3.2 / sf 1.1.0.

* The CRS of a LAS file is what ``lidR::st_crs(header)`` gives: the EPSG code in
  GeoKey 3072 (ProjectedCSTypeGeoKey) when the WKT bit is unset, otherwise the
  WKT VLR (or EVLR).  Nothing else (GeographicTypeGeoKey 2048, user-defined
  32767 + GeoDoubles, citations) is read.
* ``sf::st_crs()`` objects are emulated as ``Crs(input, wkt, epsg)``; ``wkt``
  is PROJ's WKT2_2019 multi-line export, identical to GDAL's when PROJ uses the
  same ``proj.db`` (the image's PROJ 9.4.0 database is bundled, see
  ``proj_data_dir``).
"""
from __future__ import annotations

import os
import struct
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import numpy as np

_PKG = Path(__file__).resolve().parent


def proj_data_dir() -> str:
    return os.environ.get("PC_STANDARD_PROJ_DATA", str(_PKG / "data" / "proj"))


def geodata_dir() -> str:
    return os.environ.get("PC_STANDARD_GEODATA", str(_PKG.parent / "geodata"))


_proj_ready = False


def _pyproj():
    global _proj_ready
    import pyproj

    if not _proj_ready:
        pyproj.datadir.set_data_dir(proj_data_dir())
        pyproj.network.set_network_enabled(False)
        _proj_ready = True
    return pyproj


@dataclass
class Crs:
    input: str | None
    wkt: str | None
    epsg: int | None
    pj: object = None

    @property
    def is_na(self) -> bool:
        return self.wkt is None

    def label(self) -> str:
        if self.epsg is not None:
            return f"EPSG:{self.epsg}"
        if self.wkt is not None:
            return f"WKT:{self.wkt}"
        return "LOCAL_OR_UNKNOWN"


NA_CRS = Crs(None, None, None)


def _wkt_of(pj) -> str:
    return pj.to_wkt("WKT2_2019", pretty=True)


def _epsg_of(pj) -> int | None:
    """sf's ``crs$epsg``: the authority code of the root object when it is EPSG."""
    try:
        auth = pj.to_authority(min_confidence=100)
    except Exception:
        auth = None
    # sf uses OSRGetAuthorityCode(NULL): only an explicit ID/AUTHORITY on the root counts
    d = pj.to_json_dict()
    ident = d.get("id")
    if ident and ident.get("authority") == "EPSG":
        try:
            return int(ident.get("code"))
        except (TypeError, ValueError):
            return None
    return None


@lru_cache(maxsize=None)
def crs_from_epsg(code: int) -> Crs:
    """``sf::st_crs(<number>)`` with lidR's ``epsg2crs(fail = FALSE)``."""
    pyproj = _pyproj()
    try:
        pj = pyproj.CRS.from_epsg(int(code))
    except Exception:
        return NA_CRS
    return Crs(f"EPSG:{int(code)}", _wkt_of(pj), int(code), pj)


@lru_cache(maxsize=None)
def crs_from_wkt(wkt: str) -> Crs:
    """``sf::st_crs(<wkt string>)`` with lidR's ``wkt2crs(fail = FALSE)``."""
    pyproj = _pyproj()
    try:
        pj = pyproj.CRS.from_wkt(wkt)
    except Exception:
        return NA_CRS
    return Crs(wkt, _wkt_of(pj), _epsg_of(pj), pj)


def geokey_entries(data: bytes) -> list[tuple[int, int, int, int]]:
    if len(data) < 8:
        return []
    _, _, _, nkeys = struct.unpack_from("<4H", data, 0)
    out = []
    for i in range(nkeys):
        off = 8 + 8 * i
        if off + 8 > len(data):
            break
        out.append(struct.unpack_from("<4H", data, off))
    return out


def header_epsg(hdr) -> int:
    """rlas::header_get_epsg: value of key 3072 in the (first) GeoKeyDirectoryTag VLR."""
    for v in hdr.vlrs:
        if v.user_id == "LASF_Projection" and v.record_id == 34735:
            for key, loc, cnt, val in geokey_entries(v.data):
                if key == 3072:
                    return val
            return 0
    return 0


def header_wkt(hdr) -> str:
    """rlas::header_get_wktcs: WKT VLR, else WKT EVLR, else ''."""
    for lst in (hdr.vlrs, hdr.evlrs):
        for v in lst:
            if v.user_id == "LASF_Projection" and v.record_id == 2112:
                return _nullterminate(v.data)
    return ""


def _nullterminate(b: bytes) -> str:
    i = b.find(b"\0")
    if i >= 0:
        b = b[:i]
    return b.decode("utf-8", errors="replace")


def las_crs(hdr) -> Crs:
    """lidR::st_crs.LASheader."""
    if not hdr.wkt_bit:
        code = header_epsg(hdr)
        if code != 0:
            return crs_from_epsg(code)
    else:
        w = header_wkt(hdr)
        if w != "":
            return crs_from_wkt(w)
    return NA_CRS


# ---------------------------------------------------------------------------
# convex hull
# ---------------------------------------------------------------------------
def hull_candidates(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Indices that may be convex-hull vertices (Akl-Toussaint octagon filter).

    Conservative: only points strictly and clearly inside the octagon of
    extreme points are discarded, so the exact hull of the candidates equals
    the exact hull of all points.
    """
    n = x.size
    if n <= 64:
        return np.arange(n)
    s = x + y
    d = x - y
    idx = [int(np.argmin(x)), int(np.argmin(s)), int(np.argmin(y)), int(np.argmax(d)),
           int(np.argmax(x)), int(np.argmax(s)), int(np.argmax(y)), int(np.argmin(d))]
    # octagon vertices in counter-clockwise order
    px = x[idx]
    py = y[idx]
    keep = np.zeros(n, dtype=bool)
    scale = max(float(np.max(np.abs(x - x.mean()))), float(np.max(np.abs(y - y.mean()))), 1.0)
    cx, cy = float(x.mean()), float(y.mean())
    X = x - cx
    Y = y - cy
    PX = px - cx
    PY = py - cy
    tol = 1e-9 * scale * scale
    for k in range(8):
        ax, ay = PX[k], PY[k]
        bx, by = PX[(k + 1) % 8], PY[(k + 1) % 8]
        if ax == bx and ay == by:
            continue
        cross = (bx - ax) * (Y - ay) - (by - ay) * (X - ax)
        keep |= cross <= tol  # on or outside this edge (or within tolerance)
    keep[idx] = True
    return np.nonzero(keep)[0]


def convex_hull_xy(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Exact convex hull vertices (no collinear points), as R's ``chull`` order:
    clockwise, starting at the point with the largest x (lowest y among ties)."""
    import shapely

    pts = np.unique(np.column_stack([x, y]), axis=0)
    if pts.shape[0] < 3:
        return pts
    hull = shapely.convex_hull(shapely.multipoints(pts))
    if hull.geom_type != "Polygon":
        c = np.asarray(shapely.get_coordinates(hull))
        return np.unique(c, axis=0)
    ring = np.asarray(hull.exterior.coords)[:-1]
    # remove collinear vertices (GEOS already does, but be safe)
    ring = _drop_collinear(ring)
    # orientation -> clockwise
    area2 = np.sum(ring[:, 0] * np.roll(ring[:, 1], -1) - np.roll(ring[:, 0], -1) * ring[:, 1])
    if area2 > 0:
        ring = ring[::-1]
    # start vertex: max x, then min y
    order = np.lexsort((ring[:, 1], -ring[:, 0]))
    start = int(order[0])
    return np.roll(ring, -start, axis=0)


def _drop_collinear(ring: np.ndarray) -> np.ndarray:
    if ring.shape[0] <= 3:
        return ring
    prev = np.roll(ring, 1, axis=0)
    nxt = np.roll(ring, -1, axis=0)
    cross = (ring[:, 0] - prev[:, 0]) * (nxt[:, 1] - prev[:, 1]) - (ring[:, 1] - prev[:, 1]) * (nxt[:, 0] - prev[:, 0])
    keep = cross != 0
    return ring[keep] if keep.sum() >= 3 else ring


class HullAccumulator:
    """Exact convex hull over a stream of chunks (per-chunk hulls merged)."""

    def __init__(self):
        self.parts: list[np.ndarray] = []

    def add(self, x: np.ndarray, y: np.ndarray) -> None:
        if x.size == 0:
            return
        c = hull_candidates(x, y)
        h = convex_hull_xy(x[c], y[c])
        self.parts.append(h)
        if len(self.parts) > 64:
            allp = np.concatenate(self.parts)
            self.parts = [convex_hull_xy(allp[:, 0], allp[:, 1])]

    def result(self) -> np.ndarray:
        allp = np.concatenate(self.parts) if self.parts else np.empty((0, 2))
        if allp.shape[0] == 0:
            return allp
        return convex_hull_xy(allp[:, 0], allp[:, 1])


def polygon_area(ring: np.ndarray) -> float:
    x = ring[:, 0]
    y = ring[:, 1]
    return abs(float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))) / 2.0


# ---------------------------------------------------------------------------
# transformations
# ---------------------------------------------------------------------------
def transformer(src: Crs, dst_epsg: int):
    pyproj = _pyproj()
    return pyproj.Transformer.from_crs(src.pj, pyproj.CRS.from_epsg(dst_epsg), always_xy=True)


def is_longlat(c: Crs) -> bool:
    return c.pj is not None and c.pj.is_geographic


# ---------------------------------------------------------------------------
# land check (Natural Earth)
# ---------------------------------------------------------------------------
@lru_cache(maxsize=None)
def _land(name: str):
    import shapefile  # pyshp
    import shapely
    from shapely.geometry import shape

    path = os.path.join(geodata_dir(), name)
    r = shapefile.Reader(path)
    geoms = [shape(s.__geo_interface__) for s in r.shapes()]
    arr = np.array(geoms, dtype=object)
    shapely.prepare(arr)
    tree = shapely.STRtree(arr)
    return arr, tree


def point_on_land(lon: float, lat: float, name: str) -> bool:
    """st_within(point, land) count > 0 (planar test on lon/lat)."""
    import shapely

    arr, tree = _land(name)
    p = shapely.points(lon, lat)
    hits = tree.query(p, predicate="within")
    return len(hits) > 0
