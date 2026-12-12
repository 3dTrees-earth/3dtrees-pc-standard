"""--source-crs that differs from a usable file CRS: reproject from the file's CRS into the given one
(Kilian, 11 Dec 2026). No CRS / an unusable CRS in the file: the given CRS labels the points."""
import json
import os

import laspy
import numpy as np
import pyproj

from conftest import make_las, run_tool


def meta(out, name="a"):
    return json.load(open(os.path.join(out, f"{name}.json")))


def log_of(out, name="a"):
    return open(os.path.join(out, f"{name}.log.jsonl")).read()


def pts(path):
    b = laspy.read(str(path))
    return np.asarray(b.x), np.asarray(b.y), np.asarray(b.z), b.header.parse_crs()


def test_25832_file_given_32632_is_reprojected(tmp_path):
    p = make_las(tmp_path / "a.las", epsg=25832)
    out = tmp_path / "o"
    assert run_tool(p, out, "--target-crs", "EPSG:32632") == 0
    d = meta(out)
    assert d["crs"]["epsg"] == 32632 and d["crs"]["source"] == "target_crs"
    assert d["crs"]["reprojected_from"] == "EPSG:25832 (file_geokeys)"
    assert d["conversion"]["kind"] == "reproject" and d["conversion"]["target_epsg"] == 32632
    assert "CRS EPSG:25832 differs from the target CRS EPSG:32632: reprojected to EPSG:32632" in log_of(out)
    x, y, z, crs = pts(out / "a.laz")
    assert crs.to_epsg() == 32632
    a = laspy.read(p)
    ex, ey = pyproj.Transformer.from_crs(25832, 32632, always_xy=True).transform(np.asarray(a.x), np.asarray(a.y))
    np.testing.assert_allclose(x, ex, rtol=0, atol=0.002)  # point by point, order kept
    np.testing.assert_allclose(y, ey, rtol=0, atol=0.002)
    np.testing.assert_allclose(z, np.asarray(a.z), rtol=0, atol=0.002)


def test_zone_33_tile_given_zone_32_lands_in_zone_32(tmp_path):
    lon, lat = 12.5, 48.0
    e33, n33 = pyproj.Transformer.from_crs(4326, 32633, always_xy=True).transform(lon, lat)
    e32, n32 = pyproj.Transformer.from_crs(4326, 32632, always_xy=True).transform(lon, lat)
    p = make_las(tmp_path / "a.las", epsg=32633, x0=e33, y0=n33, extent=50)
    out = tmp_path / "o"
    assert run_tool(p, out, "--target-crs", "32632") == 0
    x, y, z, crs = pts(out / "a.laz")
    assert crs.to_epsg() == 32632
    assert abs(np.min(x) - e32) < 60 and abs(np.min(y) - n32) < 60
    a = laspy.read(p)
    ex, ey = pyproj.Transformer.from_crs(32633, 32632, always_xy=True).transform(np.asarray(a.x), np.asarray(a.y))
    np.testing.assert_allclose(x, ex, rtol=0, atol=0.002)
    np.testing.assert_allclose(y, ey, rtol=0, atol=0.002)
    np.testing.assert_allclose(z, np.asarray(a.z), rtol=0, atol=0.002)  # heights untouched


def test_degree_file_given_25832_stays_25832(tmp_path):
    p = make_las(tmp_path / "a.las", epsg=4326, x0=7.85, y0=47.99, z0=300, extent=0.001,
                 scale=(1e-7, 1e-7, 0.001), offset=(0, 0, 0))
    out = tmp_path / "o"
    assert run_tool(p, out, "--target-crs", "25832") == 0
    x, y, z, crs = pts(out / "a.laz")
    assert crs.to_epsg() == 25832  # not the automatic WGS 84 UTM zone 32632
    a = laspy.read(p)
    ex, ey = pyproj.Transformer.from_crs(4326, 25832, always_xy=True).transform(np.asarray(a.x), np.asarray(a.y))
    np.testing.assert_allclose(x, ex, rtol=0, atol=0.002)
    np.testing.assert_allclose(y, ey, rtol=0, atol=0.002)


