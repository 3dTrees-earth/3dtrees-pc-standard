"""Fix 5 (3DT-663, 3DT-1293, 3DT-1262): no usable CRS -> coordinates kept, LOCAL_CS written."""
import json

import laspy
import numpy as np

from conftest import make_las, run_tool


def test_local_hull_is_written_in_local_coordinates(tmp_path):
    p = make_las(tmp_path / "a.las", epsg=None, x0=10.0, y0=20.0, z0=0.0)
    out = tmp_path / "o"
    assert run_tool(p, out) == 0
    assert not (out / "a_convex_hull_wgs84.GeoJSON").exists()
    hull = json.load(open(out / "a_convex_hull_local.GeoJSON"))
    assert hull["crs"]["properties"]["name"].startswith("LOCAL_CS[")
    (feature,) = hull["features"]
    (ring,) = feature["geometry"]["coordinates"]
    assert ring[0] == ring[-1] and len(ring) > 3
    las = laspy.read(p)
    xy = np.array(ring)
    assert np.allclose([xy.min(0), xy.max(0)], [[las.x.min(), las.y.min()], [las.x.max(), las.y.max()]])


def test_no_crs_keeps_coordinates_and_writes_local_cs(tmp_path):
    p = make_las(tmp_path / "a.las", epsg=None, x0=508843.747, y0=2782974.693, z0=-20.0,
                 scale=(0.00025, 0.00025, 0.00025), offset=(509000.0, 2783000.0, 0.0))
    out = tmp_path / "o"
    assert run_tool(p, out) == 0
    a = laspy.read(p)
    b = laspy.read(out / "a.laz")
    assert np.array_equal(np.asarray(a.x), np.asarray(b.x))
    assert np.array_equal(np.asarray(a.y), np.asarray(b.y))  # no int32 wrap any more
    assert np.array_equal(np.asarray(a.z), np.asarray(b.z))
    wkt = b.header.parse_crs().to_wkt()
    assert "Local coordinates" in wkt and "4978" not in wkt
    meta = json.load(open(out / "a.json"))
    assert '"local"' in meta["after_standardization"]["crs"]
    assert meta["after_standardization"]["bbox"] == meta["before_standardization"]["bbox"]
