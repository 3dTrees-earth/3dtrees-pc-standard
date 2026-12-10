"""Tropics georeferencing handoffs (std13/report.md, 10 Dec 2026)."""
import glob
import struct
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


def test_h2_a_file_crs_that_puts_the_data_at_sea_stops(tmp_path):
    # About 280 km east of Barbados: the buffer does not reach it, and at sea stops the run.
    p = make_las(tmp_path / "in.las", x0=500000.0, y0=1500000.0, epsg=None, wkt=UTM21N)
    assert run_tool(p, tmp_path / "o") != 0


def test_h1_the_collection_step_keeps_a_source_crs_given_to_the_single_file_step(tmp_path):
    p = make_las(tmp_path / "in.las", x0=604972.0, y0=644286.0, z0=-25.0, extent=70.0, epsg=None)
    single = tmp_path / "single"
    assert run_tool(p, single, "--source-crs", "32621") == 0
    assert _crs(single)["epsg"] == 32621
    coll = tmp_path / "coll"
    assert run_tool(single, coll, method="collection") == 0
    summary = json.load(open(coll / "collection_summary.json"))["collection"]
    assert summary["crs_epsg_values"] == 32621


def _degrees(tmp_path):
    # Brunei pattern: lon/lat in degrees at scale 1e-8, no CRS record.
    return make_las(tmp_path / "in.las", x0=114.520, y0=4.654, z0=20.0, extent=0.004,
                    scale=(1e-8, 1e-8, 1e-4), offset=(114.5, 4.7, 0.0), epsg=None)


def test_h4_degrees_without_a_crs_stop_and_ask(tmp_path):
    assert run_tool(_degrees(tmp_path), tmp_path / "o") != 0


def test_h4_degrees_with_epsg_4326_are_converted_to_utm(tmp_path):
    out = tmp_path / "o"
    assert run_tool(_degrees(tmp_path), out, "--source-crs", "4326") == 0
    assert _crs(out)["epsg"] == 32650


def test_h4_local_keeps_degree_values_as_they_are(tmp_path):
    out = tmp_path / "o"
    assert run_tool(_degrees(tmp_path), out, "--source-crs", "local") == 0
    assert _crs(out)["epsg"] is None


def _zeroed_bounds(tmp_path):
    # Dataset 3374 pattern: local metres at a fine scale, header bounds written as zeros.
    p = make_las(tmp_path / "in.las", x0=-1062.0, y0=11.0, extent=30.0,
                 scale=(4e-8, 2.5e-7, 1.7e-8), offset=(-1000.0, -100.0, 0.0), z0=0.0, epsg=None)
    with open(p, "r+b") as f:
        f.seek(179)
        f.write(struct.pack("<6d", 0, 0, 0, 0, 0, 0))
    return p


def test_zeroed_header_bounds_are_not_taken_for_degrees(tmp_path):
    out = tmp_path / "o"
    assert run_tool(_zeroed_bounds(tmp_path), out) == 0
    assert _crs(out)["source"] == "local"


def test_a_source_crs_the_points_cannot_be_in_stops_instead_of_turning_local(tmp_path):
    assert run_tool(_zeroed_bounds(tmp_path), tmp_path / "o", "--source-crs", "4326") != 0
