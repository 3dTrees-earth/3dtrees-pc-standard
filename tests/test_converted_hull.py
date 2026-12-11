"""Converted inputs (ECEF, degrees, feet): the WGS 84 hull and the point density come from the
converted (UTM) coordinates, not from the raw X/Y (3452: ECEF hull on the equator, density 1.6x)."""
import json
import os
import re

import laspy
import numpy as np
import pyproj
from shapely.geometry import MultiPoint

from conftest import make_las, run_tool


def _hull(out):
    g = json.load(open(os.path.join(out, "a_convex_hull_wgs84.GeoJSON")))
    return np.array(g["features"][0]["geometry"]["coordinates"][0])


def _density(out):
    for line in open(os.path.join(out, "a.log.jsonl")):
        m = re.search(r"Point density: ([0-9.e+]+) points", json.loads(line)["msg"])
        if m:
            return float(m.group(1))
    raise AssertionError("no density line")


def _utm_density(out):
    b = laspy.read(os.path.join(out, "a.laz"))
    area = MultiPoint(np.c_[np.asarray(b.x), np.asarray(b.y)]).convex_hull.area
    return len(b.points) / area


def test_ecef_hull_at_its_latitude(tmp_path):
    lon0, lat0 = 138.633, -34.97  # Adelaide, as dataset 3452
    X, Y, Z = pyproj.Transformer.from_crs(4979, 4978, always_xy=True).transform(lon0, lat0, 100.0)
    p = make_las(tmp_path / "a.las", epsg=None, x0=X, y0=Y, z0=Z, extent=100)
    out = tmp_path / "o"
    assert run_tool(p, out, "--source-crs", "EPSG:4978") == 0
    ring = _hull(out)
    assert abs(float(np.mean(ring[:, 1])) - lat0) < 0.01
    assert abs(float(np.mean(ring[:, 0])) - lon0) < 0.01
    assert abs(_density(out) / _utm_density(out) - 1) < 0.01


def test_ecef_crs_in_file_hull_at_its_latitude(tmp_path):
    X, Y, Z = pyproj.Transformer.from_crs(4979, 4978, always_xy=True).transform(7.85, 47.99, 300.0)
    p = make_las(tmp_path / "a.las", pf=6, version="1.4", wkt=pyproj.CRS.from_epsg(4978).to_wkt("WKT1_GDAL"),
                 x0=X, y0=Y, z0=Z, extent=50)
    out = tmp_path / "o"
    assert run_tool(p, out) == 0
    ring = _hull(out)
    assert abs(float(np.mean(ring[:, 1])) - 47.99) < 0.01
    assert abs(_density(out) / _utm_density(out) - 1) < 0.01


def test_degrees_density_in_square_metres(tmp_path):
    p = make_las(tmp_path / "a.las", epsg=4326, x0=7.85, y0=47.99, z0=300, extent=0.001,
                 scale=(1e-7, 1e-7, 0.001), offset=(0, 0, 0))
    out = tmp_path / "o"
    assert run_tool(p, out) == 0
    assert abs(_density(out) / _utm_density(out) - 1) < 0.01
    assert abs(float(np.mean(_hull(out)[:, 1])) - 47.9905) < 0.001


def test_feet_density_in_square_metres(tmp_path):
    p = make_las(tmp_path / "a.las", epsg=2272, x0=2690000, y0=235000, z0=300, extent=100)
    out = tmp_path / "o"
    assert run_tool(p, out) == 0
    assert abs(_density(out) / _utm_density(out) - 1) < 0.01
