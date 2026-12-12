"""Regression tests for the fourth Codex review of the --source-crs work (12 Dec 2026)."""
import json
import os
import struct

import laspy
import numpy as np
import pyproj

from conftest import geokeys, make_las, run_tool


def pts(path):
    b = laspy.read(str(path))
    return np.asarray(b.x), np.asarray(b.y), np.asarray(b.z), b.header.parse_crs()


def ud_keys(cm, geog=4269, vertical=None):
    keys = [(1024, 0, 1, 1), (2048, 0, 1, geog), (3072, 0, 1, 32767), (3075, 0, 1, 1), (3076, 0, 1, 9001),
            (3080, 34736, 1, 0), (3081, 34736, 1, 1), (3082, 34736, 1, 2), (3083, 34736, 1, 3), (3092, 34736, 1, 4)]
    if vertical:
        keys.append((4096, 0, 1, vertical))
    return (laspy.VLR("LASF_Projection", 34735, "", geokeys(*keys)),
            laspy.VLR("LASF_Projection", 34736, "", struct.pack("<5d", cm, 0.0, 500000.0, 0.0, 0.9996)))


def test_user_defined_geokeys_keep_their_height_system(tmp_path, capsys):
    tm = pyproj.CRS("+proj=tmerc +lat_0=0 +lon_0=-75.1 +k=0.9996 +x_0=500000 +y_0=0 +datum=NAD83 +units=m +type=crs")
    p = make_las(tmp_path / "a.las", pf=6, version="1.4", wkt=tm.to_wkt("WKT1_GDAL"), vlrs=ud_keys(-75.0, vertical=6360),
                 x0=486300, y0=4422200, z0=100, extent=50)
    out = tmp_path / "o"
    # the GeoKeys say NAD83 / UTM 18N + NAVD88 ft; choosing them with their height labels, no reprojection
    assert run_tool(p, out, "--source-crs", "EPSG:26918+6360") == 0
    a, (x, y, z, crs) = laspy.read(p), pts(out / "a.laz")
    np.testing.assert_allclose(x, np.asarray(a.x), rtol=0, atol=0.0015)
    assert crs.sub_crs_list[1].to_epsg() in (6360, 5703)
    # another height datum stops
    assert run_tool(p, tmp_path / "o2", "--source-crs", "EPSG:26918+3855") == 1


def test_relabel_keeps_no_depth_from_the_wkt(tmp_path, capsys):
    p = make_las(tmp_path / "a.las", pf=6, version="1.4", wkt=pyproj.CRS("EPSG:26918+6358").to_wkt("WKT1_GDAL"),
                 vlrs=(laspy.VLR("LASF_Projection", 34735, "", geokeys((1024, 0, 1, 1), (3072, 0, 1, 32618))),),
                 x0=486300, y0=4422200, z0=100, extent=50)
    assert run_tool(p, tmp_path / "o", "--source-crs", "32618") == 1
    assert "depth" in capsys.readouterr().err


def test_relabel_to_3d_geographic_against_a_wkt_height_stops_cleanly(tmp_path, capsys):
    p = make_las(tmp_path / "a.las", pf=6, version="1.4", wkt=pyproj.CRS("EPSG:4269+5703").to_wkt("WKT1_GDAL"),
                 vlrs=(laspy.VLR("LASF_Projection", 34735, "", geokeys((1024, 0, 1, 2), (2048, 0, 1, 4979))),),
                 x0=-75.0, y0=40.0, z0=100, extent=0.001, scale=(1e-7, 1e-7, 0.001), offset=(0, 0, 0))
    out = tmp_path / "o"
    assert run_tool(p, out, "--source-crs", "4979") == 1
    assert os.listdir(out) == []


def test_antimeridian_file_crs_is_kept_and_reprojected(tmp_path):
    p = make_las(tmp_path / "a.las", epsg=4326, x0=-179.0, y0=66.3, z0=10, extent=0.001,
                 scale=(1e-7, 1e-7, 0.001), offset=(0, 0, 0))
    out = tmp_path / "o"
    assert run_tool(p, out, "--source-crs", "32660") == 0
    d2 = tmp_path / "s2"
    os.makedirs(d2)
    os.replace(out / "a.laz", d2 / "b.laz")
    out2 = tmp_path / "o2"
    assert run_tool(d2 / "b.laz", out2, "--source-crs", "32601") == 0
    x, y, z, crs = pts(out2 / "b.laz")
    lon, lat = pyproj.Transformer.from_crs(crs, 4326, always_xy=True).transform(float(np.mean(x)), float(np.mean(y)))
    assert abs(lon - (-178.9995)) < 0.01  # not moved 6 degrees


