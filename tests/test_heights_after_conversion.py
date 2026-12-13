"""A height system survives the conversion to UTM (Kilian, 10 Dec 2026)."""
import glob
import json

import laspy
import numpy as np
from pyproj import CRS

from conftest import make_las, run_tool


def _out(out):
    meta = json.load(open(glob.glob(str(out / "*.json"))[0]))
    las = laspy.read(glob.glob(str(out / "*.laz"))[0])
    return meta, las


def test_degrees_with_a_height_system_keep_it(tmp_path):
    # WGS 84 + EGM2008 height (EPSG:9518) in degrees, near Freiburg; heights 250 to 260 m.
    p = make_las(tmp_path / "in.las", pf=1, version="1.2", x0=7.85, y0=48.0, z0=250.0, extent=0.0005,
                 scale=(1e-7, 1e-7, 0.001), offset=(7.0, 48.0, 0.0), epsg=None,
                 wkt=CRS.from_epsg(9518).to_wkt("WKT1_GDAL"))
    out = tmp_path / "o"
    assert run_tool(p, out) == 0
    meta, las = _out(out)
    crs = las.header.parse_crs()
    assert crs.is_compound
    assert crs.sub_crs_list[0].to_epsg() == 32632
    assert "EGM2008" in crs.sub_crs_list[1].name
    assert 249.9 < float(np.min(las.z)) and float(np.max(las.z)) < 270.1   # heights unchanged
    assert "heights kept in EGM2008 height" in json.dumps(meta)


def test_feet_with_a_feet_height_system_become_metres(tmp_path):
    # NAD83(2011) / Colorado North (ftUS) + NAVD88 height (ftUS): EPSG:6430 + 6360.
    crs = CRS.from_user_input("EPSG:6430+6360")
    p = make_las(tmp_path / "in.las", pf=1, version="1.2", x0=3_100_000.0, y0=1_700_000.0, z0=5_000.0,
                 extent=300.0, scale=(0.01, 0.01, 0.01), offset=None, epsg=None,
                 wkt=crs.to_wkt("WKT1_GDAL"))
    out = tmp_path / "o"
    assert run_tool(p, out) == 0
    meta, las = _out(out)
    out_crs = las.header.parse_crs()
    assert out_crs.is_compound
    vertical = out_crs.sub_crs_list[1]
    assert vertical.axis_info[0].unit_name == "metre"
    assert "NAVD88" in vertical.name
    z = np.asarray(las.z)
    assert abs(float(np.min(z)) - 5_000.0 * 0.3048006096) < 1.0     # US survey feet -> metres


def test_earth_centred_heights_are_named_ellipsoidal(tmp_path):
    p = make_las(tmp_path / "in.las", pf=1, version="1.2", x0=4_156_000.0, y0=671_000.0, z0=4_774_000.0,
                 extent=30.0, scale=(0.001, 0.001, 0.001), offset=None, epsg=None,
                 wkt=CRS.from_epsg(4978).to_wkt("WKT1_GDAL"))
    out = tmp_path / "o"
    assert run_tool(p, out) == 0
    meta, _ = _out(out)
    assert "heights are ellipsoidal" in json.dumps(meta)


def _utm32_dhhn2016(tmp_path):
    # ETRS89 / UTM 32N + DHHN2016 height, as the file states it.
    wkt = CRS("EPSG:25832+7837").to_wkt("WKT1_GDAL")
    return make_las(tmp_path / "in.las", epsg=None, wkt=wkt)


def test_a_horizontal_source_crs_keeps_the_files_height_system(tmp_path):
    out = tmp_path / "o"
    assert run_tool(_utm32_dhhn2016(tmp_path), out, "--source-crs", "25832") == 0
    meta, las = _out(out)
    crs = las.header.parse_crs()
    assert crs.is_compound and crs.sub_crs_list[0].to_epsg() == 25832
    assert "DHHN2016" in crs.sub_crs_list[1].name
    assert meta["crs"]["source"] == "source_crs"


def test_a_compound_source_crs_of_another_height_datum_stops(tmp_path, capsys):
    # 12 Dec 2026 (Codex review): relabelling DHHN2016 heights as DHHN92 changed their meaning
    # silently; converting needs a geoid model the tool does not apply, so the run stops.
    out = tmp_path / "o"
    assert run_tool(_utm32_dhhn2016(tmp_path), out, "--source-crs", "EPSG:25832+5783") == 1
    assert "needs a geoid model" in capsys.readouterr().err
