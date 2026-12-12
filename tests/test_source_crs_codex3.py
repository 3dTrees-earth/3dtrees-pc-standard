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
    assert run_tool(p, out, "--target-crs", "32660") == 0
    d2 = tmp_path / "s2"
    os.makedirs(d2)
    os.replace(out / "a.laz", d2 / "b.laz")
    out2 = tmp_path / "o2"
    assert run_tool(d2 / "b.laz", out2, "--target-crs", "32601") == 0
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
    assert run_tool(p, tmp_path / "o", "--target-crs", "26918") == 1
    assert "not supported" in capsys.readouterr().err


def test_meter_repair_with_other_parameters_stops(tmp_path, capsys):
    w = pyproj.CRS(32632).to_wkt("WKT1_GDAL").replace(
        'UNIT["degree",0.0174532925199433,AUTHORITY["EPSG","9122"]]', 'UNIT["Meter",1]').replace(
        'central_meridian",9', 'central_meridian",9.123')
    p = make_las(tmp_path / "a.las", epsg=None)
    assert run_tool(p, tmp_path / "o", "--source-crs", w) == 1
    assert "is not the same CRS as EPSG:32632" in capsys.readouterr().err


def test_genuine_meter_repair_still_works(tmp_path):
    w = pyproj.CRS(32632).to_wkt("WKT1_GDAL").replace(
        'UNIT["degree",0.0174532925199433,AUTHORITY["EPSG","9122"]]', 'UNIT["Meter",1]')
    p = make_las(tmp_path / "a.las", epsg=None)
    out = tmp_path / "o"
    assert run_tool(p, out, "--source-crs", w) == 0
    assert json.load(open(out / "a.json"))["crs"]["epsg"] == 32632


def test_3d_epsg_crs_9895_stops_cleanly(tmp_path, capsys):
    # review 5: reprojecting into 9895 would need a 3D (ellipsoidal) transformation of Z
    e, n = pyproj.Transformer.from_crs(4326, 2169, always_xy=True).transform(6.13, 49.61)
    p = make_las(tmp_path / "a.las", epsg=None, x0=e, y0=n, z0=300)
    assert run_tool(p, tmp_path / "o", "--source-crs", "9895") == 1
    assert "3D projected CRS" in capsys.readouterr().err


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


# review 5 ------------------------------------------------------------------------------------
def test_geokeys_only_user_defined_keeps_its_height(tmp_path, capsys):
    p = make_las(tmp_path / "a.las", epsg=None, vlrs=ud_keys(-75.0, vertical=6360), x0=486300, y0=4422200, z0=100,
                 extent=50)
    out = tmp_path / "o"
    assert run_tool(p, out, "--source-crs", "32618") == 0
    a, (x, y, z, crs) = laspy.read(p), pts(out / "a.laz")
    # metric output: NAVD88 in metres, Z converted
    assert crs.is_compound and crs.sub_crs_list[1].to_epsg() == 5703
    np.testing.assert_allclose(z, np.asarray(a.z) * 0.3048006096, rtol=0, atol=0.002)
    assert run_tool(p, tmp_path / "o2", "--source-crs", "EPSG:26918+3855") == 1


def test_geokeys_only_user_defined_depth_stops(tmp_path):
    p = make_las(tmp_path / "a.las", epsg=None, vlrs=ud_keys(-75.0, vertical=6358), x0=486300, y0=4422200, z0=100,
                 extent=50)
    assert run_tool(p, tmp_path / "o", "--source-crs", "32618") == 1


def test_citation_epsg_code_read_directly():
    from pc_standard.crsread import GeoKeys, _from_citation  # noqa: F401
    import pc_standard.crsread as cr

    class G:
        ascii = "EPSG:4979|"

        def value(self, key):
            return None
    assert cr._from_citation(G(), explicit=True)[0] == 4979

    class G2(G):
        ascii = "WGS 84|EPSG: 4979|"
    assert cr._from_citation(G2(), explicit=True)[0] == 4979


