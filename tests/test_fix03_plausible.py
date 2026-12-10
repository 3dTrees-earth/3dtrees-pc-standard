"""Fix 3: plausibility test of a CRS (area of use, real land check, units)."""
import json

import pyproj
import pytest

from conftest import make_las, run_tool
from pc_standard import geo, plausible

geo._pyproj()


def chk(code, mins, maxs):
    return plausible.check(pyproj.CRS.from_epsg(code), mins, maxs)


def test_good_utm():
    assert chk(25832, (413000, 5318000, 200), (413050, 5318050, 260)) == []


def test_local_coordinates_in_projected_crs_fail():  # 1939 / 2037 / 2051 pattern
    p = chk(25832, (0, 0, 0), (40, 40, 10))
    assert p and "area of use" in p[0]


def test_north_sea_fails_land():  # the case 1.2.1 never caught
    p = chk(32631, (520000, 6000000, 0), (520030, 6000030, 5))
    assert any("land" in x for x in p)


def test_geographic_with_projected_coordinates_fails():
    p = chk(4326, (413000, 5318000, 0), (413050, 5318050, 5))
    assert p and "not longitudes/latitudes" in p[0]


def test_geographic_degrees_ok():
    assert chk(4326, (7.85, 47.99, 300), (7.851, 47.991, 330)) == []


def test_geocentric_far_from_surface_fails():
    assert chk(4978, (0, 0, 0), (30, 30, 30))


def test_geocentric_ok():
    assert chk(4978, (4232000, 583000, 4717000), (4232030, 583030, 4717030)) == []


def test_feet_crs_ok():
    assert chk(2272, (2690000, 235000, 300), (2690100, 235100, 320)) == []


def test_end_to_end_local_coords_with_crs_is_not_georeferenced(tmp_path):
    p = make_las(tmp_path / "a.las", x0=0, y0=0, z0=0, offset=(0, 0, 0), epsg=25832)
    assert run_tool(p, tmp_path / "o") == 0
    assert not (tmp_path / "o" / "a_convex_hull_wgs84.GeoJSON").exists()
    log = open(tmp_path / "o" / "a.log.jsonl").read()
    assert "not usable" in log and "area of use" in log
