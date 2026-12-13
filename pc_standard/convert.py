"""Coordinate conversion to UTM (3DT-2288, 3DT-1563).

* geographic degrees            -> UTM zone of the data centre
* Earth-centred (geocentric)    -> UTM zone of the data centre
* projected CRS in feet         -> UTM zone of the data centre

A height system the input names (a compound CRS) is kept: the output CRS is the UTM zone + that
vertical CRS, in metres (a vertical CRS in feet is replaced by the same datum in metres and Z is
scaled). Only the horizontal coordinates move, so the heights stay in that system. Earth-centred
and 3D geographic inputs carry ellipsoidal heights; the method sentence says so.

Target CRS: WGS 84 data -> EPSG 326xx/327xx; ETRS89 data -> EPSG 258xx where defined
(zones 28-38, north); other datums -> "<datum> / UTM zone NNx" from the EPSG database when it
exists, else WGS 84 UTM.  Coordinates are written with a 1 mm scale.  Earth-centred
coordinates with nothing naming their CRS stop the run.
"""
from __future__ import annotations

import math
import threading
from dataclasses import dataclass

import numpy as np

from . import geo

UTM_SCALE = 0.001
EARTH_R = 6371000.0


@dataclass
class Conversion:
    source: object            # pyproj.CRS (horizontal or geocentric)
    target: object            # pyproj.CRS (UTM)
    target_epsg: int
    method: str               # sentence for the metadata
    kind: str                 # geographic | geocentric | feet
    z_factor: float = 1.0     # feet -> metres for Z (the vertical CRS's unit, else the horizontal one)
    vertical: object = None   # pyproj vertical CRS (metres) written with the UTM target, if any
    target_horizontal: object = None
    scale: tuple = (UTM_SCALE, UTM_SCALE, UTM_SCALE)
    offset: tuple = (0.0, 0.0, 0.0)

    def __post_init__(self):
        self._local = threading.local()

    def transformer(self):
        t = getattr(self._local, "t", None)
        if t is None:
            pyproj = geo._pyproj()
            t = pyproj.Transformer.from_crs(self.source, self.target_horizontal or self.target, always_xy=True)
            self._local.t = t
        return t

    def apply(self, x, y, z):
        t = self.transformer()
        if self.kind == "geocentric" or getattr(self.source, "is_geocentric", False):
            return t.transform(x, y, z)
        xx, yy = t.transform(x, y)
        return np.asarray(xx), np.asarray(yy), z * self.z_factor


def looks_earth_centred(mins, maxs) -> bool:
    cx, cy, cz = ((a + b) / 2 for a, b in zip(mins, maxs))
    r = math.sqrt(cx * cx + cy * cy + cz * cz)
    return abs(r - EARTH_R) < 100000.0


def looks_like_degrees(mins, maxs, scale) -> bool:
    """Longitude/latitude without a CRS: in range, under a degree across, stored at a degree-sized
    scale (metre data at 1e-5 would be 10 µm). Brunei pattern, tropics handoff H4."""
    (x0, y0, _), (x1, y1, _) = mins, maxs
    # Zeroed header bounds (x0 == x1 and y0 == y1) say nothing about the points (dataset 3374).
    return (-180 <= x0 <= x1 <= 180 and -90 <= y0 <= y1 <= 90 and (x1 > x0 or y1 > y0)
            and x1 - x0 < 1 and y1 - y0 < 1 and max(scale[0], scale[1]) <= 1e-5)


def _utm_zone(lon, lat):
    zone = int(math.floor((lon + 180.0) / 6.0)) % 60 + 1
    return zone, lat >= 0


def _datum_name(crs):
    g = crs.geodetic_crs
    d = g.datum if g is not None else None
    return d.name if d is not None else ""


