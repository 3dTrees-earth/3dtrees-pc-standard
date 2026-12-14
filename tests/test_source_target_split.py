"""--source-crs relabels per file ("local" never stops, never moves points); --target-crs reprojects
per dataset (Kilian, 12 Dec 2026)."""
import json
import os
import shutil

import laspy
import numpy as np
import pyproj
import pytest

from conftest import geokeys, make_las, run_tool


def meta(out, name="a"):
    return json.load(open(os.path.join(out, f"{name}.json")))


def log_of(out, name="a"):
    return open(os.path.join(out, f"{name}.log.jsonl")).read()


def xyz(path):
    b = laspy.read(str(path))
    return np.asarray(b.x), np.asarray(b.y), np.asarray(b.z), b.header.parse_crs()


def _same_points(inp, out_laz):
    x0, y0, z0, _ = xyz(inp)
    x1, y1, z1, crs = xyz(out_laz)
    np.testing.assert_array_equal(x1, x0)
    np.testing.assert_array_equal(y1, y0)
    np.testing.assert_array_equal(z1, z0)
    return crs


def _assert_local(out, name="a"):
    d = meta(out, name)
    assert d["crs"]["epsg"] is None
    assert d.get("conversion") in (None, {}) or d["conversion"].get("kind") in (None, "none")


# --- local -----------------------------------------------------------------------------------

def test_degree_looking_file_given_local_keeps_its_numbers(tmp_path):
    p = make_las(tmp_path / "a.las", epsg=4326, x0=7.85, y0=48.0, z0=300.0, extent=0.0005,
                 scale=(1e-7, 1e-7, 0.001))
    out = tmp_path / "o"
    assert run_tool(p, out, "--source-crs", "local") == 0
    crs = _same_points(p, out / "a.laz")
    assert crs is None or not crs.is_geographic
    _assert_local(out)


def test_ecef_looking_file_given_local_keeps_its_numbers(tmp_path):
    p = make_las(tmp_path / "a.las", epsg=4978, x0=4150000.0, y0=600000.0, z0=4780000.0, extent=20)
    out = tmp_path / "o"
    assert run_tool(p, out, "--source-crs", "local") == 0
    crs = _same_points(p, out / "a.laz")
    assert crs is None or not crs.is_geocentric
    _assert_local(out)


def test_plausible_crs_given_local_keeps_numbers_and_drops_the_crs(tmp_path):
    p = make_las(tmp_path / "a.las", epsg=25832)
    out = tmp_path / "o"
    assert run_tool(p, out, "--source-crs", "local") == 0
    crs = _same_points(p, out / "a.laz")
    assert crs is None or crs.to_epsg() is None
    _assert_local(out)


def test_three_local_tiles_with_offsets_collect_with_input_bounds(tmp_path):
    folder = tmp_path / "laz"
    folder.mkdir()
    ins = []
    for i in range(3):
        p = make_las(tmp_path / f"t{i}.las", epsg=None, x0=100.0 + 20 * i, y0=50.0, z0=5.0, seed=i)
        ins.append(p)
        out = tmp_path / f"s{i}"
        assert run_tool(p, out, "--source-crs", "local") == 0
        _same_points(p, out / f"t{i}.laz")
        shutil.copy(out / f"t{i}.laz", folder / f"t{i}.laz")
    coll = tmp_path / "coll"
    assert run_tool(folder, coll, "--source-crs", "local", method="collection") == 0
    c = json.load(open(coll / "collection_summary.json"))["collection"]
    assert c["gate"]["passed"] is True and not c["gate"]["errors"]
    mins = np.min([laspy.read(p).header.mins for p in ins], axis=0)
    maxs = np.max([laspy.read(p).header.maxs for p in ins], axis=0)
    outs = [laspy.read(str(folder / f"t{i}.laz")).header for i in range(3)]
    np.testing.assert_allclose(np.min([h.mins for h in outs], axis=0), mins, atol=0.0011)
    np.testing.assert_allclose(np.max([h.maxs for h in outs], axis=0), maxs, atol=0.0011)


def test_local_with_a_target_ignores_the_target(tmp_path):
    p = make_las(tmp_path / "a.las", epsg=25832)
    out = tmp_path / "o"
    assert run_tool(p, out, "--source-crs", "local", "--target-crs", "32632") == 0
    _same_points(p, out / "a.laz")
    _assert_local(out)
    assert "target CRS" in log_of(out) and "not applied" in log_of(out)


def test_local_target_is_refused(tmp_path):
    p = make_las(tmp_path / "a.las", epsg=25832)
    assert run_tool(p, tmp_path / "o", "--target-crs", "local") != 0


def test_custom_file_crs_rejection_names_target_flag(tmp_path, capsys):
    custom = pyproj.CRS("+proj=tmerc +lon_0=9.123 +k=0.9996 +x_0=500000 +datum=WGS84 +units=m +type=crs")
    p = make_las(tmp_path / "a.las", pf=6, version="1.4", wkt=custom.to_wkt("WKT1_GDAL"))
    assert run_tool(p, tmp_path / "o", "--target-crs", "25832") == 1
    err = capsys.readouterr().err
    assert "The file's CRS" in err
    assert ("is not supported for --target-crs: its definition matches no CRS of the EPSG database. "
            "Give the file's CRS as an EPSG code with --source-crs (metric, feet, degree or Earth-centred, optionally + an EPSG height system), or 'local'.") in err


