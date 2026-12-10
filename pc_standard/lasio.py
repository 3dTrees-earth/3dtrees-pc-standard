"""LAS/LAZ reading and writing with the semantics of rlas 1.9.5 / LASlib.

Reading decodes raw point records into the columns that ``rlas::read.las``
returns (names, R types, order).  Writing reproduces ``rlas::write.las``
(LASlib ``LASwriter``): which header fields are copied from the R header,
which VLRs survive, how doubles are quantised back to integers, and how the
header inventory (counts, bounding box) is recomputed from the written points.
"""
from __future__ import annotations

import io
import os
import struct
from dataclasses import dataclass, field
from typing import Iterator

import numpy as np

LASZIP_USER_ID = "laszip encoded"
LASZIP_RECORD_ID = 22204

# base record length of each point data format
BASE_RECORD_LENGTH = {0: 20, 1: 28, 2: 26, 3: 34, 4: 57, 5: 63, 6: 30, 7: 36, 8: 38, 9: 59, 10: 67}
HAS_GPS = {1, 3, 4, 5, 6, 7, 8, 9, 10}
HAS_RGB = {2, 3, 5, 7, 8, 10}
HAS_NIR = {8, 10}
HAS_WAVE = {4, 5, 9, 10}

# rlas extra-bytes element sizes by 1-based LAS data type
EB_SIZE = {1: 1, 2: 1, 3: 2, 4: 2, 5: 4, 6: 4, 7: 8, 8: 8, 9: 4, 10: 8}
EB_NUMPY = {1: "<u1", 2: "<i1", 3: "<u2", 4: "<i2", 5: "<u4", 6: "<i4", 7: "<u8", 8: "<i8", 9: "<f4", 10: "<f8"}


def _cstr(b: bytes) -> str:
    i = b.find(b"\0")
    if i >= 0:
        b = b[:i]
    return b.decode("latin-1")


@dataclass
class VLR:
    user_id: str
    record_id: int
    description: str
    data: bytes
    reserved: int = 0
    extended: bool = False


@dataclass
class ExtraByte:
    """One extra-bytes description as rlas exposes it in the R header."""
    reserved: int
    data_type: float  # R numeric/integer; the hot-fix may set 6 or 10
    options: int
    name: str
    description: str
    scale: float | None = None
    offset: float | None = None
    no_data: float | None = None
    min: float | None = None
    max: float | None = None
    start: int = 0  # byte start inside the point record (reading)
    raw_type: int = 0  # 1-based LAS type as stored in the file
    nd_raw: bytes = b""  # raw 8-byte no_data field


@dataclass
class LasHeader:
    path: str
    version_major: int
    version_minor: int
    file_source_id: int
    global_encoding: int
    guid: bytes
    system_identifier: str
    generating_software: str
    creation_day: int
    creation_year: int
    header_size: int
    offset_to_point_data: int
    n_vlrs: int
    point_format: int
    compressed: bool
    record_length: int
    point_count: int
    scale: tuple[float, float, float]
    offset: tuple[float, float, float]
    maxs: tuple[float, float, float]
    mins: tuple[float, float, float]
    start_of_first_evlr: int = 0
    n_evlrs: int = 0
    vlrs: list[VLR] = field(default_factory=list)
    evlrs: list[VLR] = field(default_factory=list)
    extra_bytes: list[ExtraByte] = field(default_factory=list)
    eb_dropped: list[str] = field(default_factory=list)

    @property
    def extended(self) -> bool:
        # rlas: extended point type <=> point format >= 6
        return self.point_format >= 6

    @property
    def wkt_bit(self) -> bool:
        return bool(self.global_encoding & 0x10)


