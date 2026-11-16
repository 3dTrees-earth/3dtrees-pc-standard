"""Synthetic multi-file collections for --method collection.

Usage: python compare/make_tiles.py OUTDIR
  tiles_overlap/  4 tiles of one PF3 cloud (EPSG:25832), 2 m overlap, one tile with an extra-bytes column
  tiles_disjoint/ 3 tiles 500 m apart (EPSG:32632), mixed point formats (PF1, PF6)
  tiles_local/    2 tiles without CRS
"""
from __future__ import annotations

import os
import sys

import laspy
import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from make_synthetic import make, proj_geokeys, set_crs_geokeys, set_crs_wkt  # noqa: E402

RNG = np.random.default_rng(7)


def subset(las, mask):
    out = laspy.LasData(las.header)
    out.points = las.points[mask]
    return out


def main(out: str) -> None:
    d = os.path.join(out, "tiles_overlap")
    os.makedirs(d, exist_ok=True)
    las = make(3, "1.2", n=400_000, extent=100.0)
    set_crs_geokeys(las, proj_geokeys(25832))
    x = np.asarray(las.x) - 413000.0
    y = np.asarray(las.y) - 5318000.0
    for i, (xa, xb, ya, yb) in enumerate([(0, 52, 0, 52), (48, 100, 0, 52), (0, 52, 48, 100), (48, 100, 48, 100)]):
        m = (x >= xa) & (x < xb) & (y >= ya) & (y < yb)
        t = subset(las, m)
        t.write(os.path.join(d, f"tile_{i}.las" if i % 2 == 0 else f"Tile_{i}.LAZ"))
    # a fifth tile with an extra attribute
    las2 = make(3, "1.2", n=50_000, x0=413100.0, y0=5318000.0, extent=40.0,
                extra=[laspy.ExtraBytesParams(name="Reflectance", type=np.dtype("f4"))])
    las2.Reflectance = RNG.normal(-5, 2, 50_000).astype(np.float32)
    set_crs_geokeys(las2, proj_geokeys(25832))
    las2.write(os.path.join(d, "tile_4_extra.laz"))

    d = os.path.join(out, "tiles_disjoint")
    os.makedirs(d, exist_ok=True)
    for i, pf in enumerate((1, 6, 1)):
        t = make(pf, "1.2" if pf < 6 else "1.4", n=60_000, x0=413000.0 + 500 * i, y0=5318000.0)
        if pf >= 6:
            set_crs_wkt(t, 32632)
        else:
            set_crs_geokeys(t, proj_geokeys(32632))
        t.write(os.path.join(d, f"d{i}.laz"))

    d = os.path.join(out, "tiles_local")
    os.makedirs(d, exist_ok=True)
    for i in range(2):
        t = make(1, "1.2", n=40_000, x0=100.0 * i, y0=0.0, z0=0.0)
        t.write(os.path.join(d, f"local{i}.las"))


if __name__ == "__main__":
    main(sys.argv[1])