def _ud_keys_units(linear=9001, angular=None, vertical=None):
    keys = [(1024, 0, 1, 1), (2048, 0, 1, 4269), (3072, 0, 1, 32767), (3075, 0, 1, 1), (3076, 0, 1, linear),
            (3080, 34736, 1, 0), (3081, 34736, 1, 1), (3082, 34736, 1, 2), (3083, 34736, 1, 3), (3092, 34736, 1, 4)]
    if angular:
        keys.append((2054, 0, 1, angular))
    if vertical:
        keys.append((4096, 0, 1, vertical))
    return (laspy.VLR("LASF_Projection", 34735, "", geokeys(*keys)),
            laspy.VLR("LASF_Projection", 34736, "", struct.pack("<5d", -75.0, 0.0, 500000.0, 0.0, 0.9996)))


def test_geokeys_unit_codes_km_grads_and_user_defined_height_stop(tmp_path):
    for i, kw in enumerate(({"linear": 9036}, {"angular": 9105}, {"vertical": 32767}, {"vertical": 50000})):
        p = make_las(tmp_path / f"a{i}.las", epsg=None, vlrs=_ud_keys_units(**kw), x0=486300, y0=4422200)
        assert run_tool(p, tmp_path / f"o{i}", "--source-crs", "32618") == 1, kw


def test_meter_repair_bypasses_stop(tmp_path):
    base = pyproj.CRS(32632).to_wkt("WKT1_GDAL").replace(
        'UNIT["degree",0.0174532925199433,AUTHORITY["EPSG","9122"]]', 'UNIT["Meter",1]')
    variants = [base.replace("GEOGCS[", "geogcs[").replace('central_meridian",9', 'central_meridian",9.123'),
                base.replace('PRIMEM["Greenwich",0', 'PRIMEM["Greenwich",1')]
    for i, w in enumerate(variants):
        p = make_las(tmp_path / f"a{i}.las", epsg=None)
        assert run_tool(p, tmp_path / f"o{i}", "--source-crs", w) == 1


def test_persistent_cleanup_failure_still_restores(tmp_path, monkeypatch):
    p = make_las(tmp_path / "a.las", epsg=25832)
    out = tmp_path / "o"
    assert run_tool(p, out) == 0
    before = {n: open(out / n, "rb").read() for n in os.listdir(out) if n != "a.log.jsonl"}
    import pc_standard.single as single
    real_replace, real_remove = os.replace, os.remove

    def fail_laz(a, b):
        if str(b).endswith("a.laz") and ".staging." in str(a):
            raise OSError(28, "No space left on device")
        return real_replace(a, b)

    def stuck_log(p_):
        if str(p_).endswith("a.log.jsonl"):
            raise PermissionError("busy")
        return real_remove(p_)
    monkeypatch.setattr(single.os, "replace", fail_laz)
    monkeypatch.setattr(single.os, "remove", stuck_log)
    try:
        run_tool(p, out, "--source-crs", "3857")
    except OSError:
        pass
    monkeypatch.undo()
    after = {n: open(out / n, "rb").read() for n in os.listdir(out) if n != "a.log.jsonl" and os.path.isfile(out / n)}
    assert after == before


RIEGL_543 = 'COMPD_CS["WGS84 / UTM zone 30N",PROJCS["WGS84 / UTM zone 30N",GEOGCS["WGS84 / UTM zone 30N",DATUM["WGS84",SPHEROID["WGS84",6378137.000,298.257223563,AUTHORITY["EPSG","7030"]],AUTHORITY["EPSG","6326"]],PRIMEM["Greenwich",0.0000000000000000,AUTHORITY["EPSG","8901"]],UNIT["Meter",1.00000000000000000000,AUTHORITY["EPSG","9001"]],AUTHORITY["EPSG","32630"]],PROJECTION["Transverse_Mercator",AUTHORITY["EPSG","9807"]],PARAMETER["latitude_of_origin",0.0000000000000000],PARAMETER["central_meridian",-3.0000000000000000],PARAMETER["scale_factor",0.9996000000000000],PARAMETER["false_easting",500000.000],PARAMETER["false_northing",0.000],UNIT["Meter",1.00000000000000000000,AUTHORITY["EPSG","9001"]],AXIS["Easting",EAST],AXIS["Northing",NORTH],AUTHORITY["EPSG","32630"]],VERT_CS["Ellipsoidal Heights",VERT_DATUM["Ellipsoidal Heights",2002],UNIT["Meter",1.00000000000000000000,AUTHORITY["EPSG","9001"]],AXIS["Height",UP]],AUTHORITY["EPSG","32630"]]'