def _target_for(crs, lon, lat):
    pyproj = geo._pyproj()
    zone, north = _utm_zone(lon, lat)
    datum = _datum_name(crs)
    if "European Terrestrial Reference System 1989" in datum and north and 28 <= zone <= 38:
        code = 25800 + zone
        return pyproj.CRS.from_epsg(code), code
    if "World Geodetic System 1984" not in datum:
        name = f"{crs.geodetic_crs.name} / UTM zone {zone}{'N' if north else 'S'}".lower()
        from .crsread import _epsg_names
        code = _epsg_names().get(name)
        if code:
            return pyproj.CRS.from_epsg(code), code
    code = (32600 if north else 32700) + zone
    return pyproj.CRS.from_epsg(code), code


def _vertical_in_metres(vertical, find_epsg=False):
    """The same vertical datum with a metre axis (EPSG-identified when it exists), and the factor
    that turns the input's height values into metres. ``find_epsg`` (--source-crs only): when the
    name does not identify it, search the EPSG height systems of that datum in metres (e.g. NGVD29
    height (ftUS) -> 7968), so the output stays an EPSG height system."""
    pyproj = geo._pyproj()
    axis = vertical.axis_info[0] if vertical.axis_info else None
    factor = axis.unit_conversion_factor if axis else 1.0
    if abs(factor - 1.0) < 1e-12:
        return vertical, 1.0
    from pyproj.crs import VerticalCRS
    metric = VerticalCRS(name=vertical.name.replace(" (ftUS)", "").replace(" (ft)", ""), datum=vertical.datum)
    code = metric.to_epsg(min_confidence=70)
    if not code and find_epsg:
        code = _metric_vertical_code(vertical.datum.name if vertical.datum else "")
    return (pyproj.CRS.from_epsg(code) if code else metric), factor


_METRIC_VERTICAL = {}


def _metric_vertical_code(datum_name):
    """EPSG code of a height system (up, metres) on the named vertical datum, or None."""
    if datum_name in _METRIC_VERTICAL:
        return _METRIC_VERTICAL[datum_name]
    pyproj = geo._pyproj()
    found = None
    try:
        from pyproj.database import query_crs_info
        from pyproj.enums import PJType
        for ci in query_crs_info(auth_name="EPSG", pj_types=[PJType.VERTICAL_CRS]):
            try:
                c = pyproj.CRS.from_epsg(int(ci.code))
                ax = c.axis_info[0]
                if c.datum is not None and c.datum.name == datum_name and (ax.direction or "").lower() == "up" \
                        and abs(ax.unit_conversion_factor - 1.0) < 1e-12:
                    found = int(ci.code)
                    break
            except Exception:  # noqa: BLE001
                continue
    except Exception:  # noqa: BLE001
        found = None
    _METRIC_VERTICAL[datum_name] = found
    return found


