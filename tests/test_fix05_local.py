"""Fix 5 (3DT-663, 3DT-1293, 3DT-1262): no usable CRS -> coordinates kept, LOCAL_CS written."""
import json

import laspy
import numpy as np

from conftest import make_las, run_tool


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
