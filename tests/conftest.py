"""Shared fixtures: tiny synthetic LAS files written with laspy."""
from __future__ import annotations

import os
import struct
import sys

import laspy
import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "compare"))
os.environ.setdefault("PC_STANDARD_GEODATA", os.path.join(ROOT, "geodata"))
os.environ.setdefault("GALAXY_SLOTS", "2")
os.environ.setdefault("GALAXY_MEMORY_MB", "2048")


def geokeys(*keys):
    b = struct.pack("<4H", 1, 1, 0, len(keys))
    for k in keys:
        b += struct.pack("<4H", *k)
    return b


def make_las(path, pf=1, version="1.2", n=2000, x0=413000.0, y0=5318000.0, z0=250.0, extent=20.0,
             scale=(0.001, 0.001, 0.001), offset=None, epsg=25832, wkt=None, wkt_bit=None, seed=0, vlrs=()):
    rng = np.random.default_rng(seed)
    h = laspy.LasHeader(point_format=pf, version=version)
    h.scales = np.array(scale)
    h.offsets = np.array(offset if offset is not None else (np.floor(x0), np.floor(y0), np.floor(z0)))
    las = laspy.LasData(h)
    las.x = x0 + rng.random(n) * extent
    las.y = y0 + rng.random(n) * extent
    las.z = z0 + rng.random(n) * 10
    las.intensity = rng.integers(0, 1000, n)
    las.return_number = np.ones(n, dtype=np.uint8)
    las.number_of_returns = np.ones(n, dtype=np.uint8)
    if wkt is not None:
        las.header.global_encoding.wkt = True if wkt_bit is None else wkt_bit
        las.header.vlrs.append(laspy.VLR("LASF_Projection", 2112, "OGC WKT", wkt.encode() + b"\0"))
    elif epsg is not None:
        las.header.vlrs.append(laspy.VLR("LASF_Projection", 34735, "GeoKeys",
                                         geokeys((1024, 0, 1, 1), (3072, 0, 1, epsg), (3076, 0, 1, 9001))))
    for v in vlrs:
        las.header.vlrs.append(v)
    las.write(str(path))
    if wkt is not None and wkt_bit is False:  # laspy sets the bit for WKT records; clear it
        with open(path, "r+b") as f:
            f.seek(6)
            ge = struct.unpack("<H", f.read(2))[0] & ~0x10
            f.seek(6)
            f.write(struct.pack("<H", ge))
    return str(path)


def run_tool(inp, outdir, *extra, method="single_file"):
    from pc_standard.cli import main
    os.makedirs(outdir, exist_ok=True)
    return main(["--dataset-path", str(inp), "--output-dir", str(outdir), "--method", method, *extra])


@pytest.fixture
def mk(tmp_path):
    def _mk(name="in.las", **kw):
        return make_las(tmp_path / name, **kw)
    return _mk
