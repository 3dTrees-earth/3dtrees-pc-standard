"""Fix 6 (3DT-2288, 3DT-1563): conversion to UTM."""
import json
import os

import laspy
import numpy as np
import pyproj
import pytest

from conftest import geokeys, make_las, run_tool


def out_crs(out, name="a"):
    return laspy.read(os.path.join(out, f"{name}.laz"))


def test_wgs84_degrees_to_utm(tmp_path):
    p = make_las(tmp_path / "a.las", epsg=None, x0=7.85, y0=47.99, extent=0.0003, scale=(1e-8, 1e-8, 0.001),
                 offset=(7, 47, 0), vlrs=[laspy.VLR("LASF_Projection", 34735, "",
                                                     geokeys((1024, 0, 1, 2), (2048, 0, 1, 4326)))])
    out = tmp_path / "o"
    assert run_tool(p, out) == 0
    b = out_crs(out)
    assert b.header.parse_crs().to_epsg() == 32632
    assert tuple(b.header.scales) == (0.001, 0.001, 0.001)
    a = laspy.read(p)
    t = pyproj.Transformer.from_crs(4326, 32632, always_xy=True)
    ex, ey = t.transform(np.asarray(a.x), np.asarray(a.y))
    assert np.max(np.abs(np.asarray(b.x) - ex)) <= 0.0006
    assert np.max(np.abs(np.asarray(b.y) - ey)) <= 0.0006
    assert np.allclose(np.asarray(b.z), np.asarray(a.z), atol=0.0006)
    assert "Converted geographic degrees" in open(out / "a.log.jsonl").read()


def test_etrs89_degrees_to_258xx(tmp_path):
    w = pyproj.CRS.from_epsg(4258).to_wkt("WKT1_GDAL")
    p = make_las(tmp_path / "a.las", pf=6, version="1.4", wkt=w, x0=7.85, y0=47.99, extent=0.0003,
                 scale=(1e-7, 1e-7, 0.001), offset=(7, 47, 0))
    out = tmp_path / "o"
    assert run_tool(p, out) == 0
    assert out_crs(out).header.parse_crs().to_epsg() == 25832


def test_ecef_to_utm(tmp_path):
    t = pyproj.Transformer.from_crs(4979, 4978, always_xy=True)
    X, Y, Z = t.transform(7.85, 47.99, 300.0)
    p = make_las(tmp_path / "a.las", pf=6, version="1.4", wkt=pyproj.CRS.from_epsg(4978).to_wkt("WKT1_GDAL"),
                 x0=X, y0=Y, z0=Z)
    out = tmp_path / "o"
    assert run_tool(p, out) == 0
    b = out_crs(out)
    assert b.header.parse_crs().to_epsg() == 32632
    assert 280 < float(np.mean(b.z)) < 330  # ellipsoidal height


def test_ecef_without_crs_stops(tmp_path, capsys):
    t = pyproj.Transformer.from_crs(4979, 4978, always_xy=True)
    X, Y, Z = t.transform(7.85, 47.99, 300.0)
    p = make_las(tmp_path / "a.las", epsg=None, x0=X, y0=Y, z0=Z)
    out = tmp_path / "o"
    assert run_tool(p, out) == 1
    assert os.listdir(out) == []
    assert "Earth-centred" in capsys.readouterr().err


def test_ecef_without_crs_with_source_crs(tmp_path):
    t = pyproj.Transformer.from_crs(4979, 4978, always_xy=True)
    X, Y, Z = t.transform(7.85, 47.99, 300.0)
    p = make_las(tmp_path / "a.las", epsg=None, x0=X, y0=Y, z0=Z)
    out = tmp_path / "o"
    assert run_tool(p, out, "--source-crs", "4978") == 0
    assert out_crs(out).header.parse_crs().to_epsg() == 32632


def test_feet_to_utm(tmp_path):
    p = make_las(tmp_path / "a.las", epsg=2272, x0=2690000, y0=235000, z0=300, extent=100)
    out = tmp_path / "o"
    assert run_tool(p, out) == 0
    b = out_crs(out)
    assert b.header.parse_crs().to_epsg() == 26918  # NAD83 / UTM zone 18N
    a = laspy.read(p)
    assert np.allclose(np.mean(b.z), np.mean(a.z) * 0.3048006096, atol=0.01)


def test_metre_utm_is_not_converted(tmp_path):
    p = make_las(tmp_path / "a.las", epsg=25832)
    out = tmp_path / "o"
    assert run_tool(p, out) == 0
    a, b = laspy.read(p), out_crs(out)
    assert np.array_equal(np.asarray(a.x), np.asarray(b.x))
