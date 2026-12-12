"""Regression tests for the Codex review of the reprojecting --source-crs (12 Dec 2026), one per finding."""
import json
import os
import struct

import laspy
import numpy as np
import pyproj
import pytest

from conftest import make_las, run_tool


def meta(out, name="a"):
    return json.load(open(os.path.join(out, f"{name}.json")))


def xyz(path):
    b = laspy.read(str(path))
    return np.asarray(b.x), np.asarray(b.y), np.asarray(b.z), b.header.parse_crs()


def expect_points(src_path, src_crs, dst_crs, out_path, atol=0.002):
    a = laspy.read(str(src_path))
    t = pyproj.Transformer.from_crs(src_crs, dst_crs, always_xy=True)
    ex, ey = t.transform(np.asarray(a.x), np.asarray(a.y))
    x, y, z, _ = xyz(out_path)
    np.testing.assert_allclose(x, ex, rtol=0, atol=atol)
    np.testing.assert_allclose(y, ey, rtol=0, atol=atol)


def test_p1_1_nonzero_towgs84_is_applied(tmp_path):
    p = make_las(tmp_path / "a.las", epsg=25832)
    w = pyproj.CRS("+proj=utm +zone=32 +ellps=GRS80 +towgs84=100,200,300 +units=m +type=crs").to_wkt("WKT1_GDAL")
    out = tmp_path / "o"
    assert run_tool(p, out, "--source-crs", w) == 0
    assert meta(out)["conversion"]["kind"] == "reproject"
    expect_points(p, pyproj.CRS.from_epsg(25832), pyproj.CRS.from_wkt(w), out / "a.laz")


def test_p1_2_custom_definition_is_not_replaced_by_an_epsg_guess(tmp_path):
    p = make_las(tmp_path / "a.las", epsg=25832)
    w = pyproj.CRS("+proj=tmerc +lat_0=0 +lon_0=9.123 +k=0.9996 +x_0=500000 +y_0=0 +datum=WGS84 +units=m "
                   "+type=crs").to_wkt("WKT1_GDAL")
    out = tmp_path / "o"
    assert run_tool(p, out, "--source-crs", w) == 0
    expect_points(p, pyproj.CRS.from_epsg(25832), pyproj.CRS.from_wkt(w), out / "a.laz")
    x = xyz(out / "a.laz")[0]
    assert abs(float(np.min(x)) - 403826) < 30  # not 413000 (EPSG:32632 at confidence 25)


def test_p1_2_custom_definition_labels_as_defined(tmp_path):
    p = make_las(tmp_path / "a.las", epsg=None)
    w = pyproj.CRS("+proj=tmerc +lat_0=0 +lon_0=9.123 +k=0.9996 +x_0=500000 +y_0=0 +datum=WGS84 +units=m "
                   "+type=crs").to_wkt("WKT1_GDAL")
    out = tmp_path / "o"
    assert run_tool(p, out, "--source-crs", w) == 0
    crs = xyz(out / "a.laz")[3]
    assert crs.to_epsg(min_confidence=90) is None and "9.123" in crs.to_wkt()


def test_p1_3a_file_height_system_kept_with_a_geographic_source_crs(tmp_path):
    w = pyproj.CRS("EPSG:4326+6360").to_wkt("WKT1_GDAL")
    p = make_las(tmp_path / "a.las", pf=6, version="1.4", wkt=w, x0=-75.16, y0=39.95, z0=100, extent=0.001,
                 scale=(1e-7, 1e-7, 0.001), offset=(0, 0, 0))
    out = tmp_path / "o"
    assert run_tool(p, out, "--source-crs", "4326") == 0
    x, y, z, crs = xyz(out / "a.laz")
    assert crs.is_compound and "NAVD88" in crs.sub_crs_list[1].name
    a = laspy.read(p)
    np.testing.assert_allclose(z, np.asarray(a.z) * 0.3048006096, rtol=0, atol=0.002)


def test_p1_3b_same_datum_height_in_other_units_is_converted(tmp_path):
    w = pyproj.CRS("EPSG:26918+6360").to_wkt("WKT1_GDAL")
    p = make_las(tmp_path / "a.las", pf=6, version="1.4", wkt=w, x0=486300, y0=4422200, z0=100, extent=50)
    out = tmp_path / "o"
    assert run_tool(p, out, "--source-crs", "EPSG:26918+5703") == 0
    x, y, z, crs = xyz(out / "a.laz")
    a = laspy.read(p)
    np.testing.assert_allclose(z, np.asarray(a.z) * 0.3048006096, rtol=0, atol=0.002)
    np.testing.assert_allclose(x, np.asarray(a.x), rtol=0, atol=0.002)
    assert crs.sub_crs_list[1].axis_info[0].unit_conversion_factor == 1.0


def test_p1_3c_ellipsoidal_heights_are_not_read_in_the_given_height_unit(tmp_path):
    X, Y, Z = pyproj.Transformer.from_crs(4979, 4978, always_xy=True).transform(-75.16, 39.95, 100.0)
    w = pyproj.CRS.from_epsg(4979).to_wkt("WKT2_2019")
    p = make_las(tmp_path / "a.las", pf=6, version="1.4", wkt=w, x0=-75.16, y0=39.95, z0=100, extent=0.001,
                 scale=(1e-7, 1e-7, 0.001), offset=(0, 0, 0))
    out = tmp_path / "o"
    assert run_tool(p, out, "--source-crs", "EPSG:26918+6360") == 0
    x, y, z, crs = xyz(out / "a.laz")
    a = laspy.read(p)
    np.testing.assert_allclose(z, np.asarray(a.z), rtol=0, atol=0.002)  # ellipsoidal metres kept
    assert not (crs.is_compound and "NAVD88" in crs.sub_crs_list[1].name)


