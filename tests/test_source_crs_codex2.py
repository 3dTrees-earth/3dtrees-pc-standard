"""Regression tests for the second Codex review of the reprojecting --source-crs (12 Dec 2026)."""
import json
import os
import struct

import laspy
import numpy as np
import pyproj

from conftest import geokeys, make_las, run_tool

TM9 = pyproj.CRS("+proj=tmerc +lat_0=0 +lon_0=9.123 +k=0.9996 +x_0=500000 +y_0=0 +datum=WGS84 +units=m +type=crs")
AEQD = pyproj.CRS("+proj=aeqd +lat_0=48.2 +lon_0=7.8 +x_0=413000 +y_0=5318000 +datum=WGS84 +units=m +type=crs")
BOUND = pyproj.CRS("+proj=utm +zone=32 +ellps=GRS80 +towgs84=100,200,300 +units=m +type=crs")


def meta(out, name="a"):
    return json.load(open(os.path.join(out, f"{name}.json")))


def pts(path):
    b = laspy.read(str(path))
    return np.asarray(b.x), np.asarray(b.y), np.asarray(b.z), b.header.parse_crs()


def same_xyz(a_path, b_path):
    a, b = laspy.read(str(a_path)), laspy.read(str(b_path))
    for k in ("x", "y", "z"):
        np.testing.assert_allclose(np.asarray(getattr(b, k)), np.asarray(getattr(a, k)), rtol=0, atol=0.0015)


def wkt_with_keys(tmp_path, wkt, keys, **kw):
    vlr = laspy.VLR("LASF_Projection", 34735, "GeoKeys", geokeys((1024, 0, 1, 1), *keys))
    return make_las(tmp_path / "a.las", pf=6, version="1.4", wkt=wkt, vlrs=(vlr,), **kw)


# 1. choosing the file's GeoKeys never moves points -----------------------------------------
def test_geokeys_chosen_over_a_custom_tm_wkt(tmp_path):
    p = wkt_with_keys(tmp_path, TM9.to_wkt("WKT1_GDAL"), [(3072, 0, 1, 32632), (3076, 0, 1, 9001)])
    out = tmp_path / "o"
    assert run_tool(p, out, "--source-crs", "32632") == 0
    same_xyz(p, out / "a.laz")
    assert meta(out)["crs"]["epsg"] == 32632 and not meta(out)["conversion"]


def test_geokeys_chosen_over_an_unidentified_wkt(tmp_path):
    p = wkt_with_keys(tmp_path, AEQD.to_wkt("WKT1_GDAL"), [(3072, 0, 1, 32632), (3076, 0, 1, 9001)])
    out = tmp_path / "o"
    assert run_tool(p, out, "--source-crs", "32632") == 0
    same_xyz(p, out / "a.laz")


def test_geokeys_height_chosen_over_the_wkt_height(tmp_path):
    p = wkt_with_keys(tmp_path, pyproj.CRS("EPSG:26918+6360").to_wkt("WKT1_GDAL"),
                      [(3072, 0, 1, 26918), (4096, 0, 1, 5703)], x0=486300, y0=4422200, z0=100, extent=50)
    out = tmp_path / "o"
    assert run_tool(p, out, "--source-crs", "EPSG:26918+5703") == 0
    same_xyz(p, out / "a.laz")  # Z stays 100-110, now labelled NAVD88 metres as chosen
    crs = pts(out / "a.laz")[3]
    assert crs.sub_crs_list[1].to_epsg() == 5703


# 2. the file CRS is judged by its exact definition when a source CRS is given --------------
def test_grads_file_is_placed_through_wgs84(tmp_path):
    p = make_las(tmp_path / "a.las", pf=6, version="1.4", wkt=pyproj.CRS.from_epsg(4807).to_wkt("WKT1_GDAL"),
                 x0=-2.0, y0=55.0, z0=100, extent=0.001, scale=(1e-7, 1e-7, 0.001), offset=(0, 0, 0))
    out = tmp_path / "o"
    assert run_tool(p, out, "--source-crs", "4326") == 0
    x, y, z, crs = pts(out / "a.laz")
    lon, lat = pyproj.Transformer.from_crs(crs, 4326, always_xy=True).transform(float(np.mean(x)), float(np.mean(y)))
    assert abs(lon - 0.5364) < 0.01 and abs(lat - 49.4999) < 0.01


