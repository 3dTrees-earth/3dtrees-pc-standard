"""The R-side header model: rlas' list of VLRs/EVLRs and the LASlib writer view of it."""
from __future__ import annotations

import struct
from dataclasses import dataclass, field

from .geo import geokey_entries
from .lasio import VLR, ExtraByte, LasHeader, eb_quantize_scalar


@dataclass
class REntry:
    """One element of header$`Variable Length Records` (or the EVLR list)."""
    name: str
    user_id: str
    record_id: int
    description: str
    tags: object = None  # GeoKeys list / doubles list / ascii string
    wkt: str | None = None
    text: str | None = None
    extra_bytes: list[ExtraByte] = field(default_factory=list)


def _nullterm(b: bytes) -> str:
    i = b.find(b"\0")
    return (b[:i] if i >= 0 else b).decode("latin-1")


def build_entries(hdr: LasHeader, vlrs: list[VLR]) -> list[REntry]:
    out: list[REntry] = []
    for v in vlrs:
        e = REntry(v.user_id, v.user_id, v.record_id, v.description)
        has_data = len(v.data) > 0
        if v.user_id == "LASF_Projection" and has_data:
            if v.record_id == 34735:
                e.name = "GeoKeyDirectoryTag"
                e.tags = [list(t) for t in geokey_entries(v.data)]
            elif v.record_id == 34736:
                n = len(v.data) // 8
                e.name = "GeoDoubleParamsTag"
                e.tags = list(struct.unpack_from("<%dd" % n, v.data, 0))
            elif v.record_id == 34737:
                e.name = "GeoAsciiParamsTag"
                e.tags = _nullterm(v.data)
            elif v.record_id == 2111:
                e.name = "WKT OGC MT"
            elif v.record_id == 2112:
                e.name = "WKT OGC CS"
                e.wkt = _nullterm(v.data)
        elif v.user_id == "LASF_Spec" and has_data:
            if v.record_id == 3:
                e.name = "TextArea"
                e.text = v.data.decode("latin-1")
            elif v.record_id == 4:
                e.name = "Extra_Bytes"
                e.extra_bytes = list(hdr.extra_bytes)
            elif 100 <= v.record_id < 355:
                e.name = "Full WaveForm Description"
        out.append(e)
    return out


