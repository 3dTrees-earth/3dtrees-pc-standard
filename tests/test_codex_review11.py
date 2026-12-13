"""Codex review 11.2/11.3 findings on the source/target split (12 Dec 2026)."""
import json
import shutil

import laspy
import numpy as np
import pyproj
import pytest

from conftest import geokeys, make_las, run_tool

PA_E, PA_N = pyproj.Transformer.from_crs(4326, 26918, always_xy=True).transform(-76.9, 40.0)


def _wkt(code):
    return pyproj.CRS(code).to_wkt("WKT1_GDAL")


def test_stale_horizontal_keeps_the_wkt_height_system(tmp_path):
    # file says 2272 + NAVD88 (ftUS), its numbers are UTM 18N metres: the source fixes the horizontal,
    # the file's feet heights stay evidence and end in metres of the same datum
    p = make_las(tmp_path / "a.las", pf=6, version="1.4", wkt=_wkt("EPSG:2272+6360"), x0=PA_E, y0=PA_N, z0=100,
                 extent=50)
    out = tmp_path / "o"
    assert run_tool(p, out, "--source-crs", "26918") == 0
    a, b = laspy.read(p), laspy.read(out / "a.laz")
    np.testing.assert_allclose(np.asarray(b.z), np.asarray(a.z) * 1200 / 3937, atol=0.002)
    v = b.header.parse_crs().sub_crs_list[1]
    assert v.datum.name.startswith("North American Vertical Datum 1988") and v.axis_info[0].unit_conversion_factor == 1.0


def test_depth_is_not_relabelled_as_height(tmp_path, capsys):
    p = make_las(tmp_path / "a.las", pf=6, version="1.4", wkt=_wkt("EPSG:26918+6358"), x0=PA_E, y0=PA_N, z0=10,
                 extent=50)
    assert run_tool(p, tmp_path / "o", "--source-crs", "EPSG:26918+5703") == 1
    assert "depth" in capsys.readouterr().err


def test_target_height_system_needs_the_files_heights(tmp_path, capsys):
    p = make_las(tmp_path / "a.las", epsg=26918, x0=PA_E, y0=PA_N, z0=100, extent=50)
    assert run_tool(p, tmp_path / "o", "--target-crs", "EPSG:26918+6360") == 1
    assert "heights have none" in capsys.readouterr().err
    q = make_las(tmp_path / "b.las", epsg=32618, x0=PA_E, y0=PA_N, z0=100, extent=50)
    assert run_tool(q, tmp_path / "o2", "--target-crs", "EPSG:26918+6360") == 1


def test_all_local_collection_with_a_target_stops_unless_local_is_given(tmp_path):
    folder = tmp_path / "laz"
    folder.mkdir()
    for i in range(2):
        make_las(folder / f"t{i}.las", epsg=None, x0=10.0 + 20 * i, y0=5.0, z0=1.0, seed=i)
    assert run_tool(folder, tmp_path / "c1", "--target-crs", "25832", method="collection") != 0
    assert run_tool(folder, tmp_path / "c2", "--source-crs", "local", "--target-crs", "25832",
                    method="collection") == 0


def test_both_flags_check_the_source_area_with_the_points_read():
    from pc_standard import crsread
    from pc_standard.validate import Rejected
    e, n = pyproj.Transformer.from_crs(4326, 32632, always_xy=True).transform(9.0, 48.0)
    mins, maxs = (e, n, 0.0), (e + 50, n + 50, 10.0)
    info, _ = crsread.resolve(None, "32632", mins, maxs, target_value="3857")
    assert info is not None and info.reproject_to is not None
    e2, n2 = pyproj.Transformer.from_crs(4326, 32632, always_xy=True).transform(16.0, 48.0)
    with pytest.raises(Rejected):
        crsread.recheck_area(info, (e2, n2, 0.0), (e2 + 50, n2 + 50, 10.0))


def test_3d_projected_target_stops(tmp_path, capsys):
    p = make_las(tmp_path / "a.las", epsg=25832)
    assert run_tool(p, tmp_path / "o", "--target-crs", "9895") == 1
    assert "3D projected" in capsys.readouterr().err


def test_local_never_stops_on_a_bad_target_or_broken_geokeys(tmp_path):
    asc = b"abc|\0"
    keys = geokeys((1024, 0, 1, 1), (3072, 34737, len(asc), 0))
    vlrs = (laspy.VLR("LASF_Projection", 34735, "", keys), laspy.VLR("LASF_Projection", 34737, "", asc))
    p = make_las(tmp_path / "a.las", epsg=None, vlrs=vlrs)
    out = tmp_path / "o"
    assert run_tool(p, out, "--source-crs", "local", "--target-crs", "not a crs") == 0
    assert json.load(open(out / "a.json"))["crs"]["epsg"] is None
    a, b = laspy.read(p), laspy.read(out / "a.laz")
    np.testing.assert_array_equal(np.asarray(b.x), np.asarray(a.x))


