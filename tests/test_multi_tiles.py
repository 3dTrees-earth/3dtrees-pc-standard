"""Multi-file mikro set (10 Dec 2026): the collection gate on duplicate and far tiles."""
import json
import shutil

from conftest import make_las, run_tool


def _collection(tmp_path, tiles):
    folder = tmp_path / "laz"
    folder.mkdir()
    for name, kw in tiles:
        out = tmp_path / f"s_{name}"
        assert run_tool(make_las(tmp_path / f"{name}.las", **kw), out) == 0
        laz = next(out.glob("*.laz"))
        shutil.copy(laz, folder / f"{name}.laz")
    coll = tmp_path / "coll"
    assert run_tool(folder, coll, method="collection") == 0
    return json.load(open(coll / "collection_summary.json"))["collection"]


def test_a_tile_chosen_twice_is_named_and_counts_as_overlap(tmp_path):
    summary = _collection(tmp_path, [("a", {}), ("b", {"x0": 413020.0})])
    folder = tmp_path / "laz"
    shutil.copy(folder / "a.laz", folder / "a_copy.laz")
    coll = tmp_path / "coll2"
    assert run_tool(folder, coll, method="collection") == 0
    summary = json.load(open(coll / "collection_summary.json"))["collection"]
    assert summary["tiles_any_overlap"] is True
    assert any("identical" in w and "a_copy.laz" in w and "a.laz" in w for w in summary["gate"]["warnings"])


def test_a_far_tile_is_warned(tmp_path):
    summary = _collection(tmp_path, [("a", {}), ("b", {"x0": 413020.0}), ("far", {"x0": 443000.0})])
    assert summary["gate"]["tiles_far_from_others"] == ["far.laz"]
