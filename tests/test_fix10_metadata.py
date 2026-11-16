"""Fix 10: metadata blocks crs, repairs, conversion, tool_version, steps; old keys kept."""
import json

import laspy

from conftest import geokeys, make_las, run_tool

OLD = ["before_standardization", "after_standardization"]


def meta(tmp_path, p, *extra):
    out = tmp_path / "o"
    assert run_tool(p, out, *extra) == 0
    return json.load(open(out / "a.json"))


def test_blocks_for_a_file_crs(tmp_path):
    d = meta(tmp_path, make_las(tmp_path / "a.las", epsg=25832))
    assert list(d)[:2] == OLD
    assert d["tool_version"] == "1.3.0"
    assert d["crs"]["source"] == "file_geokeys" and d["crs"]["epsg"] == 25832 and d["crs"]["kind"] == "projected"
    assert d["conversion"] == {}
    assert {s["step"] for s in d["steps"]} >= {"check input", "write LAS 1.4 (pass B)"}
    assert all(s["wall_s"] >= 0 and s["peak_rss_mb"] > 0 for s in d["steps"])
    for k in ("bbox", "point_count", "crs", "dimensions", "standardized"):
        assert k in d["after_standardization"]


def test_blocks_for_local(tmp_path):
    d = meta(tmp_path, make_las(tmp_path / "a.las", epsg=None, x0=0, y0=0, offset=(0, 0, 0)))
    assert d["crs"]["source"] == "local" and d["crs"]["epsg"] is None
    assert any("LOCAL_CS" in r for r in d["repairs"])


def test_blocks_for_conversion_and_uploader(tmp_path):
    p = make_las(tmp_path / "a.las", epsg=None, x0=7.85, y0=47.99, extent=0.0003, scale=(1e-7, 1e-7, 0.001),
                 offset=(7, 47, 0))
    d = meta(tmp_path, p, "--source-crs", "4326", "--source-crs-origin", "uploader")
    assert d["crs"]["source"] == "source_crs_uploader" and d["crs"]["epsg"] == 32632
    assert d["conversion"]["target_epsg"] == 32632 and d["conversion"]["kind"] == "geographic"


def test_single_repair_is_still_a_list(tmp_path):
    import pyproj
    w = pyproj.CRS.from_epsg(25832).to_wkt("WKT1_GDAL")
    d = meta(tmp_path, make_las(tmp_path / "a.las", wkt=w, wkt_bit=False))
    assert isinstance(d["crs"]["repairs"], list) and isinstance(d["repairs"], list)