class RHeader:
    """What lidR keeps in las@header that matters for writing."""

    def __init__(self, hdr: LasHeader):
        self.hdr = hdr
        self.vlr = build_entries(hdr, hdr.vlrs)
        self.evlr = build_entries(hdr, hdr.evlrs)
        self.global_encoding = hdr.global_encoding
        self.point_format = hdr.point_format
        # streamLAS: drop extra-bytes descriptions whose attribute was not read
        for e in self.vlr:
            if e.name == "Extra_Bytes":
                names = {eb.name for eb in hdr.extra_bytes}
                e.extra_bytes = [eb for eb in e.extra_bytes if eb.name in names]
        self.vlr = [e for e in self.vlr if not (e.name == "Extra_Bytes" and not e.extra_bytes)] \
            if any(e.name == "Extra_Bytes" and not e.extra_bytes for e in self.vlr) else self.vlr

    # -- helpers ----------------------------------------------------------
    def _first(self, lst: list[REntry], name: str) -> REntry | None:
        for e in lst:
            if e.name == name:
                return e
        return None

    def extra_bytes(self) -> list[ExtraByte]:
        e = self._first(self.vlr, "Extra_Bytes")
        return e.extra_bytes if e else []

    @property
    def wkt_bit(self) -> bool:
        return bool(self.global_encoding & 0x10)

    def add_extrabytes(self, eb: ExtraByte) -> None:
        """rlas::header_add_extrabytes_manual."""
        e = self._first(self.vlr, "Extra_Bytes")
        if e is None:
            e = REntry("Extra_Bytes", "LASF_Spec", 4, "rlas extra bytes")
            self.vlr.append(e)
        for i, old in enumerate(e.extra_bytes):
            if old.name == eb.name:
                e.extra_bytes[i] = eb
                return
        e.extra_bytes.append(eb)

    def set_wkt(self, wkt: str) -> None:
        """rlas::header_set_wktcs (called through lidR ``wkt<-``)."""
        lists = {"vlr": self.vlr, "evlr": self.evlr}
        attr = "vlr"
        if not self.vlr and self.evlr:
            attr = "evlr"
        e = self._first(lists[attr], "WKT OGC CS")
        if e is None:
            attr = "vlr"
            e = REntry("WKT OGC CS", "LASF_Projection", 2112, "WKT Information")
            self.vlr.append(e)
        e.wkt = wkt
        self.global_encoding |= 0x10

    def set_geokeys_projected(self, code: int) -> None:
        """Replace all GeoKeys by a plain projected EPSG definition (drops GeoDoubles/GeoAscii)."""
        self.vlr = [e for e in self.vlr if e.name not in ("GeoKeyDirectoryTag", "GeoDoubleParamsTag",
                                                          "GeoAsciiParamsTag", "WKT OGC CS")]
        self.evlr = [e for e in self.evlr if e.name != "WKT OGC CS"]
        e = REntry("GeoKeyDirectoryTag", "LASF_Projection", 34735, "Geo Key Directory Tag")
        e.tags = [[1024, 0, 1, 1], [1025, 0, 1, 1], [3072, 0, 1, int(code)], [3076, 0, 1, 9001]]
        self.vlr.append(e)
        self.global_encoding &= ~0x10

    def set_epsg(self, code: int) -> None:
        """rlas::header_set_epsg."""
        e = self._first(self.vlr, "GeoKeyDirectoryTag")
        pos = None
        if e is not None:
            for i, t in enumerate(e.tags):
                if t[0] == 3072:
                    pos = i
                    break
        if pos is None:
            if e is None:
                e = REntry("GeoKeyDirectoryTag", "LASF_Projection", 34735, "Geo Key Directory Tag")
                e.tags = []
                self.vlr.append(e)
            e.tags.append([3072, 0, 1, int(code)])
        else:
            e.tags[pos] = [3072, 0, 1, int(code)]

    # -- writer view --------------------------------------------------------
    def laslib_records(self, data_columns: set[str]) -> tuple[list[VLR], list[VLR], list[tuple[ExtraByte, int, int]], int]:
        """VLRs, EVLRs and extra-byte layout as rlas C_writer + LASlib produce them.

        Returns (vlrs, evlrs, [(eb, dt0, start)], eb_size).
        """
        vlrs: list[VLR] = []
        evlrs: list[VLR] = []
        eb_layout: list[tuple[ExtraByte, int, int]] = []
        eb_size = 0
        base = None

        def add(lst: list[VLR], user_id: str, record_id: int, data: bytes, desc: str | None = None):
            for i, v in enumerate(lst):
                if v.user_id == user_id and v.record_id == record_id:
                    lst[i] = VLR(user_id, record_id, v.description if False else (desc or "by LAStools of rapidlasso GmbH")[:31], data)
                    return
            lst.append(VLR(user_id, record_id, (desc or "by LAStools of rapidlasso GmbH")[:31], data))

        attributes: list[bytes] = []
        for in_evlr, entries in ((False, self.vlr), (True, self.evlr)):
            for e in entries:
                if e.name == "GeoKeyDirectoryTag":
                    tags = e.tags or []
                    b = struct.pack("<4H", 1, 1, 0, len(tags))
                    for t in tags:
                        b += struct.pack("<4H", *[int(x) & 0xFFFF for x in t])
                    add(vlrs, "LASF_Projection", 34735, b)
                elif e.name == "GeoAsciiParamsTag":
                    if e.tags is not None:
                        add(vlrs, "LASF_Projection", 34737, e.tags.encode("latin-1"))
                elif e.name == "GeoDoubleParamsTag":
                    if e.tags is not None:
                        add(vlrs, "LASF_Projection", 34736, struct.pack("<%dd" % len(e.tags), *e.tags))
                elif e.name == "WKT OGC CS":
                    if e.wkt is not None:
                        b = e.wkt.encode("utf-8")
                        if not b.endswith(b"\0"):
                            b += b"\0"
                        add(evlrs if in_evlr else vlrs, "LASF_Projection", 2112, b)
                elif e.name == "Extra_Bytes":
                    for eb in e.extra_bytes:
                        if eb.name not in data_columns:
                            raise RuntimeError("Extra Bytes described but not present in data.")
                        dt0 = (int(eb.data_type) - 1) % 10
                        opts = int(eb.options)
                        has_nd, has_min, has_max, has_scale, has_offset = (opts & 1, opts & 2, opts & 4, opts & 8, opts & 16)
                        scale = eb.scale if has_scale else 1.0
                        offset = eb.offset if has_offset else 0.0
                        rec = bytearray(192)
                        rec[2] = dt0 + 1
                        o = 0
                        nm = eb.name.encode("latin-1")[:32]
                        rec[4:4 + len(nm)] = nm
                        # LASattribute() initialises scale[0..2] = 1.0 (offset = 0)
                        struct.pack_into("<3d", rec, 112, scale if has_scale else 1.0, 1.0, 1.0)
                        if has_scale:
                            o |= 0x08
                        if has_offset:
                            struct.pack_into("<d", rec, 136, offset)
                            o |= 0x10
                        nd = 0.0
                        if has_nd:
                            nd = (eb.no_data - offset) / scale
                            rec[40:48] = eb_quantize_scalar(nd, dt0)
                            o |= 0x01
                        if has_min:
                            rec[64:72] = eb_quantize_scalar((eb.min - offset) / scale, dt0)
                            o |= 0x02
                        if has_max:
                            rec[88:96] = eb_quantize_scalar((eb.max - offset) / scale, dt0)
                            o |= 0x04
                        rec[3] = o
                        ds = eb.description.encode("latin-1")[:32]
                        rec[160:160 + len(ds)] = ds
                        eb_layout.append((eb, dt0, eb_size, bool(has_nd), nd, offset, scale))
                        eb_size += {0: 1, 1: 1, 2: 2, 3: 2, 4: 4, 5: 4, 6: 8, 7: 8, 8: 4, 9: 8}[dt0]
                        attributes.append(bytes(rec))
                    if attributes:
                        add(vlrs, "LASF_Spec", 4, b"".join(attributes))
                elif e.name == "TextArea":
                    if e.text is not None:
                        t = e.text.encode("latin-1")
                        if len(t) >= 65535:
                            t = t[:65535]
                            t = t[:-1] + b"\0"
                        if not (t and t[-1] == 0):
                            t = t + b"\0"
                        add(vlrs, "LASF_Spec", 3, t, e.description)
        return vlrs, evlrs, eb_layout, eb_size
