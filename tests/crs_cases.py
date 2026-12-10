"""CRS record cases seen in production uploads, as tiny synthetic LAS files.

Cases A-I3 are Janusch's SmartTile CRS check cases (19 Nov 2026, make_cases.py, make_compound*.py,
make_negative.py, make_3950.py); R0 is the 4597 (Rio Tambor) upload pattern, R1 and R2 what 1.2.1 wrote for it
(with the EPSG:4978 WKT, and with the 32616 GeoKeys only). Used by
tests/test_crs_cases.py and compare/run_crs_cases.py.
"""
from __future__ import annotations

import struct

import laspy
import numpy as np
import pyproj

X0, Y0, Z0 = 437000.0, 5342000.0, 300.0  # UTM 32N, southern Germany
ORIGINS = {"utm": (X0, Y0, Z0), "utm16": (553700.0, 1658300.0, 400.0),  # UTM 16N, Honduras
           "zero": (0.0, 0.0, 0.0)}

WKT_3AXIS = (
    'PROJCS["ETRS89 / UTM zone 32N",GEOGCS["ETRS89",DATUM["European_Terrestrial_Reference_System_1989",'
    'SPHEROID["GRS 1980",6378137,298.257222101,AUTHORITY["EPSG","7019"]],AUTHORITY["EPSG","6258"]],'
    'PRIMEM["Greenwich",0,AUTHORITY["EPSG","8901"]],UNIT["degree",0.0174532925199433,AUTHORITY["EPSG","9122"]],'
    'AUTHORITY["EPSG","4258"]],PROJECTION["Transverse_Mercator"],PARAMETER["latitude_of_origin",0],'
    'PARAMETER["central_meridian",9],PARAMETER["scale_factor",0.9996],PARAMETER["false_easting",500000],'
    'PARAMETER["false_northing",0],UNIT["metre",1,AUTHORITY["EPSG","9001"]],AXIS["Easting",EAST],'
    'AXIS["Northing",NORTH],AXIS["Height",UP]]')
WKT_COMPOUND = pyproj.CRS("EPSG:25832+7837").to_wkt("WKT1_GDAL")
WKT_COMPOUND_NOAUTH = (WKT_COMPOUND.replace(',AUTHORITY["EPSG","7837"]', '')
                       .replace(',AUTHORITY["EPSG","1170"]', ''))
WKT_COMPOUND_WKT2 = pyproj.CRS("EPSG:25832+7837").to_wkt("WKT2_2019")
WKT_25832 = pyproj.CRS.from_epsg(25832).to_wkt("WKT1_GDAL")
WKT_TOWGS84 = WKT_COMPOUND.replace('AUTHORITY["EPSG","6258"]', 'TOWGS84[0,0,0,0,0,0,0],AUTHORITY["EPSG","6258"]')
WKT_GEOID = WKT_COMPOUND.replace(
    'VERT_DATUM["Deutsches Haupthoehennetz 2016",2005,',
    'VERT_DATUM["Deutsches Haupthoehennetz 2016",2005,EXTENSION["PROJ4_GRIDS","de_bkg_gcg2016.tif"],')
WKT_LASTOOLS = (
    'COMPD_CS["ETRS89 / UTM zone 32N + DHHN2016 height",PROJCS["ETRS89 / UTM zone 32N",GEOGCS["ETRS89",'
    'DATUM["European_Terrestrial_Reference_System_1989",SPHEROID["GRS 1980",6378137,298.257222101]],PRIMEM["Greenwich",0],'
    'UNIT["degree",0.0174532925199433]],PROJECTION["Transverse_Mercator"],PARAMETER["latitude_of_origin",0],'
    'PARAMETER["central_meridian",9],PARAMETER["scale_factor",0.9996],PARAMETER["false_easting",500000],'
    'PARAMETER["false_northing",0],UNIT["metre",1],AXIS["Easting",EAST],AXIS["Northing",NORTH]],'
    'VERT_CS["DHHN2016 height",VERT_DATUM["Deutsches Haupthoehennetz 2016",2005],UNIT["metre",1],AXIS["Up",UP]]]')
WKT_3D_UTM32 = pyproj.CRS.from_epsg(32632).to_3d().to_wkt()
WKT_4978 = pyproj.CRS.from_epsg(4978).to_wkt("WKT1_GDAL")

