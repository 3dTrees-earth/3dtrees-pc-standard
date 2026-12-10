"""Generate the synthetic test corpus for the 1.2.1 vs Python comparison.

Usage: python compare/make_synthetic.py OUTDIR
Every case is small (50k points) except big_12M (12 M points, > the 1e7 exact-summary limit).
"""
from __future__ import annotations

import os
import struct
import sys

import laspy
import laspy.vlrs.vlrlist
import numpy as np

RNG = np.random.default_rng(42)
N = 50_000


def wkt_of(epsg: int) -> str:
    import pyproj
    return pyproj.CRS.from_epsg(epsg).to_wkt("WKT1_GDAL")


def geokeys(*keys: tuple[int, int, int, int]) -> bytes:
    b = struct.pack("<4H", 1, 1, 0, len(keys))
    for k in keys:
        b += struct.pack("<4H", *k)
    return b


def proj_geokeys(epsg: int) -> bytes:
    return geokeys((1024, 0, 1, 1), (1025, 0, 1, 1), (3072, 0, 1, epsg), (3076, 0, 1, 9001))


def make(pf: int, version: str, n: int = N, x0=413000.0, y0=5318000.0, z0=250.0, extent=30.0,
         scale=(0.001, 0.001, 0.001), offset=None, extra=()):
    h = laspy.LasHeader(point_format=pf, version=version)
    for e in extra:
        h.add_extra_dim(e)
    h.scales = np.array(scale)
    h.offsets = np.array(offset if offset is not None else (np.floor(x0), np.floor(y0), np.floor(z0)))
    las = laspy.LasData(h)
    las.x = x0 + RNG.random(n) * extent
    las.y = y0 + RNG.random(n) * extent
    las.z = z0 + RNG.random(n) * 25
    las.intensity = RNG.integers(0, 65536, n)
    if pf >= 6:
        nr = RNG.integers(1, 16, n)
        las.return_number = np.minimum(RNG.integers(1, 16, n), nr)
        las.number_of_returns = nr
        las.classification = RNG.integers(0, 256, n)
        las.synthetic = RNG.random(n) < 0.1
        las.key_point = RNG.random(n) < 0.05
        las.withheld = RNG.random(n) < 0.02
        las.overlap = RNG.random(n) < 0.2
        las.scanner_channel = RNG.integers(0, 4, n)
        las.scan_angle = RNG.integers(-30000, 30001, n)
    else:
        nr = RNG.integers(1, 8, n)
        las.return_number = np.minimum(RNG.integers(1, 8, n), nr)
        las.number_of_returns = nr
        las.classification = RNG.integers(0, 32, n)
        las.synthetic = RNG.random(n) < 0.1
        las.key_point = RNG.random(n) < 0.05
        las.withheld = RNG.random(n) < 0.02
        las.scan_angle_rank = RNG.integers(-90, 91, n)
    las.scan_direction_flag = RNG.integers(0, 2, n)
    las.edge_of_flight_line = RNG.integers(0, 2, n)
    las.user_data = RNG.integers(0, 256, n)
    las.point_source_id = RNG.integers(0, 65536, n)
    if "gps_time" in las.point_format.dimension_names:
        las.gps_time = 3e5 + np.sort(RNG.random(n)) * 1000
    for c in ("red", "green", "blue", "nir"):
        if c in las.point_format.dimension_names:
            las[c] = RNG.integers(0, 65536, n)
    if "wavepacket_index" in las.point_format.dimension_names:
        las.wavepacket_index = RNG.integers(1, 3, n)
        las.wavepacket_offset = RNG.integers(0, 10**6, n)
        las.wavepacket_size = RNG.integers(0, 1000, n)
        las.return_point_wave_location = RNG.random(n).astype(np.float32)
        las.x_t = RNG.random(n).astype(np.float32)
        las.y_t = RNG.random(n).astype(np.float32)
        las.z_t = RNG.random(n).astype(np.float32)
    return las