def plan(crs, mins, maxs, vertical=None, wgs84_zone=False) -> Conversion | None:
    """The conversion to apply for ``crs`` (horizontal/geocentric pyproj CRS), or None.
    ``vertical``: the vertical part of a compound input CRS, kept in the output."""
    pyproj = geo._pyproj()
    if crs is None:
        return None
    centre = [(a + b) / 2 for a, b in zip(mins, maxs)]
    if crs.is_geographic:
        lon, lat = centre[0], centre[1]
        pm = crs.prime_meridian
        unit = crs.axis_info[0].unit_name.lower() if crs.axis_info else "degree"
        if wgs84_zone and ((pm is not None and abs(pm.longitude) > 1e-12) or "degree" not in unit):
            # with --source-crs only (1.3.0 zones kept otherwise): another prime meridian or unit
            # another prime meridian or angle unit: the UTM zone comes from the WGS 84 position
            try:
                from . import crsread
                ll = crsread.wgs84_points(crs, mins, maxs)
                lon, lat = float(ll[0][0]), float(ll[1][0])
            except Exception:  # noqa: BLE001
                pass
        kind = "geographic"
        z_factor = 1.0
    elif crs.is_geocentric:
        geog3d = 4937 if "European Terrestrial Reference System 1989" in _datum_name(crs) else 4979
        t = pyproj.Transformer.from_crs(crs, geog3d, always_xy=True)
        lon, lat, _ = t.transform(*centre)
        kind = "geocentric"
        z_factor = 1.0
    elif crs.is_projected:
        unit = crs.axis_info[0].unit_conversion_factor if crs.axis_info else 1.0
        if abs(unit - 1.0) < 1e-12:
            return None
        if "foot" not in (crs.axis_info[0].unit_name or "").lower():
            return None
        t = pyproj.Transformer.from_crs(crs, 4326, always_xy=True)
        lon, lat = t.transform(centre[0], centre[1])
        kind = "feet"
        z_factor = unit
    else:
        return None
    target, code = _target_for(crs, lon, lat)
    vertical_out = None
    if vertical is not None and kind != "geocentric":
        vertical_out, v_factor = _vertical_in_metres(vertical, find_epsg=wgs84_zone)
        z_factor = v_factor          # Z follows its own unit, not the horizontal one
    horizontal_target = target
    if vertical_out is not None:
        from pyproj.crs import CompoundCRS
        target = CompoundCRS(name=f"{target.name} + {vertical_out.name}", components=[target, vertical_out])
    conv = Conversion(crs, target, code, "", kind, z_factor, vertical=vertical_out,
                      target_horizontal=horizontal_target)
    # offsets: whole metres below the converted minimum, so that every coordinate fits an int32 at 1 mm
    xs = np.array([mins[0], maxs[0], mins[0], maxs[0], centre[0]])
    ys = np.array([mins[1], mins[1], maxs[1], maxs[1], centre[1]])
    zs = np.array([mins[2], mins[2], maxs[2], maxs[2], centre[2]])
    X, Y, Z = conv.apply(xs, ys, zs)
    conv.offset = (math.floor(float(np.min(X))), math.floor(float(np.min(Y))), math.floor(float(np.min(Z))))
    what = {"geographic": "geographic degrees", "geocentric": "Earth-centred coordinates",
            "feet": f"projected coordinates in {crs.axis_info[0].unit_name}"}[kind]
    desc = pyproj.Transformer.from_crs(crs, horizontal_target, always_xy=True).description
    if vertical_out is not None:
        heights = f"; heights kept in {vertical_out.name}"
    elif kind == "geocentric" or (kind == "geographic" and len(crs.axis_info) > 2):
        heights = "; heights are ellipsoidal"
    else:
        heights = ""
    conv.method = (f"Converted {what} from {crs.name} to {target.name} (EPSG:{code}) with PROJ ({desc}); "
                   f"scale {UTM_SCALE} m" + (f", Z multiplied by {z_factor}" if z_factor != 1.0 else "")
                   + heights + ".")
    return conv