def read_header(path: str) -> LasHeader:
    with open(path, "rb") as f:
        head = f.read(375)
        if head[:4] != b"LASF":
            raise ValueError(f"{path}: not a LAS/LAZ file")
        (fsid, genc) = struct.unpack_from("<HH", head, 4)
        guid = head[8:24]
        vmaj, vmin = head[24], head[25]
        sysid = _cstr(head[26:58])
        gensw = _cstr(head[58:90])
        cday, cyear, hsize = struct.unpack_from("<HHH", head, 90)
        opd, nvlr = struct.unpack_from("<II", head, 96)
        pfb = head[104]
        reclen = struct.unpack_from("<H", head, 105)[0]
        legacy_n = struct.unpack_from("<I", head, 107)[0]
        sx, sy, sz, ox, oy, oz, maxx, minx, maxy, miny, maxz, minz = struct.unpack_from("<12d", head, 131)
        sevlr = 0
        nevlr = 0
        n = legacy_n
        if vmin >= 4 and hsize >= 375:
            sevlr, nevlr, n14 = struct.unpack_from("<QIQ", head, 235)
            if n14 > 0 or legacy_n == 0:
                n = n14
        pf = pfb & 0x3F
        compressed = bool(pfb & 0x80) or bool(pfb & 0x40)
        hdr = LasHeader(path, vmaj, vmin, fsid, genc, guid, sysid, gensw, cday, cyear, hsize, opd, nvlr,
                        pf, compressed, reclen, n, (sx, sy, sz), (ox, oy, oz), (maxx, maxy, maxz),
                        (minx, miny, minz), sevlr, nevlr)
        f.seek(hsize)
        for _ in range(nvlr):
            vh = f.read(54)
            if len(vh) < 54:
                break
            res, uid, rid, ln, desc = struct.unpack("<H16sHH32s", vh)
            data = f.read(ln)
            hdr.vlrs.append(VLR(_cstr(uid), rid, _cstr(desc), data, res, False))
        if nevlr and sevlr:
            f.seek(sevlr)
            for _ in range(nevlr):
                vh = f.read(60)
                if len(vh) < 60:
                    break
                res, uid, rid, ln, desc = struct.unpack("<H16sHQ32s", vh)
                data = f.read(ln)
                hdr.evlrs.append(VLR(_cstr(uid), rid, _cstr(desc), data, res, True))
    # Some writers drop the compression bit but keep the LASzip VLR, others decompress and keep
    # the VLR. The VLR counts only when the file is too small to hold the points uncompressed.
    if not hdr.compressed and any(v.user_id == LASZIP_USER_ID and v.record_id == LASZIP_RECORD_ID
                                  for v in hdr.vlrs):
        plain_end = hdr.offset_to_point_data + hdr.point_count * hdr.record_length
        hdr.compressed = os.path.getsize(path) < plain_end
    _parse_extra_bytes(hdr)
    return hdr