def set_crs_wkt(las, epsg_or_wkt):
    w = wkt_of(epsg_or_wkt) if isinstance(epsg_or_wkt, int) else epsg_or_wkt
    las.header.global_encoding.wkt = True
    las.header.vlrs.append(laspy.VLR("LASF_Projection", 2112, "OGC WKT", w.encode() + b"\0"))


def set_crs_geokeys(las, data: bytes, extra_vlrs=()):
    las.header.vlrs.append(laspy.VLR("LASF_Projection", 34735, "GeoKeyDirectoryTag", data))
    for v in extra_vlrs:
        las.header.vlrs.append(v)


def write(las, path):
    las.write(path)


def patch_bbox(path, mins, maxs):
    with open(path, "r+b") as f:
        f.seek(179)
        f.write(struct.pack("<6d", maxs[0], mins[0], maxs[1], mins[1], maxs[2], mins[2]))


def main(out: str) -> None:
    os.makedirs(out, exist_ok=True)
    only = set(sys.argv[2:])
    # 1) every point format, located in Freiburg (EPSG:25832)
    for pf in range(11):
        ver = "1.2" if pf <= 3 else ("1.3" if pf in (4, 5) else "1.4")
        las = make(pf, ver)
        if pf >= 6:
            set_crs_wkt(las, 25832)
        else:
            set_crs_geokeys(las, proj_geokeys(25832))
        write(las, os.path.join(out, f"pf{pf}_utm.{'laz' if pf % 2 else 'las'}"))
    # LAS 1.4 with a legacy point format
    las = make(3, "1.4")
    set_crs_geokeys(las, proj_geokeys(25832))
    write(las, os.path.join(out, "pf3_v14.laz"))
    # 2) extra bytes of every type + scaled / no_data variants
    eb = [laspy.ExtraBytesParams(name=f"eb_t{t}", type=np.dtype(dt), description=f"type {t}")
          for t, dt in [(1, "u1"), (2, "i1"), (3, "u2"), (4, "i2"), (5, "u4"), (6, "i4"), (7, "u8"), (8, "i8"), (9, "f4"), (10, "f8")]]
    eb.append(laspy.ExtraBytesParams(name="eb_scaled", type=np.dtype("i2"), description="scaled short",
                                     scales=np.array([0.01]), offsets=np.array([5.0])))
    eb.append(laspy.ExtraBytesParams(name="eb_nodata_i4", type=np.dtype("i4"), description="int nodata",
                                     no_data=np.array([-9999])))
    eb.append(laspy.ExtraBytesParams(name="eb_nodata_f8", type=np.dtype("f8"), description="dbl nodata",
                                     no_data=np.array([-9999.0])))
    las = make(6, "1.4", extra=eb)
    las.eb_t1 = RNG.integers(0, 256, N)
    las.eb_t2 = RNG.integers(-128, 128, N)
    las.eb_t3 = RNG.integers(0, 65536, N)
    las.eb_t4 = RNG.integers(-32768, 32768, N)
    las.eb_t5 = RNG.integers(0, 2**32, N, dtype=np.uint64)  # > 2^31 wraps in rlas
    las.eb_t6 = RNG.integers(-2**31, 2**31, N)
    las.eb_t7 = RNG.integers(0, 2**63, N, dtype=np.uint64)
    las.eb_t8 = RNG.integers(-2**40, 2**40, N)
    las.eb_t9 = RNG.normal(0, 100, N).astype(np.float32)
    las.eb_t10 = RNG.normal(0, 1e6, N)
    las.eb_scaled = RNG.normal(0, 50, N)
    v = RNG.integers(-1000, 1000, N)
    v[RNG.random(N) < 0.1] = -9999
    las.eb_nodata_i4 = v
    d = RNG.normal(0, 10, N)
    d[RNG.random(N) < 0.1] = -9999.0
    las.eb_nodata_f8 = d
    set_crs_wkt(las, 25832)
    write(las, os.path.join(out, "eb_all_types.laz"))
    # extra bytes on a legacy format (PF3) with LAS 1.2
    las = make(3, "1.2", extra=[laspy.ExtraBytesParams(name="Amplitude", type=np.dtype("f4")),
                                laspy.ExtraBytesParams(name="Deviation", type=np.dtype("u2"))])
    las.Amplitude = RNG.normal(20, 5, N).astype(np.float32)
    las.Deviation = RNG.integers(0, 100, N)
    set_crs_geokeys(las, proj_geokeys(25832))
    write(las, os.path.join(out, "eb_pf3.las"))
    # 3) local coordinates without CRS -> fallback shift
    las = make(1, "1.2", x0=0.0, y0=0.0, z0=0.0)
    write(las, os.path.join(out, "local_nocrs.las"))
    # 1214-like: no CRS, large coordinates, offset near the data -> int32 wrap after the shift
    las = make(3, "1.2", x0=508843.747, y0=2782974.693, z0=-20.0, scale=(0.00025, 0.00025, 0.00025),
               offset=(509000.0, 2783000.0, 0.0))
    set_crs_geokeys(las, geokeys((1024, 0, 1, 1), (3072, 0, 1, 32767), (3075, 0, 1, 1), (3082, 34736, 1, 0)),
                    [laspy.VLR("LASF_Projection", 34736, "GeoDoubleParamsTag", struct.pack("<d", 500000.0)),
                     laspy.VLR("LASF_Projection", 34737, "GeoAsciiParamsTag", b"WGS 84 / UTM zone 17N|\0")])
    write(las, os.path.join(out, "userdefined_32767_wrap.las"))
    # 4) geographic degrees (WKT EPSG:4326)
    las = make(6, "1.4", x0=7.85, y0=47.99, z0=250.0, extent=0.0005, scale=(1e-7, 1e-7, 0.001), offset=(7.0, 47.0, 0.0))
    set_crs_wkt(las, 4326)
    write(las, os.path.join(out, "geographic_4326.laz"))
    # 5) header bbox not matching the points
    las = make(1, "1.2")
    set_crs_geokeys(las, proj_geokeys(25832))
    p = os.path.join(out, "bbox_wrong.las")
    write(las, p)
    patch_bbox(p, (413001.0, 5318001.0, 260.0), (413010.0, 5318010.0, 265.0))
    # 6) > 1e7 points
    las = make(1, "1.2", n=12_000_000, extent=300.0)
    set_crs_geokeys(las, proj_geokeys(25832))
    write(las, os.path.join(out, "big_12M.laz"))
    # 7) at sea (North Sea, EPSG:32631) -> land check fails -> fallback
    las = make(1, "1.2", x0=520000.0, y0=6000000.0, z0=0.0)
    set_crs_geokeys(las, proj_geokeys(32631))
    write(las, os.path.join(out, "ocean_32631.las"))
    # 8) only GeographicTypeGeoKey (2048) -> lidR sees no CRS
    las = make(1, "1.2")
    set_crs_geokeys(las, geokeys((1024, 0, 1, 2), (2048, 0, 1, 4326)))
    write(las, os.path.join(out, "geokey_2048_only.las"))
    # 9) WKT bit set, empty WKT VLR, valid GeoKeys (1920 pattern)
    las = make(6, "1.4", x0=257037.598, y0=6058601.701, z0=0.0)
    las.header.global_encoding.wkt = True
    set_crs_geokeys(las, proj_geokeys(28356))
    las.header.vlrs.append(laspy.VLR("LASF_Projection", 2112, "OGC WKT", b""))
    write(las, os.path.join(out, "wkt_bit_empty_wkt.laz"))
    # 10) integer sum beyond int32 (Intensity of 50k points ~ 1.6e9 .. 3.2e9)
    las = make(0, "1.2")
    las.intensity = RNG.integers(60000, 65536, N)
    set_crs_geokeys(las, proj_geokeys(25832))
    write(las, os.path.join(out, "intensity_overflow.las"))
    # 11) southern hemisphere, Sydney (EPSG:28356)
    las = make(7, "1.4", x0=334000.0, y0=6252000.0, z0=20.0)
    set_crs_wkt(las, 28356)
    write(las, os.path.join(out, "sydney_28356.laz"))
    # 12) EPSG:4326 declared, UTM coordinates (implausible hull)
    las = make(1, "1.2")
    set_crs_geokeys(las, geokeys((1024, 0, 1, 2), (3072, 0, 1, 4326)))
    write(las, os.path.join(out, "epsg4326_utm_coords.las"))
    # 13) WKT in an EVLR only
    las = make(6, "1.4")
    las.header.global_encoding.wkt = True
    las.evlrs = laspy.vlrs.vlrlist.VLRList([laspy.VLR("LASF_Projection", 2112, "OGC WKT", wkt_of(25832).encode() + b"\0")])
    write(las, os.path.join(out, "wkt_in_evlr.las"))
    # 14) text area + unknown VLRs (dropped by rlas) + classification lookup
    las = make(1, "1.2")
    set_crs_geokeys(las, proj_geokeys(25832),
                    [laspy.VLR("LASF_Spec", 3, "Text Area Description", b"hello from the synthetic corpus"),
                     laspy.VLR("RIEGL LMS", 1, "some vendor record", b"\1\2\3\4"),
                     laspy.VLR("LASF_Spec", 0, "Classification", bytes(16 * 256))])
    write(las, os.path.join(out, "vlrs_misc.las"))
    # 15) scale factor not accepted by rlas (0.002) -> R stops while writing
    las = make(1, "1.2", scale=(0.002, 0.002, 0.002))
    set_crs_geokeys(las, proj_geokeys(25832))
    write(las, os.path.join(out, "scale_0002.las"))
    # 16) DHDN / GK3 (needs the BETA2007 grid) and Swiss LV95
    las = make(1, "1.2", x0=3413000.0, y0=5318000.0)
    set_crs_geokeys(las, proj_geokeys(31467))
    write(las, os.path.join(out, "dhdn_31467.las"))
    las = make(6, "1.4", x0=2682343.0, y0=1251239.0, z0=400.0)
    set_crs_wkt(las, 2056)
    write(las, os.path.join(out, "lv95_2056.laz"))
    # 17) WKT1 with TOWGS84 (SYSSIFOSS-like) on PF1
    w = ('PROJCS["ETRS89 / UTM zone 32N",GEOGCS["ETRS89",DATUM["European_Terrestrial_Reference_System_1989",'
         'SPHEROID["GRS 1980",6378137,298.257222101],TOWGS84[0,0,0,0,0,0,0]],PRIMEM["Greenwich",0],'
         'UNIT["degree",0.0174532925199433]],PROJECTION["Transverse_Mercator"],PARAMETER["latitude_of_origin",0],'
         'PARAMETER["central_meridian",9],PARAMETER["scale_factor",0.9996],PARAMETER["false_easting",500000],'
         'PARAMETER["false_northing",0],UNIT["metre",1]]')
    las = make(1, "1.4")
    set_crs_wkt(las, w)
    write(las, os.path.join(out, "towgs84_wkt.laz"))
    # 18) a few hundred points on a regular grid (collinear hull points, duplicates)
    las = make(2, "1.2", n=900)
    gx, gy = np.meshgrid(np.arange(30), np.arange(30))
    las.x = 413000.0 + gx.ravel().astype(float)
    las.y = 5318000.0 + gy.ravel().astype(float)
    las.z = 250.0 + (gx.ravel() % 3)
    set_crs_geokeys(las, proj_geokeys(25832))
    write(las, os.path.join(out, "grid_collinear.las"))


if __name__ == "__main__":
    main(sys.argv[1])