def _std(tmp_path, name, *flags, **kw):
    p = make_las(tmp_path / f"{name}.las", **kw)
    out = tmp_path / f"s_{name}"
    assert run_tool(p, out, *flags) == 0
    return out / f"{name}.laz"


def test_collection_with_a_target_checks_the_height_system(tmp_path):
    w = pyproj.CRS("EPSG:25832+7837").to_wkt("WKT1_GDAL")
    plain = _std(tmp_path, "a")
    comp = _std(tmp_path, "b", pf=6, version="1.4", wkt=w, x0=413020.0)
    for case, tiles, target, ok in (("c1", [plain], "EPSG:25832+7837", False),
                                    ("c2", [plain, comp], "25832", False),
                                    ("c3", [comp], "EPSG:25832+7837", True)):
        folder = tmp_path / case
        folder.mkdir()
        for t in tiles:
            shutil.copy(t, folder / t.name)
        rc = run_tool(folder, tmp_path / f"o_{case}", "--target-crs", target, method="collection")
        assert (rc == 0) is ok, case


# review 12 -----------------------------------------------------------------------------------
def test_height_only_conversion_keeps_xy_exactly(tmp_path):
    p = make_las(tmp_path / "a.las", pf=6, version="1.4", wkt=_wkt("EPSG:26918+6360"), x0=486300.1234,
                 y0=4422200.5678, z0=100, extent=5, scale=(0.0001, 0.0001, 0.001))
    out = tmp_path / "o"
    assert run_tool(p, out, "--source-crs", "26918") == 0
    a, b = laspy.read(p), laspy.read(out / "a.laz")
    np.testing.assert_array_equal(np.asarray(b.x), np.asarray(a.x))
    np.testing.assert_array_equal(np.asarray(b.y), np.asarray(a.y))
    np.testing.assert_allclose(np.asarray(b.z), np.asarray(a.z) * 1200 / 3937, atol=0.002)


def _coll(tmp_path, name, files, *flags):
    folder = tmp_path / name
    folder.mkdir()
    for f in files:
        shutil.copy(f, folder / f.name)
    return run_tool(folder, tmp_path / f"o_{name}", *flags, method="collection")


def test_collection_rejects_feet_or_depth_heights(tmp_path):
    a = make_las(tmp_path / "a.las", pf=6, version="1.4", wkt=_wkt("EPSG:26918+5703"), x0=486300, y0=4422200)
    b = make_las(tmp_path / "b.las", pf=6, version="1.4", wkt=_wkt("EPSG:26918+6360"), x0=486320, y0=4422200)
    c = make_las(tmp_path / "c.las", pf=6, version="1.4", wkt=_wkt("EPSG:26918+6357"), x0=486320, y0=4422200)
    from pathlib import Path
    a, b, c = Path(a), Path(b), Path(c)
    assert _coll(tmp_path, "k1", [a, b], "--target-crs", "EPSG:26918+5703") != 0
    assert _coll(tmp_path, "k2", [a, c], "--target-crs", "EPSG:26918+5703") != 0
    assert _coll(tmp_path, "k3", [a, c], "--target-crs", "26918") != 0
    assert _coll(tmp_path, "k4", [a], "--target-crs", "EPSG:26918+5703") == 0


def test_collection_with_a_target_does_not_relabel_tiles_first(tmp_path):
    from pathlib import Path
    a = Path(make_las(tmp_path / "a.las", epsg=32632))
    b = Path(make_las(tmp_path / "b.las", epsg=32633, x0=413020.0))
    assert _coll(tmp_path, "k", [a, b], "--source-crs", "25832", "--target-crs", "25832") != 0


def test_height_system_area_is_checked(tmp_path, capsys):
    e, n = pyproj.Transformer.from_crs(4326, 25832, always_xy=True).transform(9.3, 44.9)  # Italy
    p = make_las(tmp_path / "a.las", epsg=25832, x0=e, y0=n, extent=5)
    assert run_tool(p, tmp_path / "o", "--source-crs", "EPSG:25832+7837") == 1
    assert "height system" in capsys.readouterr().err


def test_target_only_collection_across_the_antimeridian(tmp_path):
    p = make_las(tmp_path / "a.las", epsg=4326, x0=-179.0, y0=66.3, z0=100, extent=0.001,
                 scale=(1e-7, 1e-7, 0.001), offset=(-180.0, 66.0, 0.0))
    out = tmp_path / "s"
    assert run_tool(p, out, "--target-crs", "32660") == 0
    assert _coll(tmp_path, "k", [out / "a.laz"], "--target-crs", "32660") == 0


def test_local_collection_with_broken_geokeys(tmp_path):
    asc = b"abc|\0"
    keys = geokeys((1024, 0, 1, 1), (3072, 34737, len(asc), 0))
    vlrs = (laspy.VLR("LASF_Projection", 34735, "", keys), laspy.VLR("LASF_Projection", 34737, "", asc))
    from pathlib import Path
    p = Path(make_las(tmp_path / "a.las", epsg=None, vlrs=vlrs))
    assert _coll(tmp_path, "k", [p], "--source-crs", "local", "--target-crs", "junk") == 0
