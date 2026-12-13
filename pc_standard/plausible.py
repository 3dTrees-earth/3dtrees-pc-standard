"""Plausibility test of a CRS against the data (1.3.0).

A CRS is usable when all of these hold for the header bounds:

1. units: geographic coordinates lie within ±180/±90 and span less than 5 degrees;
   geocentric coordinates lie within 100 km of the ellipsoid surface; projected
   coordinates transform to valid longitudes/latitudes.
2. area of use: the centre and the four corners, transformed to WGS 84, lie inside
   the CRS's area of use widened by 2 degrees (skipped when the CRS has none).
3. land: the centre or one of the corners lies on land or within LAND_BUFFER_DEG of it
   (Natural Earth 10 m land, then minor islands), the same buffer as the upload check.
   This replaces 1.2.1's land check, which never failed.

A failing CRS is treated as "no usable CRS"; the reasons are returned as sentences.

classify() splits the reasons into hard ones (the coordinates cannot be in this CRS at all:
wrong units, not transformable, outside the area of use) and soft ones (at sea, an unusually
wide geographic span).  A CRS a person gave with --source-crs only stops on hard reasons.
"""
from __future__ import annotations

import math

import numpy as np

from . import geo

MARGIN_DEG = 2.0
# About 5.5 km: Natural Earth 10 m misses mangroves and tidal flats (Suriname SU5 lies 0-2 km
# beyond it). Same value as the upload check (3dtrees-api las_preflight).
LAND_BUFFER_DEG = 0.05
SEA = "The data lie at sea"


def _ll_points(crs, mins, maxs):
    """Centre and corners (lon, lat) in WGS 84 of the header bounds."""
    x0, y0, z0 = mins
    x1, y1, z1 = maxs
    xs = np.array([(x0 + x1) / 2, x0, x0, x1, x1])
    ys = np.array([(y0 + y1) / 2, y0, y1, y0, y1])
    zs = np.full(5, (z0 + z1) / 2)
    pyproj = geo._pyproj()
    if crs.is_geographic:
        return xs, ys
    t = pyproj.Transformer.from_crs(crs, pyproj.CRS.from_epsg(4979 if crs.is_geocentric else 4326), always_xy=True)
    if crs.is_geocentric:
        lon, lat, _h = t.transform(xs, ys, zs)
    else:
        lon, lat = t.transform(xs, ys)
    return np.asarray(lon, dtype=float), np.asarray(lat, dtype=float)


def check(crs, mins, maxs, ll=None, circular=False) -> list[str]:
    """Empty list = plausible; otherwise one sentence per failed test."""
    hard, soft = classify(crs, mins, maxs, ll, circular)
    return hard + soft


def classify(crs, mins, maxs, ll=None, circular=False) -> tuple[list[str], list[str]]:
    """(hard, soft) reasons why the CRS does not fit the header bounds; both empty = plausible."""
    if crs is None:
        return ["No CRS."], []
    problems: list[str] = []
    soft: list[str] = []
    x0, y0, z0 = mins
    x1, y1, z1 = maxs
    if crs.is_geographic:
        if not (-180 <= x0 <= x1 <= 180 and -90 <= y0 <= y1 <= 90):
            return ([f"The coordinates ({x0:.3f} … {x1:.3f}, {y0:.3f} … {y1:.3f}) are not longitudes/latitudes, "
                    f"but {crs.name} is geographic."], [])
        if x1 - x0 > 5 or y1 - y0 > 5:
            soft.append(f"The data span more than 5 degrees, implausible for a point cloud in {crs.name}.")
    if crs.is_geocentric:
        r = math.sqrt(((x0 + x1) / 2) ** 2 + ((y0 + y1) / 2) ** 2 + ((z0 + z1) / 2) ** 2)
        if abs(r - 6371000.0) > 100000.0:
            return ([f"The coordinates lie {r / 1000:.0f} km from the Earth's centre, not near its surface, "
                    f"but {crs.name} is Earth-centred."], [])
    try:
        lon, lat = _ll_points(crs, mins, maxs) if ll is None else ll(crs, mins, maxs)
    except Exception as e:  # noqa: BLE001
        return ([f"The header bounds cannot be transformed from {crs.name} to WGS 84 ({e})."], [])
    if not (np.all(np.isfinite(lon)) and np.all(np.isfinite(lat))
            and np.all(np.abs(lon) <= 180) and np.all(np.abs(lat) <= 90)):
        return ([f"The header bounds do not map to valid longitudes/latitudes in {crs.name}."], [])
    aou = crs.area_of_use
    if aou is not None:
        w, s, e, n = aou.west - MARGIN_DEG, aou.south - MARGIN_DEG, aou.east + MARGIN_DEG, aou.north + MARGIN_DEG
        if circular:
            # on the circle: a margin across +-180 degrees wraps (used with --source-crs)
            span = (aou.east - aou.west) % 360.0 or (360.0 if aou.east != aou.west else 0.0)
            full = span + 2 * MARGIN_DEG
            inside_lon = np.ones_like(lon, dtype=bool) if full >= 360.0 else (((lon - w) % 360.0) <= full)
        elif aou.west <= aou.east:
            inside_lon = (lon >= w) & (lon <= e)
        else:  # crosses the antimeridian
            inside_lon = (lon >= w) | (lon <= e)
        inside = inside_lon & (lat >= s) & (lat <= n)
        if not np.all(inside):
            problems.append(f"The data (centre {lon[0]:.4f}, {lat[0]:.4f}) lie outside the area of use of "
                            f"{crs.name} ({aou.name.split(':')[0].rstrip('.')}).")
    on_land = any(geo.point_on_land(float(a), float(b), "ne_10m_land.shp", LAND_BUFFER_DEG)
                  for a, b in zip(lon, lat)) or \
        any(geo.point_on_land(float(a), float(b), "ne_10m_minor_islands.shp", LAND_BUFFER_DEG)
            for a, b in zip(lon, lat))
    if not on_land:
        soft.append(f"{SEA}: neither the centre ({lon[0]:.4f}, {lat[0]:.4f}) nor a corner lies on land.")
    return problems, soft


def at_sea(reasons) -> str | None:
    """The at-sea reason among ``reasons``, if any. At sea always stops the run (Kilian, 10 Dec 2026):
    the uploader names the CRS that lands on land, or 'local', or replaces the file."""
    return next((r for r in reasons if r.startswith(SEA)), None)

