"""Fix 8 (3DT-2438, 3DT-1962): exact statistics at any point count."""
import json

import numpy as np

from conftest import make_las, run_tool
from pc_standard.stats import ColumnStats


def r_quantile7(x, p):
    x = np.sort(x)
    h = (len(x) - 1) * p
    lo, hi = int(np.floor(h)), int(np.ceil(h))
    return x[lo] if x[hi] == x[lo] else (1 - (h - lo)) * x[lo] + (h - lo) * x[hi]


def test_counting_matches_full_sort_across_chunks():
    rng = np.random.default_rng(1)
    v = rng.integers(0, 1000, 200_001).astype(np.int32)
    cs = ColumnStats("A", "int", v.size)
    for part in np.array_split(v, 7):
        cs.add(part)
    r = cs.result()
    assert r["median"][1] == int(np.median(v))
    assert r["distinct"][1] == len(np.unique(v))
    assert abs(cs.quantile7(0.05) - r_quantile7(v, 0.05)) < 1e-9
    assert abs(cs.quantile7(0.95) - r_quantile7(v, 0.95)) < 1e-9


def test_double_column_even_count():
    v = np.array([1.5, 2.25, 9.0, -3.0])
    cs = ColumnStats("g", "dbl", 4)
    cs.add(v[:2])
    cs.add(v[2:])
    assert cs.result()["median"][1] == 1.875


def test_merge_files():
    a = ColumnStats("A", "int", 3)
    a.add(np.array([1, 2, 3], dtype=np.int32))
    b = ColumnStats("A", "int", 2)
    b.add(np.array([3, 10], dtype=np.int32))
    a.merge_from(b)
    assert a.vals.tolist() == [1, 2, 3, 10] and a.cnts.tolist() == [1, 1, 2, 1]


def test_json_has_new_keys_and_old_keys(tmp_path):
    p = make_las(tmp_path / "a.las")
    out = tmp_path / "o"
    assert run_tool(p, out) == 0
    d = json.load(open(out / "a.json"))["after_standardization"]["dimensions"][0]
    for k in ("count", "nulls", "distinct", "minimum", "maximum", "average", "median", "stddev",
              "sumofvals", "sumofsqvals", "n", "q05", "q95", "statistics_method"):
        assert k in d
    assert d["median"] is not None and d["q05"] <= d["median"] <= d["q95"]


def test_crs_epsg_values_are_integers(tmp_path):
    d = tmp_path / "tiles"
    d.mkdir()
    make_las(d / "a.las", epsg=25832)
    make_las(d / "b.las", epsg=None, x0=0, y0=0, offset=(0, 0, 0))
    out = tmp_path / "o"
    assert run_tool(d, out, method="collection") == 1  # the gate rejects local + georeferenced
    c = json.load(open(out / "collection_summary.json"))["collection"]
    assert c["crs_epsg_values"] == [25832, None]
    g = c["global_attribute_stats"][0]
    assert "median" in g and "q95" in g and "distinct" in g


def _spill_small(monkeypatch, tmp_path):
    from pc_standard import stats

    monkeypatch.setattr(stats, "MEMORY_DISTINCT", 1_000)
    monkeypatch.setattr(stats, "_MERGE_BLOCK_BYTES", 64 * 1024)
    monkeypatch.setitem(stats._scratch, "dir", str(tmp_path))
    return stats


def test_exact_statistics_when_tables_go_to_scratch_disk(monkeypatch, tmp_path):
    """No cap: past the in-memory limit the sorted tables go to disk and stay exact."""
    stats = _spill_small(monkeypatch, tmp_path)
    rng = np.random.default_rng(7)
    v = rng.integers(-50_000, 50_000, 120_001).astype(np.int32)  # ~70 000 distinct
    cs = stats.ColumnStats("X", "int", v.size)
    for part in np.array_split(v, 13):
        cs.add(part)
    assert cs.disk, "the test must exercise the scratch-disk path"
    r = cs.result()
    assert r["distinct"][1] == len(np.unique(v))
    assert r["median"][1] == int(np.median(v))
    assert abs(cs.quantile7(0.05) - r_quantile7(v, 0.05)) < 1e-9
    assert abs(cs.quantile7(0.95) - r_quantile7(v, 0.95)) < 1e-9
    assert "scratch disk" in cs.method()


def test_exact_double_statistics_on_disk_even_count(monkeypatch, tmp_path):
    stats = _spill_small(monkeypatch, tmp_path)
    rng = np.random.default_rng(3)
    v = 4.0e5 + rng.permutation(50_000) * 1e-6  # all distinct, like GPS time
    cs = stats.ColumnStats("gpstime", "dbl", v.size)
    for part in np.array_split(v, 9):
        cs.add(part)
    assert cs.disk
    r = cs.result()
    assert r["distinct"][1] == v.size
    assert abs(r["median"][1] - float(np.median(v))) < 1e-9
    assert abs(cs.quantile7(0.95) - r_quantile7(v, 0.95)) < 1e-9


def test_collection_merge_keeps_disk_tables(monkeypatch, tmp_path):
    stats = _spill_small(monkeypatch, tmp_path)
    rng = np.random.default_rng(11)
    a_v = rng.integers(0, 30_000, 40_000).astype(np.int32)
    b_v = rng.integers(10_000, 60_000, 30_001).astype(np.int32)
    a = stats.ColumnStats("Z", "int", a_v.size)
    b = stats.ColumnStats("Z", "int", b_v.size)
    for part in np.array_split(a_v, 5):
        a.add(part)
    for part in np.array_split(b_v, 4):
        b.add(part)
    merged = stats.ColumnStats("Z", "int", 0)
    merged.merge_from(a)
    merged.merge_from(b)
    both = np.concatenate([a_v, b_v])
    assert merged.distinct() == len(np.unique(both))
    assert abs(merged.quantile7(0.05) - r_quantile7(both, 0.05)) < 1e-9