def test_real_riegl_meter_wkt_passes_the_check(tmp_path):
    # dataset 543 (ICOS ES-LMa): odd names, "Meter" angle unit, ellipsoidal VERT_CS; must stay accepted
    p = make_las(tmp_path / "a.las", pf=6, version="1.4", wkt=RIEGL_543, x0=263000, y0=4424700, z0=310)
    out = tmp_path / "o"
    assert run_tool(p, out, "--source-crs", "32630") == 0
    assert json.load(open(out / "a.json"))["crs"]["epsg"] == 32630


# review 6: without --source-crs nothing changes ---------------------------------------------
def test_no_flag_citation_lookup_unchanged():
    import pc_standard.crsread as cr

    class G:
        ascii = "EPSG:2163|"

        def value(self, key):
            return None
    explicit = cr._from_citation(G(), explicit=True)
    assert explicit is not None and explicit[0] == 2163
    plain = cr._from_citation(G())
    assert plain is None or plain[0] in cr._epsg_names().values()  # 1.3.0 lookup


def test_no_flag_collection_unchanged_for_a_custom_wkt(tmp_path):
    tm9 = pyproj.CRS("+proj=tmerc +lat_0=0 +lon_0=9.123 +k=0.9996 +x_0=500000 +y_0=0 +datum=WGS84 +units=m +type=crs")
    d = tmp_path / "tiles"
    d.mkdir()
    make_las(d / "a.las", pf=6, version="1.4", wkt=tm9.to_wkt("WKT1_GDAL"))
    assert run_tool(d, tmp_path / "c", method="collection") == 0
    c = json.load(open(tmp_path / "c" / "collection_summary.json"))["collection"]
    assert abs(c["centroid"]["longitude"] - 7.8336) < 0.001  # 1.3.0 reads the near-match EPSG:32632


def test_restore_keeps_the_backup_when_a_copy_cannot_go_back(tmp_path, monkeypatch):
    p = make_las(tmp_path / "a.las", epsg=4326, x0=16.3, y0=48.2, z0=300, extent=0.001,
                 scale=(1e-7, 1e-7, 0.001), offset=(0, 0, 0))
    out = tmp_path / "o"
    assert run_tool(p, out) == 0
    old_json = open(out / "a.json", "rb").read()
    with open(p, "r+b") as f:
        f.seek(179)
        f.write(struct.pack("<6d", 7.86, 7.85, 48.01, 48.0, 310.0, 300.0))
    import pc_standard.single as single
    real = os.replace

    def flaky(a, b):
        if ".previous." in str(a) and str(b).endswith("a.json"):
            raise OSError(5, "EIO")
        return real(a, b)
    monkeypatch.setattr(single.os, "replace", flaky)
    assert run_tool(p, out, "--target-crs", "32632") == 1
    monkeypatch.undo()
    kept = [q for q in out.iterdir() if q.name.startswith(".a.previous.")]
    assert kept and open(kept[0] / "a.json", "rb").read() == old_json  # not deleted


def _wkt_keys(tmp_path, name, wkt, keys, **kw):
    vlr = laspy.VLR("LASF_Projection", 34735, "", geokeys((1024, 0, 1, 1), *keys))
    return make_las(tmp_path / name, pf=6, version="1.4", wkt=wkt, vlrs=(vlr,), x0=486300, y0=4422200, z0=100,
                    extent=50, **kw)


