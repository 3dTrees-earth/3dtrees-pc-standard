"""Fix 9 (3DT-2273, 3DT-1737): collection gate on the standardized outputs."""
import json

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
