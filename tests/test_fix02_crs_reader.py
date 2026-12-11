"""Fix 2 (3DT-2668, 3DT-1946, 3DT-1297, 3DT-2612): CRS reader order and repairs."""
import json
import os
import struct

import laspy
import laspy.vlrs.vlrlist
import pyproj
import pytest

from conftest import geokeys, make_las, run_tool
from pc_standard import crsread, geo
from pc_standard.lasio import read_header

geo._pyproj()


def wkt1(code):
    return pyproj.CRS.from_epsg(code).to_wkt("WKT1_GDAL")


def read(p):
    return crsread.read_crs(read_header(p))


def test_wkt_bit_unset_is_read(tmp_path):
    p = make_las(tmp_path / "a.las", wkt=wkt1(31983), wkt_bit=False, x0=330000, y0=7390000,
                 vlrs=[laspy.VLR("LASF_Projection", 34735, "", geokeys((1024, 0, 1, 1), (3072, 0, 1, 32767)))], epsg=None)
    i = read(p)
    assert (i.source, i.epsg) == ("file_wkt", 31983)
    assert any("bit is not set" in r for r in i.repairs)


def test_wkt_in_evlr(tmp_path):
    h = laspy.LasHeader(point_format=6, version="1.4")
    las = laspy.LasData(h)
    las.x = [413000.0, 413001.0]
    las.y = [5318000.0, 5318001.0]
    las.z = [1.0, 2.0]
    las.header.global_encoding.wkt = True
    las.evlrs = laspy.vlrs.vlrlist.VLRList([laspy.VLR("LASF_Projection", 2112, "", wkt1(25832).encode() + b"\0")])
    las.write(str(tmp_path / "e.las"))
    i = read(tmp_path / "e.las")
    assert (i.source, i.epsg) == ("file_wkt", 25832)


def test_empty_wkt_falls_back_to_geokeys(tmp_path):
    p = make_las(tmp_path / "a.las", pf=6, version="1.4", epsg=28356,
                 vlrs=[laspy.VLR("LASF_Projection", 2112, "", b"")])
    with open(p, "r+b") as f:  # set the WKT bit
        f.seek(6)
        f.write(struct.pack("<H", 0x10 | 1))
    i = read(p)
    assert (i.source, i.epsg) == ("file_geokeys", 28356)


def test_geographic_geokey_2048(tmp_path):
    p = make_las(tmp_path / "a.las", epsg=None, x0=7.85, y0=47.99, extent=0.001, scale=(1e-7, 1e-7, 0.001),
                 offset=(7, 47, 0), vlrs=[laspy.VLR("LASF_Projection", 34735, "",
                                                     geokeys((1024, 0, 1, 2), (2048, 0, 1, 4326)))])
    i = read(p)
    assert (i.epsg, i.kind) == (4326, "geographic")


def test_user_defined_geokeys_identified(tmp_path):
    keys = geokeys((1024, 0, 1, 1), (2048, 0, 1, 4326), (3072, 0, 1, 32767), (3075, 0, 1, 1), (3076, 0, 1, 9001),
                   (3080, 34736, 1, 0), (3081, 34736, 1, 1), (3082, 34736, 1, 2), (3083, 34736, 1, 3),
                   (3092, 34736, 1, 4))
    p = make_las(tmp_path / "a.las", epsg=None, x0=508843, y0=2782974, vlrs=[
        laspy.VLR("LASF_Projection", 34735, "", keys),
        laspy.VLR("LASF_Projection", 34736, "", struct.pack("<5d", -81.0, 0.0, 500000.0, 0.0, 0.9996))])
    i = read(p)
    assert (i.source, i.epsg) == ("file_geokeys", 32617)


def test_citation_only(tmp_path):
    keys = geokeys((1024, 0, 1, 1), (1026, 34737, 22, 0), (3072, 0, 1, 32767))
    p = make_las(tmp_path / "a.las", epsg=None, vlrs=[
        laspy.VLR("LASF_Projection", 34735, "", keys),
        laspy.VLR("LASF_Projection", 34737, "", b"ETRS89 / UTM zone 32N|\0")])
    i = read(p)
    assert (i.source, i.epsg) == ("file_citation", 25832)


def test_meter_angle_unit_repair(tmp_path):
    w = wkt1(32630).replace('UNIT["degree",0.0174532925199433,AUTHORITY["EPSG","9122"]]', 'UNIT["Meter",1]')
    assert 'UNIT["Meter",1]' in w
    p = make_las(tmp_path / "a.las", wkt=w)
    i = read(p)
    assert i.epsg == 32630 and any("Meter" in r for r in i.repairs)


def test_towgs84_bound_crs_repair(tmp_path):
    w = pyproj.CRS.from_epsg(25832).to_wkt("WKT1_GDAL").replace(
        'SPHEROID["GRS 1980",6378137,298.257222101,AUTHORITY["EPSG","7019"]]',
        'SPHEROID["GRS 1980",6378137,298.257222101,AUTHORITY["EPSG","7019"]],TOWGS84[0,0,0,0,0,0,0]')
    assert "TOWGS84" in w
    i = read(make_las(tmp_path / "a.las", wkt=w))
    assert i.epsg == 25832 and any("TOWGS84" in r for r in i.repairs)


def test_compound_uses_horizontal(tmp_path):
    w = pyproj.CRS.from_user_input("EPSG:25832+7837").to_wkt("WKT1_GDAL")
    i = read(make_las(tmp_path / "a.las", wkt=w, wkt_bit=False))
    assert i.crs.is_compound and i.horizontal.to_epsg() == 25832 and i.epsg == 25832


def test_no_crs(tmp_path):
    assert read(make_las(tmp_path / "a.las", epsg=None)) is None


def test_end_to_end_1368_pattern_keeps_coordinates(tmp_path):
    p = make_las(tmp_path / "a.las", wkt=wkt1(31983), wkt_bit=False, x0=330000, y0=7390000, epsg=None)
    out = tmp_path / "o"
    assert run_tool(p, out) == 0
    meta = json.load(open(out / "a.json"))
    assert "EPSG:31983" in meta["after_standardization"]["crs"]
    assert meta["after_standardization"]["bbox"] == meta["before_standardization"]["bbox"]
    assert os.path.exists(out / "a_convex_hull_wgs84.GeoJSON")
    assert not os.path.exists(out / "a_convex_hull_local.GeoJSON")


def test_user_defined_wgs84_ellipsoid_tie_broken_by_area_of_use(tmp_path):
    # RIEGL (package B 1214): user-defined geographic CRS given only by the WGS 84 ellipsoid; EPSG 3449 (JAD2001)
    # and 32617 (WGS 84) match equally well, the data lie in Florida
    keys = geokeys((1024, 0, 1, 1), (2048, 0, 1, 32767), (2057, 34736, 1, 0), (2059, 34736, 1, 1),
                   (3072, 0, 1, 32767), (3075, 0, 1, 1), (3076, 0, 1, 9001), (3080, 34736, 1, 4),
                   (3081, 34736, 1, 3), (3082, 34736, 1, 5), (3083, 34736, 1, 6), (3092, 34736, 1, 7))
    p = make_las(tmp_path / "a.las", epsg=None, x0=508843, y0=2782974, vlrs=[
        laspy.VLR("LASF_Projection", 34735, "", keys),
        laspy.VLR("LASF_Projection", 34736, "", struct.pack("<8d", 6378137.0, 298.257223563, 0, 0, -81.0,
                                                             500000.0, 0.0, 0.9996))])
    i = read(p)
    assert i.epsg == 32617 and any("chose EPSG:32617" in r for r in i.repairs)