def test_prime_meridian_ferro_picks_the_right_zone(tmp_path):
    p = make_las(tmp_path / "a.las", pf=6, version="1.4", wkt=pyproj.CRS(4805).to_wkt("WKT1_GDAL"),
                 x0=33.95267527, y0=44.93514279, z0=200, extent=0.001, scale=(1e-8, 1e-8, 0.001), offset=(33.0, 44.0, 0))
    out = tmp_path / "o"
    assert run_tool(p, out, "--source-crs", "4805") == 0
    assert json.load(open(out / "a.json"))["crs"]["epsg"] == 32633


def test_3d_feet_everywhere_stops(tmp_path, capsys):
    d = pyproj.CRS(2272).to_3d().to_json_dict()
    axes = d["coordinate_system"]["axis"]
    axes[2]["unit"] = axes[0]["unit"]
    w = pyproj.CRS(d).to_wkt()
    p = make_las(tmp_path / "a.las", pf=6, version="1.4", wkt=w, x0=2690000, y0=235000, z0=100, extent=100)
    assert run_tool(p, tmp_path / "o", "--source-crs", "26918") == 1
    assert "not supported" in capsys.readouterr().err


def test_meter_repair_with_other_parameters_stops(tmp_path, capsys):
    w = pyproj.CRS(32632).to_wkt("WKT1_GDAL").replace(
        'UNIT["degree",0.0174532925199433,AUTHORITY["EPSG","9122"]]', 'UNIT["Meter",1]').replace(
        'central_meridian",9', 'central_meridian",9.123')
    p = make_las(tmp_path / "a.las", epsg=None)
    assert run_tool(p, tmp_path / "o", "--source-crs", w) == 1
    assert "differs from EPSG:32632" in capsys.readouterr().err


def test_genuine_meter_repair_still_works(tmp_path):
    w = pyproj.CRS(32632).to_wkt("WKT1_GDAL").replace(
        'UNIT["degree",0.0174532925199433,AUTHORITY["EPSG","9122"]]', 'UNIT["Meter",1]')
    p = make_las(tmp_path / "a.las", epsg=None)
    out = tmp_path / "o"
    assert run_tool(p, out, "--source-crs", w) == 0
    assert json.load(open(out / "a.json"))["crs"]["epsg"] == 32632


def test_3d_epsg_crs_9895_is_accepted(tmp_path):
    e, n = pyproj.Transformer.from_crs(4326, 2169, always_xy=True).transform(6.13, 49.61)
    p = make_las(tmp_path / "a.las", epsg=None, x0=e, y0=n, z0=300)
    assert run_tool(p, tmp_path / "o", "--source-crs", "9895") == 0


def test_compound_with_a_temporal_part_stops(tmp_path):
    w = ('COMPOUNDCRS["x",' + pyproj.CRS(32632).to_wkt("WKT2_2019").split("\n", 1)[0][:0]
         + pyproj.CRS(32632).to_wkt("WKT2_2019") + ',TIMECRS["t",TDATUM["Gregorian calendar"],'
         'CS[TemporalDateTime,1],AXIS["time (T)",future]]]')
    try:
        pyproj.CRS(w)
    except Exception:
        return  # this PROJ cannot build it; nothing to test
    p = make_las(tmp_path / "a.las", epsg=None)
    assert run_tool(p, tmp_path / "o", "--source-crs", w) == 1


def test_failure_at_the_final_laz_replace_keeps_the_previous_result(tmp_path, monkeypatch):
    p = make_las(tmp_path / "a.las", epsg=25832)
    out = tmp_path / "o"
    assert run_tool(p, out) == 0
    before = {n: open(out / n, "rb").read() for n in os.listdir(out)}
    import pc_standard.single as single
    real = os.replace

    def fail_laz(a, b):
        if str(b).endswith("a.laz"):
            raise OSError(28, "No space left on device")
        return real(a, b)
    monkeypatch.setattr(single.os, "replace", fail_laz)
    try:
        run_tool(p, out, "--source-crs", "3857")
    except OSError:
        pass
    monkeypatch.setattr(single.os, "replace", real)
    assert {n: open(out / n, "rb").read() for n in os.listdir(out)} == before


def test_a_foreign_file_at_the_old_pid_temp_name_is_untouched(tmp_path):
    p = make_las(tmp_path / "a.las", epsg=25832)
    out = tmp_path / "o"
    out.mkdir()
    foreign = out / f".a.laz.{os.getpid()}.tmp"
    foreign.write_text("not mine")
    assert run_tool(p, out) == 0
    assert foreign.read_text() == "not mine"
