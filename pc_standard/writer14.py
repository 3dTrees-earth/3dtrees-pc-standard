"""1.3.0 writer: always LAS 1.4 (3DT-2840, 3DT-1972).

* point formats: 0,1,4,6,9 -> 6; 2,3,5,7 -> 7; 8,10 -> 8 (NIR kept); waveform packets dropped
* one WKT record (global-encoding WKT bit set); GeoKeys and other VLRs dropped (listed)
* raw values are copied exactly: scan angles, flags, classification, extra bytes
  (legacy scan angle ranks are converted to 0.006 degree units, legacy flags to the
  1.4 classification-flags byte)
* extra bytes: valid scalar types kept with their descriptions; deprecated array
  types (11-30) split into scalar fields "<name>_0", "<name>_1", ...; undocumented
  (type 0) and undescribed trailing bytes dropped and listed
* return numbers outside 1..n clamped and counted; GPS time bit set from the values
"""
from __future__ import annotations

import struct
from dataclasses import dataclass, field

import numpy as np

from .lasio import BASE_RECORD_LENGTH, EB_NUMPY, EB_SIZE, LasHeader

PF_MAP = {0: 6, 1: 6, 4: 6, 6: 6, 9: 6, 2: 7, 3: 7, 5: 7, 7: 7, 8: 8, 10: 8}
GPS_WEEK_SECONDS = 604800.0
TOOL = "3Dtrees pc-standard 1.3.0"


@dataclass
class EbField:
    name: str
    data_type: int          # 1..10
    src_start: int          # byte offset in the input record
    size: int
    descriptor: bytes       # 192-byte LAS extra-bytes description


@dataclass
class OutputLayout:
    pf_in: int
    pf_out: int
    record_length: int
    eb: list = field(default_factory=list)
    notes: list = field(default_factory=list)    # recorded sentences


def _descriptor(name, dtype, desc, options=0, no_data=b"\0" * 8, mn=b"\0" * 8, mx=b"\0" * 8, scale=None,
                offset=None) -> bytes:
    rec = bytearray(192)
    rec[2] = dtype
    o = options & 0x07  # no_data / min / max bits kept as given
    nm = name.encode("latin-1")[:32]
    rec[4:4 + len(nm)] = nm
    rec[40:48] = no_data
    rec[64:72] = mn
    rec[88:96] = mx
    struct.pack_into("<3d", rec, 112, *(scale if scale is not None else (0.0, 0.0, 0.0)))
    struct.pack_into("<3d", rec, 136, *(offset if offset is not None else (0.0, 0.0, 0.0)))
    if scale is not None:
        o |= 0x08
    if offset is not None:
        o |= 0x10
    rec[3] = o
    ds = desc.encode("latin-1")[:32]
    rec[160:160 + len(ds)] = ds
    return bytes(rec)


