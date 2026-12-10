"""Input checks that reject a file before anything is written (3DT-2048, 3DT-2585).

Every rejection is one sentence; the tool exits with status 1 and writes no output
(no LAZ, no JSON, no log file).
"""
from __future__ import annotations

import math
import os
import struct

from .lasio import BASE_RECORD_LENGTH, LASZIP_RECORD_ID, LASZIP_USER_ID, LasHeader, read_header


class Rejected(RuntimeError):
    """Input cannot be standardized; the message is one sentence for the user."""


def check_input(path: str) -> LasHeader:
    """Header-level checks; returns the parsed header when the file is acceptable."""
    try:
        size = os.path.getsize(path)
        with open(path, "rb") as f:
            head = f.read(375)
    except OSError as e:
        raise Rejected(f"The input file cannot be read ({e.strerror}).") from e
    if len(head) < 4 or head[:4] != b"LASF":
        raise Rejected("The input is not a LAS/LAZ file (the LASF signature is missing).")
    if len(head) < 227:
        raise Rejected("The file is truncated: the LAS header is incomplete.")
    vmaj, vmin = head[24], head[25]
    if vmaj != 1 or vmin > 4:
        raise Rejected(f"LAS version {vmaj}.{vmin} is not supported; only LAS 1.0 to 1.4 can be standardized.")
    try:
        hdr = read_header(path)
    except Exception as e:  # noqa: BLE001
        raise Rejected(f"The LAS header cannot be read ({e}).") from e
    if hdr.point_format not in BASE_RECORD_LENGTH:
        raise Rejected(f"Point data format {hdr.point_format} is not defined in LAS 1.0 to 1.4.")
    if hdr.record_length < BASE_RECORD_LENGTH[hdr.point_format]:
        raise Rejected(f"The point record length {hdr.record_length} is shorter than point data format "
                       f"{hdr.point_format} requires ({BASE_RECORD_LENGTH[hdr.point_format]} bytes).")
    for ax, s in zip("XYZ", hdr.scale):
        if not math.isfinite(s) or s <= 0:
            raise Rejected(f"The {ax} scale factor in the header is {s!r}; it must be a positive finite number.")
    for ax, o in zip("XYZ", hdr.offset):
        if not math.isfinite(o):
            raise Rejected(f"The {ax} offset in the header is {o!r}; it must be a finite number.")
    if hdr.point_count == 0:
        raise Rejected("The file contains no points.")
    if hdr.offset_to_point_data > size:
        raise Rejected("The file is truncated: it ends before the point data starts.")
    if hdr.compressed:
        if not any(v.user_id == LASZIP_USER_ID and v.record_id == LASZIP_RECORD_ID for v in hdr.vlrs):
            raise Rejected("The LAZ file has no LASzip record and cannot be decompressed.")
        # the chunk table offset written by LASzip must lie inside the file
        with open(path, "rb") as f:
            f.seek(hdr.offset_to_point_data)
            b = f.read(8)
        if len(b) < 8:
            raise Rejected("The file is truncated: the compressed point data is missing.")
        ct = struct.unpack("<q", b)[0]
        if ct != -1 and (ct <= hdr.offset_to_point_data or ct > size):
            raise Rejected("The file is truncated: the LAZ chunk table lies beyond the end of the file.")
    else:
        need = hdr.offset_to_point_data + hdr.point_count * hdr.record_length
        if size < need:
            raise Rejected(f"The file is truncated: the header announces {hdr.point_count} points, "
                           f"but the file holds only {max(0, size - hdr.offset_to_point_data) // hdr.record_length}.")
    return hdr