def test_geokeys_height_next_to_a_wkt_without_height(tmp_path):
    w = pyproj.CRS(26918).to_wkt("WKT1_GDAL")
    p = _wkt_keys(tmp_path, "a.las", w, [(3072, 0, 1, 26918), (4096, 0, 1, 6360)])
    out = tmp_path / "o"
    assert run_tool(p, out, "--source-crs", "32618") == 0
    a, (x, y, z, crs) = laspy.read(p), pts(out / "a.laz")
    assert crs.is_compound and crs.sub_crs_list[1].to_epsg() == 5703
    np.testing.assert_allclose(z, np.asarray(a.z) * 0.3048006096, rtol=0, atol=0.002)


def test_geokeys_depth_taken_on_relabel_stops(tmp_path):
    w = pyproj.CRS(32618).to_wkt("WKT1_GDAL")
    p = _wkt_keys(tmp_path, "a.las", w, [(3072, 0, 1, 26918), (4096, 0, 1, 6358)])
    assert run_tool(p, tmp_path / "o", "--source-crs", "26918") == 1


def test_geokeys_unit_codes_must_match(tmp_path):
    w = pyproj.CRS(26918).to_wkt("WKT1_GDAL")
    for i, keys in enumerate(([(3072, 0, 1, 26918), (4099, 0, 1, 9003)],
                              [(3072, 0, 1, 26918), (4096, 0, 1, 5703), (4099, 0, 1, 9003)],
                              [(3072, 0, 1, 26918), (4096, 0, 1, 6360), (4099, 0, 1, 9001)],
                              [(3072, 0, 1, 26918), (4096, 0, 1, 4326)],
                              [(3072, 0, 1, 26918), (3076, 0, 1, 9003)])):
        p = _wkt_keys(tmp_path, f"a{i}.las", w, keys)
        assert run_tool(p, tmp_path / f"o{i}", "--source-crs", "32618") == 1, keys


def test_geokeys_checks_also_in_collection_with_a_source_crs(tmp_path):
    d = tmp_path / "tiles"
    d.mkdir()
    make_las(d / "a.las", epsg=None, vlrs=_ud_keys_units(linear=9036), x0=486300, y0=4422200)
    assert run_tool(d, tmp_path / "c", "--source-crs", "26918", method="collection") == 1


def test_riegl_meter_variants_with_other_axes_stop(tmp_path):
    variants = [RIEGL_543.replace('AXIS["Easting",EAST]', 'AXIS["Easting",WEST]'),
                RIEGL_543.replace('AXIS["Height",UP]', 'AXIS["Height",DOWN]')]
    for i, w in enumerate(variants):
        p = make_las(tmp_path / f"a{i}.las", pf=6, version="1.4", wkt=w, x0=263000, y0=4424700, z0=310)
        assert run_tool(p, tmp_path / f"o{i}", "--target-crs", "32630") == 1, i


def test_metre_height_unit_without_height_system_is_fine(tmp_path):
    # SYSSIFOSS 4630-4665 / LAStools: 4099 = 9001 without 4096
    w = pyproj.CRS(26918).to_wkt("WKT1_GDAL")
    p = _wkt_keys(tmp_path, "a.las", w, [(3072, 0, 1, 26918), (4099, 0, 1, 9001)])
    assert run_tool(p, tmp_path / "o", "--source-crs", "26918") == 0


# review 7 ------------------------------------------------------------------------------------
def test_lookup_error_at_start_stops_without_touching_outputs(tmp_path, monkeypatch):
    p = make_las(tmp_path / "a.las", epsg=25832)
    out = tmp_path / "o"
    assert run_tool(p, out) == 0
    before = {n: open(out / n, "rb").read() for n in os.listdir(out)}
    import pc_standard.single as single
    real = os.lstat
    hit = {"n": 0}

    def flaky(path, *a, **k):
        if str(path).endswith("a.json") and hit["n"] == 0:
            hit["n"] += 1
            raise OSError(5, "EIO")
        return real(path, *a, **k)
    monkeypatch.setattr(single.os, "lstat", flaky)
    try:
        run_tool(p, out, "--source-crs", "3857")
    except OSError:
        pass
    monkeypatch.undo()
    assert {n: open(out / n, "rb").read() for n in os.listdir(out)} == before