def plan_reproject(file_info, given, mins, maxs) -> Conversion:
    """Reproject from the file's CRS into a given --source-crs that differs from it. A geographic,
    Earth-centred or feet given CRS ends in its UTM zone (metric output, as for every converted
    input); a projected metric one is the target itself.

    Heights (metric output): a height system the file names stays, converted to metres of the same
    datum (EPSG-identified). Without one, Z of an Earth-centred or 3D geographic file is ellipsoidal (a
    given height system of another datum stops earlier); otherwise a given height system labels Z,
    read in its unit and converted to metres. Also used with the file's own CRS as target when only
    the height unit must change."""
    pyproj = geo._pyproj()
    from . import crsread
    from .validate import Rejected
    src_h = file_info.exact or file_info.horizontal
    tgt_h = given.exact or given.horizontal
    src_b, tgt_b = crsread._base(src_h), crsread._base(tgt_h)
    lon, lat = crsread.wgs84_points(src_h, mins, maxs)
    lon, lat = float(lon[0]), float(lat[0])
    factor = tgt_b.axis_info[0].unit_conversion_factor if tgt_b.axis_info else 1.0
    if tgt_b.is_geographic or tgt_b.is_geocentric or (tgt_b.is_projected and abs(factor - 1.0) > 1e-12):
        # not in metres (degrees, Earth-centred, feet, kilometres): metric output in its UTM zone
        final_h, code = _target_for(tgt_b, lon, lat)
    else:
        final_h = tgt_h
        code = given.epsg if not tgt_h.is_bound else None
        if code is None and not tgt_h.is_bound:
            code = tgt_h.to_epsg(min_confidence=90)
    fv, gv = crsread.vertical_of(file_info), crsread.vertical_of(given)
    ellipsoidal = crsread.is_ellipsoidal(file_info)
    vertical_out, z_factor, height_note = None, 1.0, ""
    if fv is not None:
        # the file's height system and unit stay, as on the path without reprojection (consistent
        # tiles); only a given height system of the same datum in another unit converts Z into it
        # metric output (as every converted input): the file's height datum, in metres
        vertical_out, z_factor = _vertical_in_metres(fv, find_epsg=True)
        if gv is not None and not (fv.datum and gv.datum and fv.datum.name == gv.datum.name):
            height_note = f"; heights kept in {vertical_out.name} (the given {gv.name} would need a datum transformation)"
    elif ellipsoidal:
        if gv is not None:
            height_note = f"; heights are ellipsoidal (the given {gv.name} would need a geoid model)"
    else:
        if src_b.is_projected and src_b.axis_info and "foot" in (src_b.axis_info[0].unit_name or "").lower():
            z_factor = src_b.axis_info[0].unit_conversion_factor
        if gv is not None:
            vertical_out, z_factor = _vertical_in_metres(gv, find_epsg=True)
    target = final_h
    if vertical_out is not None:
        from pyproj.crs import CompoundCRS
        target = CompoundCRS(name=f"{final_h.name} + {vertical_out.name}", components=[final_h, vertical_out])
    conv = Conversion(src_h, target, code, "", "reproject", z_factor, vertical=vertical_out,
                      target_horizontal=final_h)
    centre = [(a + b) / 2 for a, b in zip(mins, maxs)]
    xs = np.array([mins[0], maxs[0], mins[0], maxs[0], centre[0]])
    ys = np.array([mins[1], mins[1], maxs[1], maxs[1], centre[1]])
    zs = np.array([mins[2], mins[2], maxs[2], maxs[2], centre[2]])
    try:
        X, Y, Z = conv.apply(xs, ys, zs)
        X, Y, Z = np.asarray(X, dtype=float), np.asarray(Y, dtype=float), np.asarray(Z, dtype=float)
        desc = pyproj.Transformer.from_crs(src_h, final_h, always_xy=True).description
    except Exception as e:  # noqa: BLE001
        raise Rejected(f"The points cannot be reprojected from {crsread.label(file_info)} to {given.name} ({e}).") from e
    if not (np.all(np.isfinite(X)) and np.all(np.isfinite(Y)) and np.all(np.isfinite(Z))):
        raise Rejected(f"The points cannot be reprojected from {crsread.label(file_info)} to {given.name}: "
                       "PROJ gives no finite coordinates.")
    conv.offset = (math.floor(float(np.min(X))), math.floor(float(np.min(Y))), math.floor(float(np.min(Z))))
    limit = (2 ** 31 - 1) * UTM_SCALE
    if any(float(np.max(v)) - o > limit for v, o in zip((X, Y, Z), conv.offset)):
        raise Rejected(f"Reprojected to {final_h.name}, the data span more than {limit / 1000:.0f} km, which LAS "
                       f"cannot store at {UTM_SCALE} m.")
    via = "" if final_h is tgt_h else f" (the given CRS {tgt_b.name} is not in metres: its UTM zone)"
    if not height_note and fv is None and ellipsoidal:
        height_note = "; heights are ellipsoidal"
    elif not height_note and vertical_out is not None:
        height_note = f"; heights in {vertical_out.name}"
    ident = f"EPSG:{code}" if code else "no EPSG code"
    conv.method = (f"Reprojected from the file's CRS {crsread.label_full(file_info)} to the given CRS {target.name} "
                   f"({ident}){via} with PROJ ({desc}); scale {UTM_SCALE} m"
                   + (f", Z multiplied by {z_factor}" if z_factor != 1.0 else "") + height_note + ".")
    return conv
