"""Tropics georeferencing handoffs (std13/report.md, 10 Dec 2026)."""
import glob
import json

from pyproj import CRS

from conftest import make_las, run_tool

UTM21N = CRS.from_epsg(32621).to_wkt("WKT1_GDAL")


def _crs(out):
    return json.load(open(glob.glob(str(out / "*.json"))[0]))["crs"]


def test_h2_a_coastal_plot_just_beyond_the_land_polygons_keeps_its_file_crs(tmp_path):
    # Suriname SU5: centre -56.0517, 5.8283, 0-2 km beyond the Natural Earth coastline.
    p = make_las(tmp_path / "in.las", x0=604972.0, y0=644286.0, z0=-25.0, extent=70.0,
                 epsg=None, wkt=UTM21N)
    out = tmp_path / "o"
    assert run_tool(p, out) == 0
    crs = _crs(out)
    assert crs["source"] == "file_wkt" and crs["epsg"] == 32621


def test_h2_open_sea_still_drops_the_file_crs(tmp_path):
    # About 280 km east of Barbados: the buffer does not reach it.
    p = make_las(tmp_path / "in.las", x0=500000.0, y0=1500000.0, epsg=None, wkt=UTM21N)
    out = tmp_path / "o"
    assert run_tool(p, out) == 0
    assert _crs(out)["epsg"] is None


def test_h1_the_collection_step_keeps_a_source_crs_given_to_the_single_file_step(tmp_path):
    p = make_las(tmp_path / "in.las", x0=500000.0, y0=1500000.0, epsg=None)
    single = tmp_path / "single"
    assert run_tool(p, single, "--source-crs", "32621") == 0
    assert _crs(single)["epsg"] == 32621
    coll = tmp_path / "coll"
    assert run_tool(single, coll, method="collection") == 0
    summary = json.load(open(coll / "collection_summary.json"))["collection"]
    assert summary["crs_epsg_values"] == 32621