def test_custom_file_crs_not_discarded_for_a_near_match_epsg(tmp_path):
    tm10 = pyproj.CRS("+proj=tmerc +lat_0=0 +lon_0=10 +k=0.9996 +x_0=500000 +y_0=0 +datum=WGS84 +units=m +type=crs")
    p = make_las(tmp_path / "a.las", pf=6, version="1.4", wkt=tm10.to_wkt("WKT1_GDAL"), x0=473906.09, y0=6005848.007)
    out = tmp_path / "o"
    assert run_tool(p, out, "--source-crs", "3857") == 0
    x, y, z, crs = pts(out / "a.laz")
    lon, lat = pyproj.Transformer.from_crs(crs, 4326, always_xy=True).transform(float(np.mean(x)), float(np.mean(y)))
    assert abs(lon - 9.6) < 0.01 and abs(lat - 54.2) < 0.01


# 3. collection reads the exact definition of a standardized custom output -------------------
def test_collection_keeps_a_custom_output_crs(tmp_path):
    p = make_las(tmp_path / "a.las", epsg=25832)
    assert run_tool(p, tmp_path / "s", "--source-crs", TM9.to_wkt("WKT1_GDAL")) == 0
    d = tmp_path / "tiles"
    d.mkdir()
    os.replace(tmp_path / "s" / "a.laz", d / "a.laz")
    assert run_tool(d, tmp_path / "c", method="collection") == 0
    c = json.load(open(tmp_path / "c" / "collection_summary.json"))["collection"]
    assert abs(c["centroid"]["longitude"] - 7.8336) < 0.001
    make_las(tmp_path / "b.las", epsg=32632, x0=413100)
    assert run_tool(tmp_path / "b.las", tmp_path / "s2") == 0
    os.replace(tmp_path / "s2" / "b.laz", d / "b.laz")
    assert run_tool(d, tmp_path / "c2", method="collection") == 1  # different projections


# 4. heights -----------------------------------------------------------------------------
def test_other_height_datum_stops(tmp_path, capsys):
    p = make_las(tmp_path / "a.las", pf=6, version="1.4", wkt=pyproj.CRS("EPSG:26918+6360").to_wkt("WKT1_GDAL"),
                 x0=486300, y0=4422200, z0=100, extent=50)
    assert run_tool(p, tmp_path / "o", "--source-crs", "EPSG:26918+3855") == 1
    assert "geoid model" in capsys.readouterr().err


def test_projected_3d_ellipsoidal_heights_not_relabelled(tmp_path, capsys):
    p = make_las(tmp_path / "a.las", pf=6, version="1.4", wkt=pyproj.CRS(32618).to_3d().to_wkt("WKT2_2019"),
                 x0=486300, y0=4422200, z0=100, extent=50)
    assert run_tool(p, tmp_path / "o", "--source-crs", "EPSG:26918+6360") == 1
    assert "geoid model" in capsys.readouterr().err


# 5. a rejection after the points are read keeps the earlier outputs ---------------------------
def _stale_header(path):
    with open(path, "r+b") as f:
        f.seek(179)
        f.write(struct.pack("<6d", 7.86, 7.85, 48.01, 48.0, 310.0, 300.0))


def test_late_rejection_restores_earlier_outputs(tmp_path):
    p = make_las(tmp_path / "a.las", epsg=4326, x0=16.3, y0=48.2, z0=300, extent=0.001,
                 scale=(1e-7, 1e-7, 0.001), offset=(0, 0, 0))
    out = tmp_path / "o"
    assert run_tool(p, out) == 0
    before = {n: open(out / n, "rb").read() for n in os.listdir(out)}
    _stale_header(p)
    assert run_tool(p, out, "--source-crs", "32632") == 1
    assert {n: open(out / n, "rb").read() for n in os.listdir(out)} == before


