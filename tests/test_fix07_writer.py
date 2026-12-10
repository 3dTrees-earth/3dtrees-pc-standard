"""Fix 7 (3DT-2840, 3DT-1972): LAS 1.4 writer with exact values and a read-back check."""
import os
import struct

import laspy
import numpy as np
import pytest

from conftest import make_las, run_tool


def run(p, tmp_path, *extra):
    out = tmp_path / "o"
    assert run_tool(p, out, *extra) == 0
    name = os.path.basename(p).rsplit(".", 1)[0]
    return laspy.read(out / f"{name}.laz"), open(out / f"{name}.log.jsonl").read()


@pytest.mark.parametrize("pf_in,pf_out", [(0, 6), (1, 6), (2, 7), (3, 7), (6, 6), (7, 7), (8, 8)])
def test_point_format_mapping_and_version(tmp_path, pf_in, pf_out):
    p = make_las(tmp_path / "a.las", pf=pf_in, version="1.4" if pf_in >= 6 else "1.2")
    b, _ = run(p, tmp_path)
    assert str(b.header.version) == "1.4" and b.header.point_format.id == pf_out
    assert b.header.global_encoding.wkt
    vlrs = [(v.user_id, v.record_id) for v in b.header.vlrs]
    assert ("LASF_Projection", 2112) in vlrs and ("LASF_Projection", 34735) not in vlrs


def test_nir_kept(tmp_path):
    p = make_las(tmp_path / "a.las", pf=8, version="1.4")
    a = laspy.read(p)
    a.nir = np.arange(len(a.points)) % 65536
    a.write(p)
    b, _ = run(p, tmp_path)
    assert np.array_equal(np.asarray(b.nir), np.asarray(a.nir))


def test_scan_angle_exact(tmp_path):
    p = make_las(tmp_path / "a.las", pf=6, version="1.4", n=5000)
    a = laspy.read(p)
    a.scan_angle = np.arange(-2500, 2500, dtype=np.int16)
    a.write(p)
    b, _ = run(p, tmp_path)
    assert np.array_equal(np.asarray(b.points.array["scan_angle"]), np.asarray(a.points.array["scan_angle"]))


def test_uint32_extra_bytes_kept(tmp_path):
    h = laspy.LasHeader(point_format=6, version="1.4")
    h.add_extra_dim(laspy.ExtraBytesParams(name="big", type=np.dtype("u4")))
    a = laspy.LasData(h)
    a.x = 413000 + np.arange(100) * 0.1
    a.y = 5318000 + np.arange(100) * 0.1
    a.z = np.full(100, 250.0)
    a.big = np.full(100, 3_000_000_000, dtype=np.uint32)
    import pyproj
    a.header.add_crs(pyproj.CRS.from_epsg(25832))
    p = tmp_path / "a.las"
    a.write(p)
    b, _ = run(p, tmp_path)
    assert np.all(np.asarray(b.big) == 3_000_000_000)


def test_flags_written_correctly_when_they_change_late(tmp_path):
    p = make_las(tmp_path / "a.las", pf=1, n=3000)
    a = laspy.read(p)
    w = np.zeros(3000, dtype=bool)
    w[2500:] = True
    a.withheld = w
    a.write(p)
    b, _ = run(p, tmp_path)
    assert np.array_equal(np.asarray(b.withheld).astype(bool), w)


def test_array_extra_bytes_split_and_undocumented_dropped(tmp_path):
    p = make_las(tmp_path / "a.las", pf=1, n=500)
    a = laspy.read(p)
    raw = bytes(a.points.array.tobytes())
    n, rl = 500, a.header.point_format.size
    # rebuild with 6 + 4 extra bytes per point: a type-14 array (3 x uint16) and 4 undocumented bytes
    rec = np.frombuffer(raw, dtype=np.uint8).reshape(n, rl)
    extra = np.zeros((n, 10), dtype=np.uint8)
    extra[:, 0:6] = np.frombuffer(np.tile(np.array([1, 2, 3], dtype="<u2"), n).tobytes(), np.uint8).reshape(n, 6)
    data = np.hstack([rec, extra])
    eb = bytearray(192 * 2)
    eb[2] = 23  # 3 x unsigned short (deprecated array type)
    eb[4:7] = b"rgb"
    eb[192 + 2] = 0
    eb[192 + 3] = 4  # undocumented, 4 bytes
    eb[192 + 4:192 + 8] = b"junk"
    with open(p, "rb") as f:
        head = bytearray(f.read(a.header.offset_to_point_data))
    vlr = struct.pack("<H16sHH32s", 0, b"LASF_Spec", 4, len(eb), b"") + bytes(eb)
    struct.pack_into("<I", head, 96, len(head) + len(vlr))
    struct.pack_into("<I", head, 100, struct.unpack_from("<I", head, 100)[0] + 1)
    struct.pack_into("<H", head, 105, rl + 10)
    with open(p, "wb") as f:
        f.write(bytes(head) + vlr + data.tobytes())
    b, log = run(p, tmp_path)
    names = [d.name for d in b.point_format.extra_dimensions]
    assert names == ["rgb_0", "rgb_1", "rgb_2"]
    assert list(np.asarray(b.rgb_2)[:3]) == [3, 3, 3]
    assert "split into 3 scalar fields" in log and "Undocumented extra bytes" in log


def test_return_numbers_clamped(tmp_path):
    p = make_las(tmp_path / "a.las", pf=1, n=100)
    a = laspy.read(p)
    a.return_number = np.full(100, 3, dtype=np.uint8)
    a.number_of_returns = np.full(100, 2, dtype=np.uint8)
    a.write(p)
    b, log = run(p, tmp_path)
    assert np.all(np.asarray(b.return_number) == 2)
    assert "100 points had return numbers outside 1..n" in log


def test_gps_bit_by_content(tmp_path):
    p = make_las(tmp_path / "a.las", pf=1, n=100)
    a = laspy.read(p)
    a.gps_time = np.linspace(-5e8, -4e8, 100)  # adjusted standard GPS time
    a.write(p)
    b, _ = run(p, tmp_path)
    assert b.header.global_encoding.gps_time_type


def test_scale_offset_kept_and_coordinates_identical(tmp_path):
    p = make_las(tmp_path / "a.las", scale=(0.0003, 0.0003, 0.0003))
    a = laspy.read(p)
    b, _ = run(p, tmp_path)
    assert tuple(b.header.scales) == tuple(a.header.scales)
    assert np.array_equal(np.asarray(a.points.array["X"]), np.asarray(b.points.array["X"]))