# id: (real datasets, CRS meant, wkt, geokeys [(key, value)], global encoding, scale, coordinates, expected 1.3.0)
# expected: (EPSG of the output horizontal CRS or "local", vertical EPSG or None, coordinates unchanged)
CASES = {
    "A": ("", "25832+7837", WKT_COMPOUND, [(3072, 25832), (3076, 9001), (4096, 7837), (4099, 9001)], 16, 1e-3, "utm"),
    "B": ("", "25832+7837", WKT_COMPOUND, [], 16, 1e-3, "utm"),
    "C": ("", "25832", WKT_25832, [(3072, 25832), (3076, 9001)], 16, 1e-3, "utm"),
    "D": ("SYSSIFOSS 4630 4641 4646 4649 4652 4656 4665 (with GeoKeys)", "25832", WKT_3AXIS,
          [(3072, 25832), (3076, 9001)], 16, 1e-3, "utm"),
    "E": ("SYSSIFOSS 4630 4641 4646 4649 4652 4656 4665 (WKT only)", "25832", WKT_3AXIS, [], 16, 1e-3, "utm"),
    "F1": ("4697 4698 (plain WKT)", "25832+7837", WKT_COMPOUND, [(3072, 25832), (4096, 7837)], 1, 1e-4, "utm"),
    "F2": ("", "25832+7837", WKT_COMPOUND, [(3072, 25832), (4096, 7837)], 17, 1e-4, "utm"),
    "F3": ("", "25832+7837", WKT_COMPOUND_NOAUTH, [(3072, 25832), (4096, 7837)], 1, 1e-4, "utm"),
    "F4": ("", "25832+7837", WKT_COMPOUND_WKT2, [(3072, 25832), (4096, 7837)], 1, 1e-4, "utm"),
    "F5": ("", "25832+7837", None, [(3072, 25832), (4096, 7837)], 1, 1e-4, "utm"),
    "G1": ("4697 4698 (TOWGS84 variant)", "25832+7837", WKT_TOWGS84, [(3072, 25832), (4096, 7837)], 1, 1e-4, "utm"),
    "G2": ("", "25832+7837", WKT_LASTOOLS, [(3072, 25832), (4096, 7837)], 1, 1e-4, "utm"),
    "G3": ("4697 4698 (geoid grid variant)", "25832+7837", WKT_GEOID, [(3072, 25832), (4096, 7837)], 1, 1e-4, "utm"),
    "H1": ("negative: WKT DHHN2016, GeoKeys DHHN92", "25832+7837 (WKT) vs 25832+5783 (GeoKeys)", WKT_TOWGS84,
           [(3072, 25832), (4096, 5783)], 1, 1e-4, "utm"),
    "H2": ("negative: WKT UTM 32N, GeoKeys UTM 33N", "25832+7837 (WKT) vs 25833+7837 (GeoKeys)", WKT_TOWGS84,
           [(3072, 25833), (4096, 7837)], 1, 1e-4, "utm"),
    "I1": ("", "32632 + ellipsoidal height", WKT_3D_UTM32, [], 0, 1e-3, "utm"),
    "I2": ("3950", "32632 + ellipsoidal height", WKT_3D_UTM32, [(3072, 32632)], 0, 1e-3, "utm"),
    "I3": ("negative: 3D WKT UTM 32N, GeoKeys UTM 33N", "32632 (WKT) vs 32633 (GeoKeys)", WKT_3D_UTM32,
           [(3072, 32633)], 0, 1e-3, "utm"),
    "R0": ("4597 Rio Tambor (upload: WKT bit set, no WKT record)", "32616", None,
           [(3072, 32616), (3076, 9001)], 16, 1e-3, "utm16"),
    "R1": ("4597 Rio Tambor (as written by 1.2.1)", "32616, but the points were moved to 0,0,0",
           WKT_4978, [(3072, 32616), (3076, 9001)], 16, 1e-3, "zero"),
    "R2": ("4597 Rio Tambor (1.2.1 output, GeoKeys only)", "32616, but the points were moved to 0,0,0", None,
           [(3072, 32616), (3076, 9001)], 0, 1e-3, "zero"),
}


def geokey_vlr(keys):
    keys = [(1024, 0, 1, 1), (1025, 0, 1, 1)] + [(k, 0, 1, v) for k, v in keys]
    data = struct.pack("<4H", 1, 1, 0, len(keys)) + b"".join(struct.pack("<4H", *k) for k in keys)
    return laspy.VLR("LASF_Projection", 34735, "GeoKeyDirectoryTag", data)


def build(case_id, path, n=3000, seed=0):
    """Write case `case_id` as LAS 1.2 point format 1 and return the path."""
    _, _, wkt, keys, ge, scale, coords = CASES[case_id]
    rng = np.random.default_rng(seed)
    x0, y0, z0 = ORIGINS[coords]
    h = laspy.LasHeader(point_format=1, version="1.2")
    h.scales = np.array([scale] * 3)
    h.offsets = np.array([np.floor(x0), np.floor(y0), 0.0])
    if wkt is not None:
        h.vlrs.append(laspy.VLR("LASF_Projection", 2112, "OGC WKT", wkt.encode() + b"\0"))
    if keys:
        h.vlrs.append(geokey_vlr(keys))
    las = laspy.LasData(h)
    las.x = x0 + rng.uniform(0, 60, n)
    las.y = y0 + rng.uniform(0, 60, n)
    las.z = z0 + rng.uniform(0, 25, n)
    las.intensity = rng.integers(0, 60000, n).astype(np.uint16)
    las.return_number = np.ones(n, dtype=np.uint8)
    las.number_of_returns = np.ones(n, dtype=np.uint8)
    las.gps_time = np.sort(rng.uniform(1e8, 1e8 + 100, n))
    las.write(str(path))
    with open(path, "r+b") as f:  # global encoding exactly as in the real files (laspy sets bits on its own)
        f.seek(6)
        f.write(struct.pack("<H", ge))
    return str(path)
