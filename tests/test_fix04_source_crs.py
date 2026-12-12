"""Fix 4 (3DT-2611, 3DT-3544): --source-crs always wins; only hard reasons stop the run."""
import json
import os

import pyproj
import pytest

from conftest import make_las, run_tool


def crs_of(out, name="a"):
    return json.load(open(os.path.join(out, f"{name}.json")))["after_standardization"]["crs"]


def log_of(out, name="a"):
    return open(os.path.join(out, f"{name}.log.jsonl")).read()


def test_fills_gap(tmp_path):
    p = make_las(tmp_path / "a.las", epsg=None)
    out = tmp_path / "o"
    assert run_tool(p, out, "--source-crs", "25832") == 0
    assert "EPSG:25832" in crs_of(out)
    assert "Used the source CRS" in log_of(out)


def test_differing_valid_file_crs_is_reprojected(tmp_path):
    # a given source CRS always wins (3DT-3544); a usable file CRS that differs is reprojected into
    # it (Kilian, 11 Dec 2026): file says 32632, the person says 25832
    p = make_las(tmp_path / "a.las", epsg=32632)
    out = tmp_path / "o"
    assert run_tool(p, out, "--target-crs", "25832") == 0
    assert "EPSG:25832" in crs_of(out)
    assert "CRS EPSG:32632 differs from the target CRS EPSG:25832: reprojected to EPSG:25832" in log_of(out)


def test_notes_stay_out_of_the_json(tmp_path):
    p = make_las(tmp_path / "a.las", epsg=32632)
    out = tmp_path / "o"
    assert run_tool(p, out, "--source-crs", "25832") == 0
    d = json.load(open(os.path.join(out, "a.json")))
    assert not any("source CRS" in r for r in d["repairs"] + d["crs"]["repairs"])
    assert d["crs"]["source"] == "source_crs"


def test_origin_option_is_gone(tmp_path):
    p = make_las(tmp_path / "a.las", epsg=None)
    out = tmp_path / "o"
    assert run_tool(p, out, "--source-crs", "25832", "--source-crs-origin", "uploader") == 1


def test_a_source_crs_that_puts_the_data_at_sea_stops(tmp_path):
    # UTM 31N coordinates in the North Sea: at sea stops the run (Kilian, 10 Dec 2026)
    p = make_las(tmp_path / "a.las", epsg=None, x0=500000, y0=6000000)
    assert run_tool(p, tmp_path / "o", "--source-crs", "32631") != 0


def test_wkt_source_crs(tmp_path):
    p = make_las(tmp_path / "a.las", epsg=None)
    out = tmp_path / "o"
    w = pyproj.CRS.from_epsg(25832).to_wkt("WKT1_GDAL")
    assert run_tool(p, out, "--source-crs", w) == 0
    assert "EPSG:25832" in crs_of(out)


def test_implausible_source_crs_stops(tmp_path, capsys):
    p = make_las(tmp_path / "a.las", epsg=None)
    out = tmp_path / "o"
    assert run_tool(p, out, "--source-crs", "2056") == 1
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
    assert run_tool(p, out, "--source-crs", "local") == 0
    assert "Used the source CRS (local coordinates)" in log_of(out)
    assert not (out / "a_convex_hull_wgs84.GeoJSON").exists()