def test_in_place_input_is_never_removed(tmp_path):
    out = tmp_path / "o"
    out.mkdir()
    p = make_las(out / "a.las", epsg=4326, x0=16.3, y0=48.2, z0=300, extent=0.001,
                 scale=(1e-7, 1e-7, 0.001), offset=(0, 0, 0))
    import shutil
    lz = out / "a.laz"
    assert run_tool(p, tmp_path / "first") == 0
    shutil.copy(tmp_path / "first" / "a.laz", lz)
    with open(lz, "r+b") as f:  # stale header in the in-place LAZ input
        f.seek(179)
        f.write(struct.pack("<6d", 7.86, 7.85, 48.01, 48.0, 310.0, 300.0))
    assert run_tool(lz, out, "--source-crs", "32632") == 1
    assert lz.exists()


def test_citation_only_with_a_space_is_read_with_a_source_crs(tmp_path):
    asc = b"EPSG: 4805|\0"
    keys = geokeys((1024, 0, 1, 2), (2048, 0, 1, 32767), (2049, 34737, len(asc), 0))
    vlrs = (laspy.VLR("LASF_Projection", 34735, "", keys), laspy.VLR("LASF_Projection", 34737, "", asc))
    p = make_las(tmp_path / "a.las", epsg=None, vlrs=vlrs, x0=33.95267527, y0=44.93514279, z0=200, extent=0.001,
                 scale=(1e-8, 1e-8, 0.001), offset=(33.0, 44.0, 0))
    out = tmp_path / "o"
    assert run_tool(p, out, "--target-crs", "32633") == 0
    assert json.load(open(out / "a.json"))["crs"]["epsg"] == 32633  # Ferro degrees -> 16.29 E


def test_feet_crs_with_metre_height_key_stops(tmp_path):
    keys = [(3072, 0, 1, 2272), (3076, 0, 1, 9003), (4099, 0, 1, 9001)]
    p = make_las(tmp_path / "a.las", epsg=None, x0=2690000, y0=235000, z0=100, extent=100,
                 vlrs=(laspy.VLR("LASF_Projection", 34735, "", geokeys((1024, 0, 1, 1), *keys)),))
    assert run_tool(p, tmp_path / "o", "--source-crs", "2272") == 1


def test_height_keys_without_horizontal_stop(tmp_path):
    keys = [(4096, 0, 1, 6360), (4099, 0, 1, 9003)]
    p = make_las(tmp_path / "a.las", epsg=None, x0=486300, y0=4422200,
                 vlrs=(laspy.VLR("LASF_Projection", 34735, "", geokeys((1024, 0, 1, 1), *keys)),))
    assert run_tool(p, tmp_path / "o", "--source-crs", "26918") == 1


def test_riegl_with_a_given_height_system_stops(tmp_path, capsys):
    p = make_las(tmp_path / "a.las", pf=6, version="1.4", wkt=RIEGL_543, x0=263000, y0=4424700, z0=310)
    assert run_tool(p, tmp_path / "o", "--source-crs", "EPSG:32630+3855") == 1
    assert "geoid model" in capsys.readouterr().err


def test_meter_wkt_with_a_datum_shift_stops(tmp_path, capsys):
    w = pyproj.CRS(5677).to_wkt("WKT1_GDAL").replace('AUTHORITY["EPSG","6314"]]', 'TOWGS84[100,200,300,0,0,0,0],AUTHORITY["EPSG","6314"]]', 1)
    w = w.replace('UNIT["degree",0.0174532925199433,AUTHORITY["EPSG","9122"]]', 'UNIT["Meter",1]', 1)
    e, n = pyproj.Transformer.from_crs(25832, 31467, always_xy=True).transform(413000, 5318000)
    p = make_las(tmp_path / "a.las", pf=6, version="1.4", wkt=w, x0=e, y0=n)
    assert run_tool(p, tmp_path / "o", "--target-crs", "25832") == 1
    assert "datum shift (TOWGS84)" in capsys.readouterr().err


