"""Synthetic replicas of real-world cases for 1.3.0 (CRS patterns, rejects, conversions).

Usage: python compare/make_synthetic_130.py OUTDIR
"""
from __future__ import annotations

import os
import struct
import sys

import laspy
import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from make_synthetic import geokeys, make, proj_geokeys, set_crs_geokeys, set_crs_wkt, wkt_of  # noqa: E402

N = 20_000


def wkt_vlr(las, wkt: str, bit: bool):
    las.header.global_encoding.wkt = bit
    las.header.vlrs.append(laspy.VLR("LASF_Projection", 2112, "OGC WKT", wkt.encode() + b"\0"))


def clear_wkt_bit(path):
    """laspy sets the WKT bit whenever a WKT record is present; clear it after writing."""
    with open(path, "r+b") as f:
        f.seek(6)
        ge = struct.unpack("<H", f.read(2))[0] & ~0x10
        f.seek(6)
        f.write(struct.pack("<H", ge))


def main(out: str) -> None:
    os.makedirs(out, exist_ok=True)
    p = lambda n: os.path.join(out, n)  # noqa: E731

    # WSL tile: LAS 1.4 PF7, WKT bit unset, COMPD_CS ETRS89/UTM32 + DHHN2016
    w = ('COMPD_CS["ETRS89 / UTM zone 32N + DHHN2016 height",' + wkt_of(25832) +
         ',VERT_CS["DHHN2016 height",VERT_DATUM["Deutsches Haupthoehennetz 2016",2005,AUTHORITY["EPSG","1170"]],'
         'UNIT["metre",1,AUTHORITY["EPSG","9001"]],AXIS["Gravity-related height",UP],AUTHORITY["EPSG","7837"]]]')
    las = make(7, "1.4", n=N)
    wkt_vlr(las, w, bit=False)
    las.write(p("wsl_pf7_bit_unset_compd.laz"))
    clear_wkt_bit(p("wsl_pf7_bit_unset_compd.laz"))

    # 1368: LAS 1.2 PF1, WKT VLR (SIRGAS 2000 / UTM 23S) + GeoKeys 3072 = 32767
    las = make(1, "1.2", n=N, x0=330000.0, y0=7390000.0, z0=750.0)
    set_crs_geokeys(las, geokeys((1024, 0, 1, 1), (3072, 0, 1, 32767)))
    wkt_vlr(las, wkt_of(31983), bit=False)
    las.write(p("p1368_las12_wkt_geokeys32767.las"))
    clear_wkt_bit(p("p1368_las12_wkt_geokeys32767.las"))

    # RIEGL: user-defined GeoKeys with UTM 17N parameters in GeoDoubles + citation
    las = make(3, "1.2", n=N, x0=508843.0, y0=2782974.0, z0=-20.0, scale=(0.00025, 0.00025, 0.00025),
               offset=(509000.0, 2783000.0, 0.0))
    keys = geokeys((1024, 0, 1, 1), (1025, 0, 1, 1), (1026, 34737, 22, 0), (2048, 0, 1, 4326), (3072, 0, 1, 32767),
                   (3074, 0, 1, 32767), (3075, 0, 1, 1), (3076, 0, 1, 9001), (3080, 34736, 1, 0), (3081, 34736, 1, 1),
                   (3082, 34736, 1, 2), (3083, 34736, 1, 3), (3092, 34736, 1, 4))
    set_crs_geokeys(las, keys, [
        laspy.VLR("LASF_Projection", 34736, "GeoDoubleParamsTag", struct.pack("<5d", -81.0, 0.0, 500000.0, 0.0, 0.9996)),
        laspy.VLR("LASF_Projection", 34737, "GeoAsciiParamsTag", b"WGS 84 / UTM zone 17N|\0")])
    las.write(p("riegl_userdefined_utm17n.las"))

    # RIEGL GEOGCS with angle unit "Meter" (EPSG:32630, Spain)
    w = wkt_of(32630).replace('UNIT["degree",0.0174532925199433,AUTHORITY["EPSG","9122"]]', 'UNIT["Meter",1]')
    las = make(1, "1.2", n=N, x0=450000.0, y0=4400000.0, z0=600.0)
    wkt_vlr(las, w, bit=True)
    las.write(p("riegl_meter_angle_32630.las"))

    # ECEF like 3452 (EPSG:4978 WKT) and ECEF without any CRS
    lat, lon = np.radians(48.0), np.radians(7.85)
    a, e2 = 6378137.0, 0.00669437999014
    Nn = a / np.sqrt(1 - e2 * np.sin(lat) ** 2)
    X0 = (Nn + 300) * np.cos(lat) * np.cos(lon)
    Y0 = (Nn + 300) * np.cos(lat) * np.sin(lon)
    Z0 = (Nn * (1 - e2) + 300) * np.sin(lat)
    las = make(6, "1.4", n=N, x0=X0, y0=Y0, z0=Z0, extent=30.0)
    set_crs_wkt(las, 4978)
    las.write(p("ecef_4978.laz"))
    las = make(1, "1.2", n=N, x0=X0, y0=Y0, z0=Z0, extent=30.0)
    las.write(p("ecef_nocrs.las"))

    # DJI: WGS 84 degrees, scale 1e-8, GeoKeys 2048 = 4326
    las = make(3, "1.2", n=N, x0=7.85, y0=47.99, z0=300.0, extent=0.0004, scale=(1e-8, 1e-8, 0.001),
               offset=(7.0, 47.0, 0.0))
    set_crs_geokeys(las, geokeys((1024, 0, 1, 2), (1025, 0, 1, 1), (2048, 0, 1, 4326)))
    las.write(p("dji_degrees_1e-8.las"))

    # ETRS89 geographic degrees (EPSG:4258) in WKT -> 258xx
    las = make(6, "1.4", n=N, x0=7.85, y0=47.99, z0=300.0, extent=0.0004, scale=(1e-7, 1e-7, 0.001),
               offset=(7.0, 47.0, 0.0))
    set_crs_wkt(las, 4258)
    las.write(p("etrs89_degrees_4258.laz"))

    # projected CRS in US survey feet (EPSG:2272, Pennsylvania South)
    las = make(1, "1.2", n=N, x0=2690000.0, y0=235000.0, z0=300.0, extent=100.0)
    set_crs_geokeys(las, proj_geokeys(2272))
    las.write(p("feet_2272.las"))

    # 1939 pattern: projected CRS declared on local coordinates
    las = make(6, "1.4", n=N, x0=0.0, y0=0.0, z0=0.0, extent=40.0)
    set_crs_wkt(las, 25832)
    las.write(p("p1939_25832_on_local.laz"))

    # odd but valid scales
    las = make(1, "1.2", n=N, scale=(0.0003, 0.0003, 0.0003))
    set_crs_geokeys(las, proj_geokeys(25832))
    las.write(p("scale_0003_nondecimal.las"))

    # rejects
    open(p("reject_not_las.las"), "wb").write(b"this is not a point cloud\n" * 20)
    las = make(1, "1.2", n=N)
    set_crs_geokeys(las, proj_geokeys(25832))
    las.write(p("reject_truncated.las"))
    sz = os.path.getsize(p("reject_truncated.las"))
    with open(p("reject_truncated.las"), "r+b") as f:
        f.truncate(sz // 2)
    for name, patch in (("reject_version_15.las", (24, b"\x01\x05")),
                        ("reject_zero_points.las", None),
                        ("reject_scale_zero.las", (131, struct.pack("<d", 0.0))),
                        ("reject_scale_nan.las", (139, struct.pack("<d", float("nan")))),
                        ("reject_scale_negative.las", (147, struct.pack("<d", -0.001))),
                        ("reject_offset_nan.las", (155, struct.pack("<d", float("nan"))))):
        if name == "reject_zero_points.las":
            las = make(1, "1.2", n=1)
            set_crs_geokeys(las, proj_geokeys(25832))
            las.points = las.points[:0]
            las.write(p(name))
            continue
        las = make(1, "1.2", n=2000)
        set_crs_geokeys(las, proj_geokeys(25832))
        las.write(p(name))
        with open(p(name), "r+b") as f:
            f.seek(patch[0])
            f.write(patch[1])


if __name__ == "__main__":
    main(sys.argv[1])