def _parse_extra_bytes(hdr: LasHeader) -> None:
    """Mimic LASlib attribute parsing + rlas header reader + streamer selection."""
    eb_vlr = None
    for v in hdr.vlrs:
        if v.user_id == "LASF_Spec" and v.record_id == 4:
            eb_vlr = v  # LASlib keeps the last one
    if eb_vlr is None:
        return
    data = eb_vlr.data
    start = BASE_RECORD_LENGTH[hdr.point_format]
    for k in range(len(data) // 192):
        rec = data[k * 192:(k + 1) * 192]
        reserved = struct.unpack_from("<h", rec, 0)[0]
        dtype = rec[2]
        options = rec[3]
        name = _cstr(rec[4:36])
        nd_raw = rec[40:48]
        mn_raw = rec[64:72]
        mx_raw = rec[88:96]
        scale = struct.unpack_from("<d", rec, 112)[0]
        offset = struct.unpack_from("<d", rec, 136)[0]
        desc = rec[160:192]
        dl = 0
        while dl < 32 and desc[dl] != 0:
            dl += 1
        desc_s = desc[:dl].decode("latin-1")
        if dtype == 0:
            # undocumented extra bytes: options = size, dropped by rlas
            hdr.eb_dropped.append(name)
            start += options
            continue
        size = EB_SIZE.get(((dtype - 1) % 10) + 1, 1) * (((dtype - 1) // 10) + 1)
        has_nd, has_min, has_max, has_scale, has_offset = (options & 1, options & 2, options & 4, options & 8, options & 16)
        sc = scale if has_scale else 1.0
        of = offset if has_offset else 0.0
        eb = ExtraByte(reserved, float(dtype), options, name, desc_s, start=start, raw_type=dtype, nd_raw=bytes(nd_raw))
        if has_scale:
            eb.scale = scale
        if has_offset:
            eb.offset = offset
        dt0 = (dtype - 1) % 10
        if dt0 < 8:
            if has_nd:
                eb.no_data = float(struct.unpack("<q", nd_raw)[0])
            if has_min:
                eb.min = struct.unpack("<q", mn_raw)[0] * sc + of
            if has_max:
                eb.max = struct.unpack("<q", mx_raw)[0] * sc + of
        else:
            if has_nd:
                eb.no_data = struct.unpack("<d", nd_raw)[0] * sc + of
            if has_min:
                eb.min = struct.unpack("<d", mn_raw)[0] * sc + of
            if has_max:
                eb.max = struct.unpack("<d", mx_raw)[0] * sc + of
        start += size
        if dtype > 10:
            hdr.eb_dropped.append(name)  # array types: not supported by the rlas streamer
            continue
        # Two fields with one name make the output unreadable (laspy, PDAL): number the repeats.
        taken = {e.name for e in hdr.extra_bytes}
        if eb.name in taken:
            n = 2
            while f"{name}_{n}" in taken:
                n += 1
            eb.name = f"{name}_{n}"
        hdr.extra_bytes.append(eb)


# ---------------------------------------------------------------------------
# column model
# ---------------------------------------------------------------------------
def column_layout(hdr: LasHeader) -> list[tuple[str, str]]:
    """(name, R type) in the order rlas returns them; R type in int/dbl/lgl."""
    pf = hdr.point_format
    ext = pf >= 6
    cols: list[tuple[str, str]] = [("X", "dbl"), ("Y", "dbl"), ("Z", "dbl")]
    if pf in HAS_GPS:
        cols.append(("gpstime", "dbl"))
    cols += [("Intensity", "int"), ("ReturnNumber", "int"), ("NumberOfReturns", "int"),
             ("ScanDirectionFlag", "int"), ("EdgeOfFlightline", "int"), ("Classification", "int")]
    if ext:
        cols.append(("ScannerChannel", "int"))
    cols += [("Synthetic_flag", "lgl"), ("Keypoint_flag", "lgl"), ("Withheld_flag", "lgl")]
    if ext:
        cols.append(("Overlap_flag", "lgl"))
        cols.append(("ScanAngle", "dbl"))
    else:
        cols.append(("ScanAngleRank", "int"))
    cols += [("UserData", "int"), ("PointSourceID", "int")]
    if pf in HAS_RGB:
        cols += [("R", "int"), ("G", "int"), ("B", "int")]
    if pf in HAS_NIR:
        cols.append(("NIR", "int"))
    if pf in HAS_WAVE:
        cols += [("WDPIndex", "int"), ("WDPOffset", "dbl"), ("WDPSize", "int"), ("WDPLocation", "dbl"),
                 ("Xt", "dbl"), ("Yt", "dbl"), ("Zt", "dbl")]
    for eb in hdr.extra_bytes:
        cols.append((eb.name, "int" if eb_is_32bits(eb) else "dbl"))
    return cols


def eb_is_32bits(eb: ExtraByte) -> bool:
    return eb.raw_type <= 6 and not ((eb.options & 8) or (eb.options & 16))


_F32_0006 = np.float32(0.006)


def decode_points(hdr: LasHeader, raw: np.ndarray) -> dict[str, np.ndarray]:
    """Decode an (n, record_length) uint8 array into rlas columns.

    int columns are int32, dbl columns float64 (NaN = NA), lgl columns bool.
    """
    pf = hdr.point_format
    n = raw.shape[0]
    rl = raw.shape[1]
    buf = np.ascontiguousarray(raw).reshape(-1)

    def f(off: int, dt: str) -> np.ndarray:
        return np.ndarray((n,), dtype=np.dtype(dt), buffer=buf, offset=off, strides=(rl,))

    sx, sy, sz = hdr.scale
    ox, oy, oz = hdr.offset
    out: dict[str, np.ndarray] = {}
    Xi, Yi, Zi = f(0, "<i4"), f(4, "<i4"), f(8, "<i4")
    out["X"] = sx * Xi.astype(np.float64) + ox
    out["Y"] = sy * Yi.astype(np.float64) + oy
    out["Z"] = sz * Zi.astype(np.float64) + oz
    out["Intensity"] = f(12, "<u2").astype(np.int32)
    b14 = f(14, "u1")
    b15 = f(15, "u1")
    if pf < 6:
        out["ReturnNumber"] = (b14 & 7).astype(np.int32)
        out["NumberOfReturns"] = ((b14 >> 3) & 7).astype(np.int32)
        out["ScanDirectionFlag"] = ((b14 >> 6) & 1).astype(np.int32)
        out["EdgeOfFlightline"] = ((b14 >> 7) & 1).astype(np.int32)
        out["Classification"] = (b15 & 31).astype(np.int32)
        out["Synthetic_flag"] = ((b15 >> 5) & 1).astype(bool)
        out["Keypoint_flag"] = ((b15 >> 6) & 1).astype(bool)
        out["Withheld_flag"] = ((b15 >> 7) & 1).astype(bool)
        out["ScanAngleRank"] = f(16, "<i1").astype(np.int32)
        out["UserData"] = f(17, "u1").astype(np.int32)
        out["PointSourceID"] = f(18, "<u2").astype(np.int32)
        if pf in (1, 3, 4, 5):
            out["gpstime"] = f(20, "<f8").astype(np.float64)
        rgb_off = {2: 20, 3: 28, 5: 28}.get(pf)
        wave_off = {4: 28, 5: 34}.get(pf)
        nir_off = None
    else:
        out["ReturnNumber"] = (b14 & 15).astype(np.int32)
        out["NumberOfReturns"] = ((b14 >> 4) & 15).astype(np.int32)
        out["Synthetic_flag"] = (b15 & 1).astype(bool)
        out["Keypoint_flag"] = ((b15 >> 1) & 1).astype(bool)
        out["Withheld_flag"] = ((b15 >> 2) & 1).astype(bool)
        out["Overlap_flag"] = ((b15 >> 3) & 1).astype(bool)
        out["ScannerChannel"] = ((b15 >> 4) & 3).astype(np.int32)
        out["ScanDirectionFlag"] = ((b15 >> 6) & 1).astype(np.int32)
        out["EdgeOfFlightline"] = ((b15 >> 7) & 1).astype(np.int32)
        out["Classification"] = f(16, "u1").astype(np.int32)
        out["UserData"] = f(17, "u1").astype(np.int32)
        # LASpoint::get_scan_angle(): 0.006f * extended_scan_angle in float32
        out["ScanAngle"] = (_F32_0006 * f(18, "<i2").astype(np.float32)).astype(np.float64)
        out["PointSourceID"] = f(20, "<u2").astype(np.int32)
        out["gpstime"] = f(22, "<f8").astype(np.float64)
        rgb_off = 30 if pf in (7, 8, 10) else None
        nir_off = 36 if pf in (8, 10) else None
        wave_off = {9: 30, 10: 38}.get(pf)
    if rgb_off is not None:
        out["R"] = f(rgb_off, "<u2").astype(np.int32)
        out["G"] = f(rgb_off + 2, "<u2").astype(np.int32)
        out["B"] = f(rgb_off + 4, "<u2").astype(np.int32)
    if nir_off is not None:
        out["NIR"] = f(nir_off, "<u2").astype(np.int32)
    if wave_off is not None:
        np.seterr(invalid="ignore")
        out["WDPIndex"] = f(wave_off, "u1").astype(np.int32)
        out["WDPOffset"] = f(wave_off + 1, "<u8").astype(np.float64)
        out["WDPSize"] = f(wave_off + 9, "<u4").astype(np.int32)
        out["WDPLocation"] = f(wave_off + 13, "<f4").astype(np.float64)
        out["Xt"] = f(wave_off + 17, "<f4").astype(np.float64)
        out["Yt"] = f(wave_off + 21, "<f4").astype(np.float64)
        out["Zt"] = f(wave_off + 25, "<f4").astype(np.float64)
    for eb in hdr.extra_bytes:
        t = eb.raw_type
        v = f(eb.start, EB_NUMPY[t])
        if eb_is_32bits(eb):
            # RLASExtrabyteAttributes::get_attribute_int: (I32) cast, no_data -> NA
            col = v.astype(np.int64).astype(np.int32) if t == 5 else v.astype(np.int32)
            if eb.options & 1:
                nd = eb.no_data
                # no_data is held as double in rlas; compare the I32 value with it
                na_mask = col.astype(np.float64) == nd
                col = col.copy()
                col[na_mask] = np.iinfo(np.int32).min  # NA_integer_
            out[eb.name] = col
        else:
            if t == 7:
                d = v.view(np.int64).astype(np.float64)  # (F64)(I64)*(U64*)
            else:
                d = v.astype(np.float64)
            sc = eb.scale if eb.scale is not None else 1.0
            of = eb.offset if eb.offset is not None else 0.0
            if (eb.options & 8) or (eb.options & 16):
                d = sc * d + of
            if eb.options & 1:
                # the rlas streamer reads no_data of non-32-bit attributes as raw F64 bits, unscaled
                nd = struct.unpack("<d", eb.nd_raw)[0]
                d = np.where(d == nd, np.nan, d)
            out[eb.name] = d
    return out


INT_NA = np.iinfo(np.int32).min


# ---------------------------------------------------------------------------
# point streaming
# ---------------------------------------------------------------------------
def _laszip_vlr(hdr: LasHeader) -> bytes:
    for v in hdr.vlrs:
        if v.user_id == LASZIP_USER_ID and v.record_id == LASZIP_RECORD_ID:
            return v.data
    raise ValueError("LAZ file without laszip VLR")


def iter_raw_chunks(hdr: LasHeader, chunk_points: int) -> Iterator[np.ndarray]:
    """Yield (n, record_length) uint8 arrays."""
    import lazrs

    total = hdr.point_count
    rl = hdr.record_length
    with open(hdr.path, "rb") as f:
        f.seek(hdr.offset_to_point_data)
        if hdr.compressed:
            dec = lazrs.ParLasZipDecompressor(f, _laszip_vlr(hdr))
            done = 0
            while done < total:
                n = min(chunk_points, total - done)
                out = np.empty(n * rl, dtype=np.uint8)
                dec.decompress_many(out)
                done += n
                yield out.reshape(n, rl)
        else:
            done = 0
            while done < total:
                n = min(chunk_points, total - done)
                b = f.read(n * rl)
                m = len(b) // rl
                if m == 0:
                    break
                done += m
                yield np.frombuffer(b, dtype=np.uint8, count=m * rl).reshape(m, rl)
                if m < n:
                    break


def iter_decoded(hdr: LasHeader, chunk_points: int, prefetch: int = 2):
    """(raw, columns) per chunk; decompression + decoding run one chunk ahead in a thread."""
    import queue
    import threading

    q: queue.Queue = queue.Queue(maxsize=prefetch)
    stop = threading.Event()

    def work():
        try:
            for raw in iter_raw_chunks(hdr, chunk_points):
                if stop.is_set():
                    return
                q.put((raw, decode_points(hdr, raw)))
            q.put(None)
        except BaseException as e:  # noqa: BLE001
            q.put(e)

    t = threading.Thread(target=work, daemon=True)
    t.start()
    try:
        while True:
            item = q.get()
            if item is None:
                return
            if isinstance(item, BaseException):
                raise item
            yield item
    finally:
        stop.set()
        while t.is_alive():
            try:
                q.get_nowait()
            except Exception:  # noqa: BLE001
                pass
            t.join(timeout=0.05)


# ---------------------------------------------------------------------------
# writing (LASlib semantics as driven by rlas C_writer)
# ---------------------------------------------------------------------------
def _quantize_i64(x: np.ndarray, offset: float, scale: float) -> np.ndarray:
    """LASquantizer::get_X: (I64)(((x-offset)/scale) +/- 0.5), truncation toward zero."""
    q = (x - offset) / scale
    q = np.where(x >= offset, q + 0.5, q - 0.5)
    with np.errstate(invalid="ignore"):
        return np.trunc(q).astype(np.int64)


def quantize_coord(x: np.ndarray, offset: float, scale: float) -> np.ndarray:
    """LASpoint::set_x: I64 quantisation stored into an I32 member (wraps mod 2^32)."""
    return _quantize_i64(x, offset, scale).astype(np.int32)


def _c_cast_unsigned(q: np.ndarray, bits: int) -> np.ndarray:
    # (U8)/(U16)/(U32) cast of a double after +0.5; values are >= 0 here.
    # gcc on x86-64 converts via a signed 64-bit integer and truncates.
    with np.errstate(invalid="ignore"):
        i = np.trunc(q).astype(np.int64)
    return (i & ((1 << bits) - 1)).astype(np.uint64)


def _c_cast_signed(q: np.ndarray, bits: int) -> np.ndarray:
    with np.errstate(invalid="ignore"):
        i = np.trunc(q).astype(np.int64)
    m = (1 << bits) - 1
    u = i & m
    return np.where(u >= (1 << (bits - 1)), u - (1 << bits), u).astype(np.int64)


def eb_encode(values: np.ndarray, dt0: int, offset: float, scale: float, has_no_data: bool, no_data: float) -> np.ndarray:
    """RLASExtrabyteAttributes::set_attribute for a whole column. ``dt0`` is 0-based."""
    v = values.astype(np.float64)
    na = np.isnan(v) if values.dtype.kind == "f" else (values == INT_NA)
    val = (v - offset) / scale
    if has_no_data:
        val = np.where(na, no_data, val)
    with np.errstate(invalid="ignore"):
        if dt0 == 0:  # U8_CLAMP(U8_QUANTIZE)
            r = np.where(val >= 0, _c_cast_unsigned(val + 0.5, 8), 0).astype(np.uint8)
        elif dt0 == 1:
            r = np.where(val >= 0, _c_cast_signed(val + 0.5, 8), _c_cast_signed(val - 0.5, 8)).astype(np.int8)
        elif dt0 == 2:
            r = np.where(val >= 0, _c_cast_unsigned(val + 0.5, 16), 0).astype(np.uint16)
        elif dt0 == 3:
            r = np.where(val >= 0, _c_cast_signed(val + 0.5, 16), _c_cast_signed(val - 0.5, 16)).astype(np.int16)
        elif dt0 == 4:
            r = np.where(val >= 0, _c_cast_unsigned(val + 0.5, 32), 0).astype(np.uint32)
        elif dt0 == 5:
            # I32_CLAMP(I32_QUANTIZE(v)): (I32)(v+0.5) -> cvttsd2si -> INT_MIN when out of range
            q = np.where(val >= 0, val + 0.5, val - 0.5)
            t = np.trunc(q)
            ok = (t >= -2147483648.0) & (t <= 2147483647.0)
            r = np.where(ok, t, -2147483648.0).astype(np.int64).astype(np.int32)
        elif dt0 == 6:
            q = val + 0.5
            t = np.trunc(q)
            ok = (val >= 0) & (t < 18446744073709551616.0)
            r = np.where(ok, t, 0).astype(np.uint64)
        elif dt0 == 7:
            q = np.where(val >= 0, val + 0.5, val - 0.5)
            t = np.trunc(q)
            ok = (t >= -9223372036854775808.0) & (t < 9223372036854775808.0)
            r = np.where(ok, t, -9223372036854775808.0).astype(np.int64)
        elif dt0 == 8:
            r = val.astype(np.float32)
        else:
            r = val.astype(np.float64)
    return r


def eb_quantize_scalar(value: float, dt0: int) -> bytes:
    """make_LASattribute set_no_data/set_min/set_max: 8-byte union, LASlib stores by type."""
    a = np.array([value], dtype=np.float64)
    if dt0 <= 7:
        r = eb_encode(a, dt0, 0.0, 1.0, False, 0.0)
        if dt0 in (0, 2, 4, 6):
            return struct.pack("<Q", int(r[0]))
        return struct.pack("<q", int(r[0]))
    if dt0 == 8:
        return struct.pack("<d", float(np.float32(value)))
    return struct.pack("<d", value)


class LasWriter:
    """Streaming LAS/LAZ writer that reproduces what LASlib writes for rlas."""

    def __init__(self, path: str, *, version_major: int, version_minor: int, header_size: int,
                 file_source_id: int, global_encoding: int, guid: bytes, creation_day: int,
                 creation_year: int, point_format: int, scale, offset, vlrs: list[VLR], evlrs: list[VLR],
                 eb_size: int, compress: bool = True, generating_software: str = "rlas R package"):
        import lazrs

        self.path = path
        self.vmaj = version_major
        self.vmin = version_minor
        self.header_size = header_size
        self.fsid = file_source_id
        self.genc = global_encoding
        self.guid = guid
        self.cday = creation_day
        self.cyear = creation_year
        self.pf = point_format
        self.scale = scale
        self.offset = offset
        self.vlrs = list(vlrs)
        self.evlrs = list(evlrs)
        self.record_length = BASE_RECORD_LENGTH[point_format] + eb_size
        self.compress = compress
        self.generating_software = generating_software
        self.global_encoding = global_encoding
        self.npoints = 0
        self.by_return = np.zeros(16, dtype=np.int64)
        self.minXYZ = None
        self.maxXYZ = None
        self.f = open(path, "wb")
        if compress:
            self.lazvlr = lazrs.LazVlr.new_for_compression(point_format, eb_size)
            rd = bytearray(self.lazvlr.record_data())
            # LASlib/LASzip 3.4r3 (LAStools 221128) identification fields; decoding ignores them
            rd[4], rd[5] = 3, 4
            struct.pack_into("<H", rd, 6, 3)
            self.vlrs.append(VLR(LASZIP_USER_ID, LASZIP_RECORD_ID, "by laszip of LAStools (221128)",
                                 bytes(rd), 0xAABB, False))
        self.offset_to_point_data = header_size + sum(54 + len(v.data) for v in self.vlrs)
        self.f.write(b"\0" * self.offset_to_point_data)
        if compress:
            self.comp = lazrs.ParLasZipCompressor(self.f, self.lazvlr)

    def write_records(self, rec: np.ndarray, Xi: np.ndarray, Yi: np.ndarray, Zi: np.ndarray, rn: np.ndarray) -> None:
        n = rec.shape[0]
        if n == 0:
            return
        self.npoints += n
        self.by_return += np.bincount(rn, minlength=16)[:16]
        mins = (int(Xi.min()), int(Yi.min()), int(Zi.min()))
        maxs = (int(Xi.max()), int(Yi.max()), int(Zi.max()))
        if self.minXYZ is None:
            self.minXYZ, self.maxXYZ = mins, maxs
        else:
            self.minXYZ = tuple(min(a, b) for a, b in zip(self.minXYZ, mins))
            self.maxXYZ = tuple(max(a, b) for a, b in zip(self.maxXYZ, maxs))
        b = np.ascontiguousarray(rec).reshape(-1)
        if self.compress:
            self.comp.compress_many(b)
        else:
            self.f.write(b.tobytes())

    def close(self) -> None:
        if self.compress:
            self.comp.done()
        self.f.seek(0, io.SEEK_END)
        start_evlr = self.f.tell()
        for v in self.evlrs:
            self.f.write(struct.pack("<H16sHQ32s", 0, v.user_id.encode("latin-1")[:16], v.record_id,
                                     len(v.data), v.description.encode("latin-1")[:32]))
            self.f.write(v.data)
        self.f.seek(0)
        self.f.write(self._header_bytes(start_evlr if self.evlrs else 0))
        for v in self.vlrs:
            self.f.write(struct.pack("<H16sHH32s", v.reserved, v.user_id.encode("latin-1")[:16], v.record_id,
                                     len(v.data), v.description.encode("latin-1")[:32]))
            self.f.write(v.data)
        self.f.close()

    def _header_bytes(self, start_evlr: int) -> bytes:
        h = bytearray(self.header_size)
        h[0:4] = b"LASF"
        struct.pack_into("<HH", h, 4, self.fsid, self.global_encoding)
        h[8:24] = self.guid
        h[24] = self.vmaj
        h[25] = self.vmin
        h[26:58] = b"\0" * 32  # LASlib clean_las_header; rlas never sets the system identifier
        sw = self.generating_software.encode("latin-1")[:32]
        h[58:58 + len(sw)] = sw
        struct.pack_into("<HHH", h, 90, self.cday, self.cyear, self.header_size)
        struct.pack_into("<II", h, 96, self.offset_to_point_data, len(self.vlrs))
        h[104] = self.pf | (0x80 if self.compress else 0)
        struct.pack_into("<H", h, 105, self.record_length)
        n = self.npoints
        legacy = 0 if self.pf >= 6 else (n if n <= 0xFFFFFFFF else (0 if self.vmin >= 4 else 0xFFFFFFFF))
        struct.pack_into("<I", h, 107, legacy)
        for i in range(5):
            c = int(self.by_return[i + 1])
            lv = 0 if self.pf >= 6 else (c if c <= 0xFFFFFFFF else (0 if self.vmin >= 4 else 0xFFFFFFFF))
            struct.pack_into("<I", h, 111 + 4 * i, lv)
        sx, sy, sz = self.scale
        ox, oy, oz = self.offset
        struct.pack_into("<6d", h, 131, sx, sy, sz, ox, oy, oz)
        if self.minXYZ is not None:
            mnX, mnY, mnZ = self.minXYZ
            mxX, mxY, mxZ = self.maxXYZ
            vals = (sx * mxX + ox, sx * mnX + ox, sy * mxY + oy, sy * mnY + oy, sz * mxZ + oz, sz * mnZ + oz)
        else:
            vals = (0.0,) * 6
        struct.pack_into("<6d", h, 179, *vals)
        if self.header_size >= 235 and self.vmin >= 3:
            struct.pack_into("<Q", h, 227, 0)
        if self.header_size >= 375 and self.vmin >= 4:
            struct.pack_into("<QIQ", h, 235, start_evlr, len(self.evlrs), n)
            for i in range(15):
                struct.pack_into("<Q", h, 255 + 8 * i, int(self.by_return[i + 1]))
        return bytes(h)
