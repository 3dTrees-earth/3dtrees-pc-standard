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


def _vertical_in_metres(vertical):
    """The same vertical datum with a metre axis (EPSG-identified when it exists), and the factor
    that turns the input's height values into metres."""
    pyproj = geo._pyproj()
    axis = vertical.axis_info[0] if vertical.axis_info else None
    factor = axis.unit_conversion_factor if axis else 1.0
    if abs(factor - 1.0) < 1e-12:
        return vertical, 1.0
    from pyproj.crs import VerticalCRS
    metric = VerticalCRS(name=vertical.name.replace(" (ftUS)", "").replace(" (ft)", ""), datum=vertical.datum)
    code = metric.to_epsg(min_confidence=70)
    return (pyproj.CRS.from_epsg(code) if code else metric), factor


def plan(crs, mins, maxs, vertical=None) -> Conversion | None:
    """The conversion to apply for ``crs`` (horizontal/geocentric pyproj CRS), or None.
    ``vertical``: the vertical part of a compound input CRS, kept in the output."""
    pyproj = geo._pyproj()
    if crs is None:
        return None
    centre = [(a + b) / 2 for a, b in zip(mins, maxs)]
    if crs.is_geographic:
        lon, lat = centre[0], centre[1]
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
        vertical_out, v_factor = _vertical_in_metres(vertical)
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
    """Reproject from the file's CRS into a given --source-crs that differs from it. A geographic or
    Earth-centred given CRS ends in its UTM zone (as for every converted input); a projected one
    is the target itself. A height system the file names is kept (in metres)."""
    pyproj = geo._pyproj()
    from . import plausible
    src_h, tgt_h = file_info.horizontal, given.horizontal
    lon, lat = plausible._ll_points(src_h, mins, maxs)
    lon, lat = float(lon[0]), float(lat[0])
    feet = tgt_h.is_projected and tgt_h.axis_info and "foot" in (tgt_h.axis_info[0].unit_name or "").lower()
    if tgt_h.is_geographic or tgt_h.is_geocentric or feet:
        final_h, code = _target_for(tgt_h, lon, lat)
    else:
        final_h, code = tgt_h, given.epsg or tgt_h.to_epsg(min_confidence=70)
    file_vertical = next((c for c in file_info.crs.sub_crs_list if c.is_vertical), None) \
        if file_info.crs.is_compound else None
    given_vertical = next((c for c in given.crs.sub_crs_list if c.is_vertical), None) \
        if given.crs.is_compound else None
    z_factor = 1.0
    vertical_out = None
    if file_vertical is not None and not src_h.is_geocentric:
        vertical_out, z_factor = _vertical_in_metres(file_vertical)
    elif given_vertical is not None and not src_h.is_geocentric:
        vertical_out, z_factor = _vertical_in_metres(given_vertical)
        if src_h.is_projected and src_h.axis_info:
            z_factor = src_h.axis_info[0].unit_conversion_factor
    elif src_h.is_projected and src_h.axis_info and "foot" in (src_h.axis_info[0].unit_name or "").lower():
        z_factor = src_h.axis_info[0].unit_conversion_factor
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
    X, Y, Z = conv.apply(xs, ys, zs)
    conv.offset = (math.floor(float(np.min(X))), math.floor(float(np.min(Y))), math.floor(float(np.min(Z))))
    desc = pyproj.Transformer.from_crs(src_h, final_h, always_xy=True).description
    via = "" if final_h is tgt_h else f" (the given CRS {tgt_h.name} is not metric: its UTM zone)"
    heights = f"; heights kept in {vertical_out.name}" if vertical_out is not None else (
        "; heights are ellipsoidal" if src_h.is_geocentric else "")
    conv.method = (f"Reprojected from the file's CRS {src_h.name} to the given CRS {target.name} (EPSG:{code})"
                   f"{via} with PROJ ({desc}); scale {UTM_SCALE} m"
                   + (f", Z multiplied by {z_factor}" if z_factor != 1.0 else "") + heights + ".")
    return conv