@pytest.mark.parametrize("method", ["single_file", "collection"])
@pytest.mark.parametrize("args, expected", [
    (("--target-crs", "25832"),
     "for --target-crs: its GeoKeys declare a linear unit with code 9036. "
     "Give the file's CRS as an EPSG code with --source-crs (metric, feet, degree or Earth-centred, optionally + an EPSG height system), or 'local'."),
    (("--source-crs", "25832"),
     "for --source-crs: its GeoKeys declare a linear unit with code 9036. "
     "Give the EPSG code of a metric, feet, degree or Earth-centred CRS (optionally + an EPSG height system)."),
    (("--source-crs", "25832", "--target-crs", "32632"),
     "with --source-crs/--target-crs: its GeoKeys declare a linear unit with code 9036. "
     "Give the EPSG code of a metric, feet, degree or Earth-centred CRS (optionally + an EPSG height system)."),
], ids=["target", "source", "both"])
def test_kilometre_geokeys_rejection_names_active_flags(tmp_path, capsys, method, args, expected):
    tiles = tmp_path / "tiles"
    tiles.mkdir()
    keys = geokeys((1024, 0, 1, 1), (3072, 0, 1, 25832), (3076, 0, 1, 9036))
    p = make_las(tiles / "a.las", epsg=None, vlrs=(laspy.VLR("LASF_Projection", 34735, "GeoKeys", keys),))
    inp = tiles if method == "collection" else p
    assert run_tool(inp, tmp_path / "o", *args, method=method) == 1
    assert capsys.readouterr().err == f"Error: The file's CRS is not supported {expected}\nExecution halted\n"


def test_target_depth_rejection_names_both_flags(tmp_path, capsys):
    p = make_las(tmp_path / "a.las", epsg=26918, x0=486300, y0=4422200)
    assert run_tool(p, tmp_path / "o", "--source-crs", "26918", "--target-crs", "EPSG:26918+6358") == 1
    err = capsys.readouterr().err
    assert "is not supported with --source-crs/--target-crs: its height system" in err
    assert "is a depth" in err and "Give a projected CRS in metres as EPSG code." in err


# --- relabel, then reproject -------------------------------------------------------------------

def test_wrong_tag_is_relabelled_then_reprojected(tmp_path):
    # coordinates are ETRS89 / UTM 32N, the file claims zone 33
    p = make_las(tmp_path / "a.las", epsg=32633)
    out = tmp_path / "o"
    assert run_tool(p, out, "--source-crs", "25832", "--target-crs", "32632") == 0
    log = log_of(out)
    assert "replaces the file's CRS" in log and "reprojected to EPSG:32632" in log
    x, y, z, crs = xyz(out / "a.laz")
    assert crs.to_epsg() == 32632
    a = laspy.read(p)
    ex, ey = pyproj.Transformer.from_crs(25832, 32632, always_xy=True).transform(np.asarray(a.x), np.asarray(a.y))
    np.testing.assert_allclose(x, ex, atol=0.002)
    np.testing.assert_allclose(y, ey, atol=0.002)
    np.testing.assert_allclose(z, np.asarray(a.z), atol=0.002)


def test_relabel_alone_never_moves_points(tmp_path):
    p = make_las(tmp_path / "a.las", epsg=32633)
    out = tmp_path / "o"
    assert run_tool(p, out, "--source-crs", "25832") == 0
    crs = _same_points(p, out / "a.laz")
    assert crs.to_epsg() == 25832
    assert meta(out)["crs"]["source"] == "source_crs"


def test_three_tiles_in_three_crss_reach_one_target(tmp_path):
    lon, lat = 11.995, 48.0
    folder = tmp_path / "laz"
    folder.mkdir()
    for name, epsg in (("a", 25832), ("b", 25833), ("c", 4326)):
        e, n = pyproj.Transformer.from_crs(4326, epsg, always_xy=True).transform(lon + 0.0004 * (ord(name) - 97), lat)
        kw = dict(extent=0.0002, scale=(1e-8, 1e-8, 0.001)) if epsg == 4326 else dict(extent=20)
        p = make_las(tmp_path / f"{name}.las", epsg=epsg, x0=e, y0=n, **kw)
        out = tmp_path / f"s_{name}"
        assert run_tool(p, out, "--target-crs", "25832") == 0, name
        assert meta(out, name)["crs"]["epsg"] == 25832
        shutil.copy(out / f"{name}.laz", folder / f"{name}.laz")
    coll = tmp_path / "coll"
    assert run_tool(folder, coll, "--target-crs", "25832", method="collection") == 0
    c = json.load(open(coll / "collection_summary.json"))["collection"]
    assert c["gate"]["passed"] is True
    # the raw tiles do not pass a collection with the same target
    raw = tmp_path / "raw"
    raw.mkdir()
    for name in "abc":
        shutil.copy(tmp_path / f"{name}.las", raw / f"{name}.las")
    assert run_tool(raw, tmp_path / "coll_raw", "--target-crs", "25832", method="collection") != 0


def test_unreadable_target_stops_a_collection(tmp_path):
    folder = tmp_path / "laz"
    folder.mkdir()
    make_las(folder / "a.las")
    assert run_tool(folder, tmp_path / "c", "--target-crs", "nonsense", method="collection") != 0


def test_target_without_a_usable_file_crs_stops(tmp_path):
    p = make_las(tmp_path / "a.las", epsg=None)
    assert run_tool(p, tmp_path / "o", "--target-crs", "25832") != 0
    # the same file given as local passes and stays local
    out = tmp_path / "o2"
    assert run_tool(p, out, "--source-crs", "local", "--target-crs", "25832") == 0
    _assert_local(out)


def test_target_with_an_implausible_file_crs_stops(tmp_path):
    # zone 33 numbers that lie 3 degrees outside zone 33's area: dropped as implausible, so no source
    e, n = pyproj.Transformer.from_crs(4326, 25833, always_xy=True).transform(9.0, 48.0)
    p = make_las(tmp_path / "a.las", epsg=25833, x0=e, y0=n)
    assert run_tool(p, tmp_path / "o", "--target-crs", "25832") != 0