def test_span_rejection_restores_earlier_outputs(tmp_path):
    p = make_las(tmp_path / "a.las", epsg=4326, x0=-45.0, y0=78.0, z0=10, extent=4.5,
                 scale=(1e-7, 1e-7, 0.001), offset=(0, 0, 0))
    out = tmp_path / "o"
    assert run_tool(p, out) == 0
    before = sorted(os.listdir(out))
    assert run_tool(p, out, "--source-crs", "3857") == 1
    assert sorted(os.listdir(out)) == before


# 6. area checks on every path ---------------------------------------------------------------
def test_area_of_a_compound_target_on_the_same_horizontal(tmp_path):
    p = make_las(tmp_path / "a.las", epsg=25832)
    assert run_tool(p, tmp_path / "o", "--source-crs", "5972") == 1


def test_area_of_a_compound_target_when_labelling(tmp_path):
    p = make_las(tmp_path / "a.las", epsg=None)
    assert run_tool(p, tmp_path / "o", "--source-crs", "5972") == 1


def test_area_with_the_points_read_on_the_same_crs(tmp_path):
    e, n = pyproj.Transformer.from_crs(4326, 32632, always_xy=True).transform(16.3, 48.2)
    p = make_las(tmp_path / "a.las", epsg=32632, x0=e, y0=n)
    with open(p, "r+b") as f:  # Freiburg header bounds
        f.seek(179)
        f.write(struct.pack("<6d", 413020.0, 413000.0, 5318020.0, 5318000.0, 260.0, 250.0))
    assert run_tool(p, tmp_path / "o", "--source-crs", "32632") == 1


# 7. a real datum shift is kept when labelling ------------------------------------------------
def test_towgs84_kept_when_labelling(tmp_path):
    p = make_las(tmp_path / "a.las", epsg=None)
    out = tmp_path / "o"
    assert run_tool(p, out, "--source-crs", BOUND.to_wkt("WKT1_GDAL")) == 0
    assert pts(out / "a.laz")[3].is_bound


def test_towgs84_kept_when_file_and_source_agree(tmp_path):
    w = BOUND.to_wkt("WKT1_GDAL")
    p = make_las(tmp_path / "a.las", pf=6, version="1.4", wkt=w)
    out = tmp_path / "o"
    assert run_tool(p, out, "--source-crs", w) == 0
    assert pts(out / "a.laz")[3].is_bound
    same_xyz(p, out / "a.laz")


# 8. 3D projected WKT -------------------------------------------------------------------------
def test_3d_projected_target(tmp_path):
    p = make_las(tmp_path / "a.las", epsg=25832)
    out = tmp_path / "o"
    assert run_tool(p, out, "--source-crs", pyproj.CRS(32632).to_3d().to_wkt()) == 0
    assert pts(out / "a.laz")[3].to_epsg() == 32632


def test_3d_projected_file_given_its_horizontal_is_not_requantized(tmp_path):
    p = make_las(tmp_path / "a.las", pf=6, version="1.4", wkt=pyproj.CRS(32632).to_3d().to_wkt("WKT2_2019"),
                 scale=(0.0001, 0.0001, 0.0001))
    out = tmp_path / "o"
    assert run_tool(p, out, "--source-crs", "32632") == 0
    a, b = laspy.read(p), laspy.read(str(out / "a.laz"))
    assert np.array_equal(np.asarray(a.X), np.asarray(b.X))


# 9. targets not in metres -------------------------------------------------------------------
def test_kilometre_target_ends_in_metres(tmp_path):
    km = pyproj.CRS("+proj=utm +zone=32 +datum=WGS84 +units=km +type=crs")
    p = make_las(tmp_path / "a.las", epsg=25832)
    out = tmp_path / "o"
    assert run_tool(p, out, "--source-crs", km.to_wkt("WKT1_GDAL")) == 0
    x, y, z, crs = pts(out / "a.laz")
    assert crs.axis_info[0].unit_conversion_factor == 1.0 and crs.to_epsg() == 32632
    assert abs(float(np.min(x)) - 413000) < 5