# review 8 ------------------------------------------------------------------------------------
def test_metre_height_key_against_a_feet_height_system_stops(tmp_path, capsys):
    w = pyproj.CRS(26918).to_wkt("WKT1_GDAL")
    p = _wkt_keys(tmp_path, "a.las", w, [(3072, 0, 1, 26918), (4099, 0, 1, 9001)])
    assert run_tool(p, tmp_path / "o", "--target-crs", "EPSG:26918+6360") == 1
    assert "declares its heights in metres" in capsys.readouterr().err


def test_nad27_at_a_zone_boundary_keeps_the_130_zone(tmp_path):
    # no flag: Greenwich degree CRSs pick the UTM zone from the raw longitude, as in 1.3.0
    p = make_las(tmp_path / "a.las", pf=6, version="1.4", wkt=pyproj.CRS(4267).to_wkt("WKT1_GDAL"),
                 x0=-90.0000001, y0=40.0, z0=200, extent=0.00001, scale=(1e-8, 1e-8, 0.001), offset=(-91.0, 39.0, 0))
    out = tmp_path / "o"
    assert run_tool(p, out) == 0
    lon = -90.0000001 + 0.000005
    zone = int((lon + 180) // 6) % 60 + 1
    assert json.load(open(out / "a.json"))["crs"]["epsg"] == 26700 + zone


def test_raw_ecef_tiles_in_collection_with_a_source_crs_stop(tmp_path, capsys):
    X, Y, Z = pyproj.Transformer.from_crs(4979, 4978, always_xy=True).transform(7.85, 47.99, 300.0)
    d = tmp_path / "tiles"
    d.mkdir()
    make_las(d / "a.las", pf=6, version="1.4", wkt=pyproj.CRS.from_epsg(4978).to_wkt("WKT1_GDAL"), x0=X, y0=Y, z0=Z)
    assert run_tool(d, tmp_path / "c", "--source-crs", "4978", method="collection") == 1
    assert "Earth-centred tiles" in capsys.readouterr().err


def test_spaced_citation_still_gets_the_unit_checks(tmp_path):
    asc = b"EPSG: 2272|\0"
    keys = geokeys((1024, 0, 1, 1), (3072, 0, 1, 32767), (3073, 34737, len(asc), 0), (4099, 0, 1, 9001))
    vlrs = (laspy.VLR("LASF_Projection", 34735, "", keys), laspy.VLR("LASF_Projection", 34737, "", asc))
    p = make_las(tmp_path / "a.las", epsg=None, vlrs=vlrs, x0=2690000, y0=235000, z0=100, extent=100)
    assert run_tool(p, tmp_path / "o", "--source-crs", "2272") == 1


def test_unit_keys_without_a_horizontal_crs_stop(tmp_path):
    keys = [(3076, 0, 1, 9001), (4099, 0, 1, 9001)]
    p = make_las(tmp_path / "a.las", epsg=None, x0=2690000, y0=235000,
                 vlrs=(laspy.VLR("LASF_Projection", 34735, "", geokeys((1024, 0, 1, 1), *keys)),))
    assert run_tool(p, tmp_path / "o", "--source-crs", "2272") == 1


def test_meter_wkt_with_a_spaced_datum_shift_stops(tmp_path, capsys):
    w = pyproj.CRS(5677).to_wkt("WKT1_GDAL").replace('AUTHORITY["EPSG","6314"]]', 'TOWGS84 [100,200,300,0,0,0,0],AUTHORITY["EPSG","6314"]]', 1)
    w = w.replace('UNIT["degree",0.0174532925199433,AUTHORITY["EPSG","9122"]]', 'UNIT["Meter",1]', 1)
    e, n = pyproj.Transformer.from_crs(25832, 31467, always_xy=True).transform(413000, 5318000)
    p = make_las(tmp_path / "a.las", pf=6, version="1.4", wkt=w, x0=e, y0=n)
    assert run_tool(p, tmp_path / "o", "--target-crs", "25832") == 1
    assert "datum shift (TOWGS84)" in capsys.readouterr().err



# review 9 ------------------------------------------------------------------------------------
def test_tiles_with_and_without_reprojection_keep_one_height_unit(tmp_path):
    outs = []
    for name, crs in (("t1", "EPSG:26918+6360"), ("t2", "EPSG:32618+6360")):
        p = make_las(tmp_path / f"{name}.las", pf=6, version="1.4", wkt=pyproj.CRS(crs).to_wkt("WKT1_GDAL"),
                     x0=486300, y0=4422200, z0=100, extent=50)
        assert run_tool(p, tmp_path / name, "--source-crs", "26918") == 0
        outs.append(pts(tmp_path / name / f"{name}.laz"))
    # both tiles metric: NAVD88 in metres, same Z
    assert outs[0][3].sub_crs_list[1].to_epsg() == outs[1][3].sub_crs_list[1].to_epsg() == 5703
    assert abs(float(np.mean(outs[0][2])) - float(np.mean(outs[1][2]))) < 0.01
    assert abs(float(np.mean(outs[0][2])) - 105 * 0.3048006096) < 2


def test_no_flag_prime_meridian_zone_unchanged(tmp_path):
    p = make_las(tmp_path / "a.las", pf=6, version="1.4", wkt=pyproj.CRS(4809).to_wkt("WKT1_GDAL"),
                 x0=1.9, y0=50.5, z0=100, extent=0.0001, scale=(1e-8, 1e-8, 0.001), offset=(1.0, 50.0, 0))
    out = tmp_path / "o"
    assert run_tool(p, out) == 0
    assert json.load(open(out / "a.json"))["crs"]["epsg"] == 32631  # 1.3.0 zone from the raw longitude


def test_stale_horizontal_with_declared_metre_heights_stops(tmp_path):
    keys = [(3072, 0, 1, 26918), (4099, 0, 1, 9001)]
    p = make_las(tmp_path / "a.las", epsg=None, x0=2690000, y0=235000, z0=100, extent=100,
                 vlrs=(laspy.VLR("LASF_Projection", 34735, "", geokeys((1024, 0, 1, 1), *keys)),))
    assert run_tool(p, tmp_path / "o", "--source-crs", "2272") == 1


def test_meter_wkt_with_a_parenthesised_datum_shift_stops(tmp_path, capsys):
    w = pyproj.CRS(5677).to_wkt("WKT1_GDAL").replace('AUTHORITY["EPSG","6314"]]', 'TOWGS84(100,200,300,0,0,0,0),AUTHORITY["EPSG","6314"]]', 1)
    w = w.replace('UNIT["degree",0.0174532925199433,AUTHORITY["EPSG","9122"]]', 'UNIT["Meter",1]', 1)
    e, n = pyproj.Transformer.from_crs(25832, 31467, always_xy=True).transform(413000, 5318000)
    p = make_las(tmp_path / "a.las", pf=6, version="1.4", wkt=w, x0=e, y0=n)
    assert run_tool(p, tmp_path / "o", "--target-crs", "25832") == 1
    assert "datum shift (TOWGS84)" in capsys.readouterr().err


def test_every_output_with_a_source_crs_has_metric_heights(tmp_path):
    # relabel to the GeoKeys' feet height system: Z still ends in metres of the same datum
    w = pyproj.CRS("EPSG:26918+5703").to_wkt("WKT1_GDAL")
    p = _wkt_keys(tmp_path, "a.las", w, [(3072, 0, 1, 26918), (4096, 0, 1, 6360)])
    out = tmp_path / "o"
    assert run_tool(p, out, "--source-crs", "EPSG:26918+6360") == 0
    a, (x, y, z, crs) = laspy.read(p), pts(out / "a.laz")
    assert crs.sub_crs_list[1].axis_info[0].unit_conversion_factor == 1.0
    np.testing.assert_allclose(z, np.asarray(a.z) * 0.3048006096, rtol=0, atol=0.002)
    np.testing.assert_allclose(x, np.asarray(a.x), rtol=0, atol=0.0015)


# review 10 -----------------------------------------------------------------------------------
def test_given_feet_height_system_ends_metric_on_every_path(tmp_path):
    zs = []
    for name, kw in (("t1", {"epsg": 26918}), ("t2", {"epsg": 32618}), ("t3", {"epsg": None})):
        p = make_las(tmp_path / f"{name}.las", x0=486300, y0=4422200, z0=100, extent=50, **kw)
        assert run_tool(p, tmp_path / name, "--source-crs", "EPSG:26918+6360") == 0
        x, y, z, crs = pts(tmp_path / name / f"{name}.laz")
        assert crs.sub_crs_list[1].to_epsg() == 5703, name
        zs.append(float(np.mean(z)))
    assert max(zs) - min(zs) < 0.01 and abs(zs[0] - 105 * 0.3048006096) < 2


def test_ngvd29_feet_becomes_its_epsg_metre_system_and_collects(tmp_path):
    p = make_las(tmp_path / "a.las", pf=6, version="1.4", wkt=pyproj.CRS("EPSG:26918+5702").to_wkt("WKT1_GDAL"),
                 x0=486300, y0=4422200, z0=100, extent=50)
    assert run_tool(p, tmp_path / "s", "--source-crs", "26918") == 0
    crs = pts(tmp_path / "s" / "a.laz")[3]
    assert crs.sub_crs_list[1].to_epsg() == 7968
    d = tmp_path / "tiles"
    d.mkdir()
    os.replace(tmp_path / "s" / "a.laz", d / "a.laz")
    assert run_tool(d, tmp_path / "c", "--source-crs", "26918", method="collection") == 0


def test_relabel_to_geokeys_horizontal_with_a_wkt_feet_height_ends_metric(tmp_path):
    p = _wkt_keys(tmp_path, "a.las", pyproj.CRS("EPSG:32618+6360").to_wkt("WKT1_GDAL"), [(3072, 0, 1, 26918)])
    out = tmp_path / "o"
    assert run_tool(p, out, "--source-crs", "26918") == 0
    a, (x, y, z, crs) = laspy.read(p), pts(out / "a.laz")
    np.testing.assert_allclose(z, np.asarray(a.z) * 0.3048006096, rtol=0, atol=0.002)


def test_stale_horizontal_declared_heights_against_a_given_feet_system_stop(tmp_path):
    keys = [(3072, 0, 1, 26918), (4099, 0, 1, 9001)]
    p = make_las(tmp_path / "a0.las", epsg=None, x0=2690000, y0=235000, z0=100, extent=100,
                 vlrs=(laspy.VLR("LASF_Projection", 34735, "", geokeys((1024, 0, 1, 1), *keys)),))
    assert run_tool(p, tmp_path / "o0", "--source-crs", "8774") == 1


def test_stale_horizontal_keeps_its_metre_height_system_with_a_feet_source(tmp_path):
    # GeoKeys: stale 26918 + NAVD88 height (m); points in Pennsylvania South feet. The height system the
    # file names stays (Codex review 11.3): Z stays metres, labelled NAVD88 height (5703), never rescaled.
    keys = [(3072, 0, 1, 26918), (4096, 0, 1, 5703)]
    p = make_las(tmp_path / "a1.las", epsg=None, x0=2690000, y0=235000, z0=100, extent=100,
                 vlrs=(laspy.VLR("LASF_Projection", 34735, "", geokeys((1024, 0, 1, 1), *keys)),))
    assert run_tool(p, tmp_path / "o1", "--source-crs", "2272") == 0
    a, b = laspy.read(p), laspy.read(tmp_path / "o1" / "a1.laz")
    np.testing.assert_allclose(np.asarray(b.z), np.asarray(a.z), atol=0.002)
    v = b.header.parse_crs().sub_crs_list[1]
    assert v.to_epsg() == 5703 and v.axis_info[0].unit_conversion_factor == 1.0