def test_no_file_crs_given_25832_labels(tmp_path):
    p = make_las(tmp_path / "a.las", epsg=None)
    out = tmp_path / "o"
    assert run_tool(p, out, "--source-crs", "25832") == 0
    d = meta(out)
    assert d["crs"]["epsg"] == 25832 and not d["conversion"] and "reprojected_from" not in d["crs"]
    a, (x, y, z, crs) = laspy.read(p), pts(out / "a.laz")
    assert np.array_equal(np.asarray(a.x), x)


def test_riegl_meter_wkt_given_its_epsg_is_repaired_not_reprojected(tmp_path):
    w = pyproj.CRS.from_epsg(32630).to_wkt("WKT1_GDAL").replace(
        'UNIT["degree",0.0174532925199433,AUTHORITY["EPSG","9122"]]', 'UNIT["Meter",1]')
    p = make_las(tmp_path / "a.las", pf=6, version="1.4", wkt=w, x0=263000, y0=4424700, z0=310)
    out = tmp_path / "o"
    assert run_tool(p, out, "--source-crs", "32630") == 0
    d = meta(out)
    assert d["crs"]["epsg"] == 32630 and not d["conversion"]
    assert "reprojected" not in log_of(out)
    a, (x, y, z, crs) = laspy.read(p), pts(out / "a.laz")
    assert np.array_equal(np.asarray(a.x), x)


def test_same_crs_with_zero_towgs84_changes_nothing(tmp_path):
    w = pyproj.CRS.from_epsg(25832).to_wkt("WKT1_GDAL").replace(
        'AUTHORITY["EPSG","6258"]]', 'TOWGS84[0,0,0,0,0,0,0],AUTHORITY["EPSG","6258"]]', 1)
    p = make_las(tmp_path / "a.las", pf=6, version="1.4", wkt=w)
    out = tmp_path / "o"
    assert run_tool(p, out, "--source-crs", "25832") == 0
    assert not meta(out)["conversion"] and "reprojected" not in log_of(out)


def test_outside_the_given_crs_area_of_use_stops(tmp_path, capsys):
    p = make_las(tmp_path / "a.las", epsg=25832)  # Freiburg
    out = tmp_path / "o"
    assert run_tool(p, out, "--target-crs", "32617") == 1  # UTM 17N, Florida/Ohio
    assert "outside the area of use of the given CRS" in capsys.readouterr().err
    assert os.listdir(out) == []


def test_target_must_be_projected_in_metres(tmp_path, capsys):
    # one CRS for the whole dataset: degrees, feet or Earth-centred would end in per-tile UTM zones
    p = make_las(tmp_path / "a.las", epsg=25832)
    for t in ("4326", "4978", "2272"):
        assert run_tool(p, tmp_path / f"o{t}", "--target-crs", t) == 1, t
    assert "give a projected CRS in metres" in capsys.readouterr().err
    folder = tmp_path / "laz"
    folder.mkdir()
    make_las(folder / "a.las")
    assert run_tool(folder, tmp_path / "c", "--target-crs", "4326", method="collection") != 0


def test_conflict_answer_names_the_geokeys_crs_relabels(tmp_path):
    # upload form (PR #1463): "names two coordinate systems - which one are the points in?"; the
    # answer is the GeoKeys CRS, which the file names itself: label, do not reproject from the WKT
    from crs_cases import build
    for case, given, want in (("H2", "25833", 25833), ("I3", "32633", 32633)):
        p = build(case, tmp_path / f"{case}.las", n=500)
        out = tmp_path / case
        assert run_tool(p, out, "--source-crs", given) == 0
        d = json.load(open(os.path.join(out, f"{case}.json")))
        assert d["crs"]["epsg"] == want and not d["conversion"] and "reprojected_from" not in d["crs"]
        a, b = laspy.read(str(p)), laspy.read(str(out / f"{case}.laz"))
        assert np.array_equal(np.asarray(a.x), np.asarray(b.x))
        assert "(no reprojection)" in open(os.path.join(out, f"{case}.log.jsonl")).read()


def test_conflict_answer_names_the_wkt_crs_changes_nothing(tmp_path):
    from crs_cases import build
    p = build("H2", tmp_path / "H2.las", n=500)
    out = tmp_path / "o"
    assert run_tool(p, out, "--source-crs", "25832") == 0
    d = json.load(open(os.path.join(out, "H2.json")))
    assert d["crs"]["epsg"] == 25832 and not d["conversion"]
