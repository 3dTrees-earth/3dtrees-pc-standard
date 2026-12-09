"""Header defects that 1.3.0 repairs instead of failing (corrupt mikro files, 9 Dec 2026)."""
import glob
import json
import struct

import laspy
import numpy as np

from conftest import make_las, run_tool


def _output(out):
    return laspy.read(glob.glob(str(out / "*.laz"))[0])


def test_a_plain_las_file_with_a_leftover_laszip_record_is_read_uncompressed(tmp_path):
    vlr = laspy.VLR("laszip encoded", 22204, "lazrs", b"\0" * 52)
    p = make_las(tmp_path / "in.las", vlrs=[vlr])
    out = tmp_path / "o"
    assert run_tool(p, out) == 0
    assert len(_output(out).points) == 2000


def test_two_extra_bytes_fields_with_one_name_are_numbered(tmp_path):
    h = laspy.LasHeader(point_format=6, version="1.4")
    h.add_extra_dims([laspy.ExtraBytesParams("deviation", "f4"), laspy.ExtraBytesParams("other", "f4")])
    h.offsets = [413000.0, 5318000.0, 250.0]
    h.scales = [0.001] * 3
    h.vlrs.append(laspy.VLR("LASF_Projection", 2112, "OGC WKT",
                            b'PROJCS["WGS 84 / UTM zone 32N",GEOGCS["WGS 84",DATUM["WGS_1984",SPHEROID["WGS 84",6378137,298.257223563]],PRIMEM["Greenwich",0],UNIT["degree",0.0174532925199433]],PROJECTION["Transverse_Mercator"],PARAMETER["latitude_of_origin",0],PARAMETER["central_meridian",9],PARAMETER["scale_factor",0.9996],PARAMETER["false_easting",500000],PARAMETER["false_northing",0],UNIT["metre",1],AUTHORITY["EPSG","32632"]]\0'))
    las = laspy.LasData(h)
    las.x = 413000.0 + np.arange(100.0)
    las.y = 5318000.0 + np.arange(100.0)
    las.z = np.full(100, 250.0)
    las.deviation = np.full(100, 1.5, np.float32)
    las.other = np.full(100, 2.5, np.float32)
    las.return_number = np.ones(100, np.uint8)
    las.number_of_returns = np.ones(100, np.uint8)
    p = tmp_path / "in.las"
    las.write(str(p))
    data = bytearray(p.read_bytes())
    pos = struct.unpack_from("<H", data, 94)[0]
    for _ in range(struct.unpack_from("<I", data, 100)[0]):
        rid, length = struct.unpack_from("<HH", data, pos + 18)
        if rid == 4:
            first = pos + 54
            data[first + 192 + 4:first + 192 + 36] = data[first + 4:first + 36]
        pos += 54 + length
    p.write_bytes(bytes(data))
    out = tmp_path / "o"
    assert run_tool(p, out) == 0
    result = _output(out)
    assert list(result.point_format.extra_dimension_names) == ["deviation", "deviation_2"]
    assert float(result["deviation"][0]) == 1.5 and float(result["deviation_2"][0]) == 2.5
    notes = json.dumps(json.load(open(glob.glob(str(out / "*.json"))[0])))
    assert "deviation_2" in notes