@pytest.mark.parametrize("given", ["7837", 'LOCAL_CS["site",LOCAL_DATUM["x",32767],UNIT["metre",1],AXIS["E",EAST],AXIS["N",NORTH]]'])
def test_p1_4_height_only_or_engineering_source_crs_stops_cleanly(tmp_path, capsys, given):
    p = make_las(tmp_path / "a.las", epsg=25832)
    out = tmp_path / "o"
    assert run_tool(p, out, "--source-crs", given) == 1
    assert "no map coordinates" in capsys.readouterr().err
    assert os.listdir(out) == []


def test_p1_5_collection_does_not_claim_a_reprojection(tmp_path, capsys):
    d = tmp_path / "tiles"
    d.mkdir()
    make_las(d / "t1.las", epsg=25832)
    make_las(d / "t2.las", epsg=32632, x0=413100)
    out = tmp_path / "o"
    assert run_tool(d, out, "--source-crs", "32632", method="collection") == 1
    err = capsys.readouterr()
    assert "does not reproject" in (err.out + err.err)


def test_p1_5_single_file_with_one_source_crs_then_collection_passes(tmp_path):
    d = tmp_path / "std"
    d.mkdir()
    for name, epsg, x0 in (("t1", 25832, 413000), ("t2", 32632, 413100), ("t3", None, 413200)):
        p = make_las(tmp_path / f"{name}.las", epsg=epsg, x0=x0)
        assert run_tool(p, tmp_path / name, "--source-crs", "25832") == 0
        os.replace(tmp_path / name / f"{name}.laz", d / f"{name}.laz")
    assert run_tool(d, tmp_path / "c", method="collection") == 0
    assert json.load(open(tmp_path / "c" / "collection_summary.json"))["collection"]["gate"]["passed"] is True


def test_p1_6_a_rejected_rerun_keeps_the_previous_outputs(tmp_path):
    p = make_las(tmp_path / "a.las", epsg=25832)
    out = tmp_path / "o"
    assert run_tool(p, out) == 0
    before = sorted(os.listdir(out))
    assert run_tool(p, out, "--source-crs", "4269") == 1
    assert sorted(os.listdir(out)) == before


def test_p1_7a_compound_target_uses_its_own_area(tmp_path, capsys):
    p = make_las(tmp_path / "a.las", epsg=4326, x0=7.85, y0=48.0, z0=300, extent=0.001,
                 scale=(1e-7, 1e-7, 0.001), offset=(0, 0, 0))
    assert run_tool(p, tmp_path / "o", "--source-crs", "5972") == 1  # ETRS89 / UTM 32N + NN2000 (Norway)
    assert "outside the area of use" in capsys.readouterr().err


def test_p1_7b_stale_header_bounds_do_not_pass_the_area_check(tmp_path, capsys):
    p = make_las(tmp_path / "a.las", epsg=4326, x0=16.3, y0=48.2, z0=300, extent=0.001,
                 scale=(1e-7, 1e-7, 0.001), offset=(0, 0, 0))
    with open(p, "r+b") as f:  # header bounds of Freiburg, points near Vienna
        f.seek(179)
        f.write(struct.pack("<6d", 7.86, 7.85, 48.01, 48.0, 310.0, 300.0))
    assert run_tool(p, tmp_path / "o", "--source-crs", "32632") == 1
    assert "outside the area of use" in capsys.readouterr().err


def test_p1_8_non_wgs84_degrees_pick_the_right_zone(tmp_path):
    w = pyproj.CRS.from_epsg(4807).to_wkt("WKT1_GDAL")  # NTF (Paris), grads
    p = make_las(tmp_path / "a.las", pf=6, version="1.4", wkt=w, x0=5.0, y0=49.0, z0=300, extent=0.001,
                 scale=(1e-7, 1e-7, 0.001), offset=(0, 0, 0))
    out = tmp_path / "o"
    assert run_tool(p, out, "--source-crs", "4326") == 0
    assert meta(out)["crs"]["epsg"] == 32632


def test_p2_target_without_epsg_on_las12(tmp_path):
    p = make_las(tmp_path / "a.las", epsg=25832)  # LAS 1.2
    w = pyproj.CRS("+proj=aeqd +lat_0=48.2 +lon_0=7.8 +datum=WGS84 +units=m +type=crs").to_wkt("WKT1_GDAL")
    out = tmp_path / "o"
    assert run_tool(p, out, "--source-crs", w) == 0
    assert "EPSG:None" not in json.dumps(meta(out))


def test_p2_antimeridian_margin(tmp_path):
    p = make_las(tmp_path / "a.las", epsg=4326, x0=-179.0, y0=68.0, z0=10, extent=0.001,
                 scale=(1e-7, 1e-7, 0.001), offset=(0, 0, 0))
    assert run_tool(p, tmp_path / "o", "--source-crs", "32660") == 0


def test_p2_no_silent_local_fallback_when_reprojecting(tmp_path):
    p = make_las(tmp_path / "a.las", epsg=4326, x0=-180.0, y0=68.0, z0=10, extent=0.001,
                 scale=(1e-7, 1e-7, 0.001), offset=(0, 0, 0))
    out = tmp_path / "o"
    rc = run_tool(p, out, "--source-crs", "32601")
    assert rc == 1 or meta(out)["crs"]["epsg"] == 32601


def test_p2_too_large_span_stops(tmp_path, capsys):
    p = make_las(tmp_path / "a.las", epsg=4326, x0=-45.0, y0=78.0, z0=10, extent=4.5,
                 scale=(1e-7, 1e-7, 0.001), offset=(0, 0, 0))
    assert run_tool(p, tmp_path / "o", "--source-crs", "3857") == 1