def plan_layout(hdr: LasHeader, drop: set) -> OutputLayout:
    pf_out = PF_MAP[hdr.point_format]
    lay = OutputLayout(hdr.point_format, pf_out, BASE_RECORD_LENGTH[pf_out])
    if pf_out != hdr.point_format:
        lay.notes.append(f"Point data format {hdr.point_format} written as {pf_out} (LAS 1.4).")
    if hdr.point_format in (4, 5, 9, 10):
        lay.notes.append("Waveform packet descriptors were dropped (the waveform itself is not carried over).")
    if hdr.point_format in (0, 2):
        lay.notes.append("The input has no GPS time; it is written as 0.")
    if hdr.point_format < 6:
        lay.notes.append("Legacy scan angle ranks (whole degrees) were converted to 0.006 degree units.")
    # extra bytes
    eb_vlr = None
    for v in hdr.vlrs:
        if v.user_id == "LASF_Spec" and v.record_id == 4:
            eb_vlr = v
    start = BASE_RECORD_LENGTH[hdr.point_format]
    described = 0
    if eb_vlr is not None:
        data = eb_vlr.data
        for k in range(len(data) // 192):
            rec = data[k * 192:(k + 1) * 192]
            dtype = rec[2]
            options = rec[3]
            name = rec[4:36].split(b"\0")[0].decode("latin-1")
            desc = rec[160:192].split(b"\0")[0].decode("latin-1")
            if dtype == 0:
                lay.notes.append(f"Undocumented extra bytes \"{name}\" ({options} bytes) were dropped.")
                start += options
                described += options
                continue
            base = (dtype - 1) % 10 + 1
            dim = (dtype - 1) // 10 + 1
            size = EB_SIZE[base]
            if dtype > 30:
                lay.notes.append(f"Extra bytes \"{name}\" of unknown type {dtype} were dropped.")
                break
            for c in range(dim):
                fname = name if dim == 1 else f"{name}_{c}"
                taken = {f.name for f in lay.eb}
                if dim == 1 and fname in taken:
                    # Same numbering as lasio._parse_extra_bytes, so the columns match.
                    n = 2
                    while f"{name}_{n}" in taken:
                        n += 1
                    fname = f"{name}_{n}"
                    lay.notes.append(f"Two extra-bytes fields were named \"{name}\"; the repeat is now \"{fname}\".")
                    rec = rec[:4] + fname.encode("latin-1")[:32].ljust(32, b"\0") + rec[36:]
                if fname in drop:
                    lay.notes.append(f"Attribute \"{fname}\" removed on request (--removeable_attributes).")
                    continue
                if dim == 1:
                    lay.eb.append(EbField(fname, base, start, size, bytes(bytearray(rec[:2]) + bytes([base]) + rec[3:])))
                else:
                    sc = struct.unpack_from("<3d", rec, 112)[c] if options & 0x08 else None
                    of = struct.unpack_from("<3d", rec, 136)[c] if options & 0x10 else None
                    nd = rec[40 + 8 * c:48 + 8 * c]
                    mn = rec[64 + 8 * c:72 + 8 * c]
                    mx = rec[88 + 8 * c:96 + 8 * c]
                    lay.eb.append(EbField(fname, base, start + c * size, size,
                                          _descriptor(fname, base, desc, options, nd, mn, mx,
                                                      (sc, 0.0, 0.0) if sc is not None else None,
                                                      (of, 0.0, 0.0) if of is not None else None)))
            if dim > 1:
                lay.notes.append(f"Deprecated array extra bytes \"{name}\" (type {dtype}) were split into "
                                 f"{dim} scalar fields {name}_0 ... {name}_{dim - 1}.")
            start += size * dim
            described += size * dim
    trailing = hdr.record_length - BASE_RECORD_LENGTH[hdr.point_format] - described
    if trailing > 0:
        lay.notes.append(f"{trailing} undescribed extra bytes per point were dropped.")
    lay.record_length += sum(f.size for f in lay.eb)
    return lay


def eb_vlr_bytes(lay: OutputLayout) -> bytes:
    return b"".join(f.descriptor for f in lay.eb)


@dataclass
class EncodeStats:
    clamped_returns: int = 0
    gps_outside_week: bool = False


_RANK_TO_UNITS = 1.0 / 0.006


def encode_records(hdr: LasHeader, raw: np.ndarray, lay: OutputLayout, Xi, Yi, Zi, st: EncodeStats,
                   zero: set = frozenset()):
    """Build LAS 1.4 records of ``lay.pf_out`` from raw input records (n, record_length)."""
    n = raw.shape[0]
    rl_in = raw.shape[1]
    src = np.ascontiguousarray(raw).reshape(-1)

    def f(off, dt):
        return np.ndarray((n,), dtype=np.dtype(dt), buffer=src, offset=off, strides=(rl_in,))

    pf = hdr.point_format
    out = np.zeros((n, lay.record_length), dtype=np.uint8)
    dst = out.reshape(-1)
    rl = lay.record_length

    def put(off, arr, dt):
        v = np.ndarray((n,), dtype=np.dtype(dt), buffer=dst, offset=off, strides=(rl,))
        v[...] = arr

    put(0, Xi, "<i4")
    put(4, Yi, "<i4")
    put(8, Zi, "<i4")
    if "Intensity" not in zero:
        put(12, f(12, "<u2"), "<u2")
    b14 = f(14, "u1").astype(np.int64)
    b15 = f(15, "u1").astype(np.int64)
    if pf < 6:
        rn = b14 & 7
        nr = (b14 >> 3) & 7
        sd = (b14 >> 6) & 1
        ed = (b14 >> 7) & 1
        cls = b15 & 31
        flags = (b15 >> 5) & 7  # synthetic, keypoint, withheld
        chan = np.zeros(n, dtype=np.int64)
        sa = np.rint(f(16, "<i1").astype(np.float64) * _RANK_TO_UNITS).astype(np.int64)
        ud = f(17, "u1")
        psid = f(18, "<u2")
        gps = f(20, "<f8") if pf in (1, 3, 4, 5) else np.zeros(n)
        rgb_off = {2: 20, 3: 28, 5: 28}.get(pf)
        nir_off = None
    else:
        rn = b14 & 15
        nr = (b14 >> 4) & 15
        flags = b15 & 15
        chan = (b15 >> 4) & 3
        sd = (b15 >> 6) & 1
        ed = (b15 >> 7) & 1
        cls = f(16, "u1").astype(np.int64)
        ud = f(17, "u1")
        sa = f(18, "<i2").astype(np.int64)
        psid = f(20, "<u2")
        gps = f(22, "<f8")
        rgb_off = 30 if pf in (7, 8, 10) else None
        nir_off = 36 if pf in (8, 10) else None
    # return numbers outside 1..n are clamped and counted
    nr_c = np.where(nr < 1, np.maximum(rn, 1), nr)
    rn_c = np.clip(rn, 1, nr_c)
    st.clamped_returns += int(np.count_nonzero((rn_c != rn) | (nr_c != nr)))
    if gps.size and (np.any(gps < 0) or np.any(gps > GPS_WEEK_SECONDS)):
        st.gps_outside_week = True
    put(14, (rn_c | (nr_c << 4)).astype(np.uint8), "u1")
    put(15, (flags | (chan << 4) | (sd << 6) | (ed << 7)).astype(np.uint8), "u1")
    if "Classification" not in zero:
        put(16, cls.astype(np.uint8), "u1")
    if "UserData" not in zero:
        put(17, ud, "u1")
    put(18, (sa & 0xFFFF).astype(np.uint16), "<u2")
    if "PointSourceID" not in zero:
        put(20, psid, "<u2")
    put(22, gps, "<f8")
    if lay.pf_out in (7, 8) and rgb_off is not None:
        for k in range(3):
            put(30 + 2 * k, f(rgb_off + 2 * k, "<u2"), "<u2")
    if lay.pf_out == 8 and nir_off is not None:
        put(36, f(nir_off, "<u2"), "<u2")
    off = BASE_RECORD_LENGTH[lay.pf_out]
    for e in lay.eb:
        put(off, f(e.src_start, EB_NUMPY[e.data_type]), EB_NUMPY[e.data_type])
        off += e.size
    return out, rn_c
