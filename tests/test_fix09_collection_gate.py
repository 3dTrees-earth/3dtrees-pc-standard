"""Fix 9 (3DT-2273, 3DT-1737): collection gate on the standardized outputs."""
import json
import re

import pyproj
import pytest

from conftest import make_las, run_tool


def summary(out):
    return json.load(open(out / "collection_summary.json"))["collection"]


def standardized(tmp_path, specs):
    """Standardize single files first (the gate runs on the outputs)."""
    std = tmp_path / "std"
    for i, kw in enumerate(specs):
        p = make_las(tmp_path / f"t{i}.las", seed=i, **kw)
        assert run_tool(p, tmp_path / f"s{i}") == 0
        std.mkdir(exist_ok=True)
        (std / f"t{i}.laz").write_bytes((tmp_path / f"s{i}" / f"t{i}.laz").read_bytes())
    return std


def test_gate_passes_same_crs(tmp_path):
    std = standardized(tmp_path, [dict(), dict(x0=413020.0)])
    out = tmp_path / "o"
    assert run_tool(std, out, method="collection") == 0
    g = summary(out)["gate"]
    assert g["passed"] and g["errors"] == [] and g["warnings"] == []


def test_gate_fails_on_different_crs_and_names_files(tmp_path, capsys):
    std = standardized(tmp_path, [dict(epsg=25832), dict(epsg=32632)])
    out = tmp_path / "o"
    assert run_tool(std, out, method="collection") == 1
    err = capsys.readouterr().err
    assert "do not share one CRS" in err and "t0.laz" in err and "t1.laz" in err
    assert summary(out)["gate"]["passed"] is False


def test_gate_fails_on_local_and_georeferenced(tmp_path, capsys):
    std = standardized(tmp_path, [dict(), dict(epsg=None, x0=0, y0=0, offset=(0, 0, 0))])
    out = tmp_path / "o"
    assert run_tool(std, out, method="collection") == 1
    assert "Local and georeferenced tiles are mixed" in capsys.readouterr().err


def test_gate_warns_far_tile(tmp_path):
    std = standardized(tmp_path, [dict(), dict(x0=413500.0)])
    out = tmp_path / "o"
    assert run_tool(std, out, method="collection") == 0
    g = summary(out)["gate"]
    assert g["passed"] and len(g["tiles_far_from_others"]) == 2 and "m from every other tile" in g["warnings"][0]


def test_one_point_tile(tmp_path):
    std = standardized(tmp_path, [dict(), dict(n=1, x0=413010.0)])
    out = tmp_path / "o"
    assert run_tool(std, out, method="collection") == 0
    assert summary(out)["n_tiles"] == 2


def wkt_tiles(tmp_path, *codes):
    tiles = tmp_path / "tiles"
    tiles.mkdir()
    for i, code in enumerate(codes):
        x, y = (486300, 4422200) if code.startswith("26918") else (413000, 5318000)
        make_las(tiles / f"t{i}.las", pf=6, version="1.4", n=40, x0=x + 20 * i, y0=y,
                 wkt=pyproj.CRS(f"EPSG:{code}").to_wkt("WKT1_GDAL"))
    return tiles


@pytest.mark.parametrize("first, second", [
    ("26918+5703", "26918+6360"),  # same datum, metres and US feet
    ("26918+5703", "26918+5714"),  # different datums, both metres
])
def test_gate_rejects_different_height_systems_without_flags(tmp_path, capsys, first, second):
    tiles = wkt_tiles(tmp_path, first, second)
    out = tmp_path / "o"
    assert run_tool(tiles, out, method="collection") == 1
    err = capsys.readouterr().err
    assert "height system" in err and "t0.las" in err and "t1.las" in err
    assert summary(out)["gate"]["passed"] is False


@pytest.mark.parametrize("flags", [(), ("--source-crs", "25832")])
def test_gate_names_tiles_with_and_without_a_height_system(tmp_path, flags):
    tiles = wkt_tiles(tmp_path, "25832", "25832+7837", "25832")
    out = tmp_path / "o"
    assert run_tool(tiles, out, *flags, method="collection") == 1
    error, = summary(out)["gate"]["errors"]
    assert "height system" in error and "t1.las" in error
    assert "t0.las" in error and "t2.las" in error


@pytest.mark.parametrize("first", ["26918+5703", "26918+6357"])
def test_gate_rejects_depth_even_when_all_tiles_agree(tmp_path, capsys, first):
    tiles = wkt_tiles(tmp_path, first, "26918+6357")
    assert run_tool(tiles, tmp_path / "o", method="collection") == 1
    err = capsys.readouterr().err
    assert "not upward" in err and "t1.las" in err


def test_gate_accepts_shared_feet_heights_only_without_a_target(tmp_path):
    tiles = wkt_tiles(tmp_path, "26918+6360", "26918+6360")
    out = tmp_path / "o"
    assert run_tool(tiles, out, method="collection") == 0
    assert summary(out)["gate"]["passed"] is True
    assert run_tool(tiles, tmp_path / "target", "--target-crs", "26918", method="collection") == 1


def test_gate_requires_target_datum_in_metres_even_for_a_feet_target(tmp_path):
    tiles = wkt_tiles(tmp_path, "26918+5703", "26918+5703")
    assert run_tool(tiles, tmp_path / "navd88", "--target-crs", "EPSG:26918+6360", method="collection") == 0
    out = tmp_path / "msl"
    assert run_tool(tiles, out, "--target-crs", "EPSG:26918+5714", method="collection") == 1
    assert "target's height system" in summary(out)["gate"]["errors"][0]


def grid_wkt(code, grid="de_bkg_GCG2016.tif"):
    """The WKT as DJI Terra writes it: the VERT_DATUM names its geoid grid."""
    w = pyproj.CRS(f"EPSG:{code}").to_wkt("WKT1_GDAL")
    out = re.sub(r'(VERT_DATUM\["[^"]*",\d+)', rf'\1,EXTENSION["PROJ4_GRIDS","{grid}"]', w)
    assert "PROJ4_GRIDS" in out
    return out


def grid_tiles(tmp_path, *wkts):
    tiles = tmp_path / "tiles"
    tiles.mkdir()
    for i, w in enumerate(wkts):
        make_las(tiles / f"t{i}.las", pf=7, version="1.4", n=40, x0=413000 + 20 * i, wkt=w, wkt_bit=False)
    return tiles


@pytest.mark.parametrize("flags", [(), ("--source-crs", "25832"), ("--source-crs", "EPSG:25832+7837")])
def test_gate_accepts_one_height_system_with_a_geoid_grid(tmp_path, flags):
    # dataset 3236: the grid makes pyproj read a BoundCRS, whose datum is None
    plain = pyproj.CRS("EPSG:25832+7837").to_wkt("WKT1_GDAL")
    tiles = grid_tiles(tmp_path, grid_wkt("25832+7837"), grid_wkt("25832+7837"), plain)
    out = tmp_path / "o"
    assert run_tool(tiles, out, *flags, method="collection") == 0
    assert summary(out)["gate"] == {"passed": True, "errors": [], "warnings": [], "tiles_far_from_others": []}


def test_gate_rejects_different_height_systems_with_a_geoid_grid(tmp_path):
    tiles = grid_tiles(tmp_path, grid_wkt("25832+7837"), grid_wkt("25832+5783"))  # DHHN2016, DHHN92
    out = tmp_path / "o"
    assert run_tool(tiles, out, method="collection") == 1
    error, = summary(out)["gate"]["errors"]
    assert "do not share one height system" in error
