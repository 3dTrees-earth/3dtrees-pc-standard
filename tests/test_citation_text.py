"""GeoTIFF citation text without a key pointing to it (mikro_geoascii_only, the 1214 pattern)."""
import glob
import json
import struct

import laspy

from conftest import geokeys, make_las, run_tool


def _crs(tmp_path, keys, ascii_text):
    vlrs = [laspy.VLR("LASF_Projection", 34735, "GeoKeys", geokeys(*keys)),
            laspy.VLR("LASF_Projection", 34737, "GeoAscii", ascii_text.encode() + b"\0")]
    p = make_las(tmp_path / "in.las", epsg=None, vlrs=vlrs)
    out = tmp_path / "o"
    assert run_tool(p, out) == 0
    return json.load(open(glob.glob(str(out / "*.json"))[0]))["crs"]


def test_epsg_code_in_the_ascii_params_is_read(tmp_path):
    crs = _crs(tmp_path, [(1024, 0, 1, 1)], "EPSG:25832")
    assert crs["source"] == "file_citation" and crs["epsg"] == 25832


def test_incomplete_user_defined_projection_takes_the_citation_name(tmp_path):
    # 1214 pattern: 3072 = 32767, only a false easting, the text names the zone.
    keys = [(1024, 0, 1, 1), (3072, 0, 1, 32767), (3075, 0, 1, 1), (3082, 34736, 1, 0)]
    vlrs_doubles = struct.pack("<d", 500000.0)
    vlrs = [laspy.VLR("LASF_Projection", 34735, "GeoKeys", geokeys(*keys)),
            laspy.VLR("LASF_Projection", 34736, "GeoDoubles", vlrs_doubles),
            laspy.VLR("LASF_Projection", 34737, "GeoAscii", b"ETRS89 / UTM zone 32N|\0")]
    p = make_las(tmp_path / "in.las", epsg=None, vlrs=vlrs)
    out = tmp_path / "o"
    assert run_tool(p, out) == 0
    crs = json.load(open(glob.glob(str(out / "*.json"))[0]))["crs"]
    assert crs["epsg"] == 25832


def test_a_citation_that_names_no_crs_stays_local(tmp_path):
    crs = _crs(tmp_path, [(1024, 0, 1, 1), (3072, 0, 1, 32767), (2048, 0, 1, 32767)], "unknown|")
    assert crs["source"] == "local"
