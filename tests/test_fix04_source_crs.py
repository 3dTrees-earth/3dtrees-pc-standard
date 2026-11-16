"""Fix 4 (3DT-2611): --source-crs and --source-crs-origin."""
import json
import os

import pyproj
import pytest

from conftest import make_las, run_tool


def crs_of(out, name="a"):
    return json.load(open(os.path.join(out, f"{name}.json")))["after_standardization"]["crs"]


def log_of(out, name="a"):
    return open(os.path.join(out, f"{name}.log.jsonl")).read()


def test_detected_fills_gap(tmp_path):
    p = make_las(tmp_path / "a.las", epsg=None)
    out = tmp_path / "o"
    assert run_tool(p, out, "--source-crs", "25832", "--source-crs-origin", "detected") == 0
    assert "EPSG:25832" in crs_of(out)
    assert "Used the detected source CRS" in log_of(out)


def test_detected_does_not_override_valid_file_crs(tmp_path):
    p = make_las(tmp_path / "a.las", epsg=25832)
    out = tmp_path / "o"
    assert run_tool(p, out, "--source-crs", "EPSG:32632", "--source-crs-origin", "detected") == 0
    assert "EPSG:25832" in crs_of(out)
    assert "was ignored" in log_of(out)


def test_uploader_overrides(tmp_path):
    # file says 32632 (same coordinates as 25832 to within a metre); the uploader confirms 25832
    p = make_las(tmp_path / "a.las", epsg=32632)
    out = tmp_path / "o"
    assert run_tool(p, out, "--source-crs", "25832", "--source-crs-origin", "uploader") == 0
    assert "EPSG:25832" in crs_of(out)
    assert "overrides the file CRS" in log_of(out)


def test_wkt_source_crs(tmp_path):
    p = make_las(tmp_path / "a.las", epsg=None)
    out = tmp_path / "o"
    w = pyproj.CRS.from_epsg(25832).to_wkt("WKT1_GDAL")
    assert run_tool(p, out, "--source-crs", w) == 0
    assert "EPSG:25832" in crs_of(out)


def test_implausible_source_crs_stops(tmp_path, capsys):
    p = make_las(tmp_path / "a.las", epsg=None)
    out = tmp_path / "o"
    assert run_tool(p, out, "--source-crs", "2056", "--source-crs-origin", "uploader") == 1
    assert os.listdir(out) == []
    assert "does not fit the data" in capsys.readouterr().err


def test_unparsable_source_crs_stops(tmp_path, capsys):
    p = make_las(tmp_path / "a.las", epsg=None)
    out = tmp_path / "o"
    assert run_tool(p, out, "--source-crs", "not a crs") == 1
    assert "cannot be used" in capsys.readouterr().err


def test_uploader_local_overrides_file_crs(tmp_path):
    p = make_las(tmp_path / "a.las", epsg=25832)
    out = tmp_path / "o"
    assert run_tool(p, out, "--source-crs", "local", "--source-crs-origin", "uploader") == 0
    assert "overrides the file CRS" in log_of(out)
    assert not (out / "a_convex_hull_wgs84.GeoJSON").exists()
