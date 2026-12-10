"""Describe the CRS records of a LAS/LAZ file: version, point format, WKT bit, WKT VLR kind, GeoKeys, CRS."""
from __future__ import annotations

import struct

import laspy
import pyproj

GEOKEY_NAMES = {1024: "Model", 1025: "Raster", 2048: "GeogCRS", 3072: "ProjCRS", 3076: "ProjUnit",
                4096: "VertCRS", 4099: "VertUnit"}


def _wkt_kind(w: str) -> str:
    w = w.strip()
    if w.startswith(("PROJCRS", "COMPOUNDCRS", "GEOGCRS", "GEODCRS", "BOUNDCRS", "ENGCRS", "VERTCRS")):
        kind = "WKT2 " + w.split("[", 1)[0]
        if w.startswith("PROJCRS") and "ellipsoidal height" in w.lower():
            kind += " 3D"
    elif w.startswith("COMPD_CS"):
        kind = "WKT1 COMPD_CS"
    elif w.startswith("PROJCS"):
        try:
            three = len(pyproj.CRS.from_wkt(w).axis_info) == 3
        except Exception:  # noqa: BLE001
            three = False
        kind = "WKT1 3-axis PROJCS" if three else "WKT1 PROJCS"
    elif w.startswith(("LOCAL_CS", "GEOCCS", "GEOGCS")):
        kind = "WKT1 " + w.split("[", 1)[0]
    else:
        kind = "WKT " + w.split("[", 1)[0]
    extras = [t for t, s in (("TOWGS84", "TOWGS84["), ("geoid EXTENSION", "EXTENSION["), ("AUTHORITY", "AUTHORITY["),
                             ("ID", "ID[")) if s in w]
    return kind + (" (" + ", ".join(extras) + ")" if extras else "")


def describe(path: str) -> dict:
    with open(path, "rb") as f:
        ge = struct.unpack("<H", f.read(8)[6:8])[0]
    with laspy.open(path) as r:
        h = r.header
        vlrs = list(h.vlrs) + list(getattr(h, "evlrs", None) or [])
        wkts = [v for v in vlrs if v.record_id == 2112]
        gks = [v for v in vlrs if v.record_id == 34735]
        keys = []
        for v in gks:
            data = v.record_data_bytes() if hasattr(v, "record_data_bytes") else bytes(v.record_data)
            n = struct.unpack("<4H", data[:8])[3]
            for i in range(n):
                k, loc, cnt, val = struct.unpack("<4H", data[8 + 8 * i:16 + 8 * i])
                if k not in (1024, 1025, 3076, 4099):
                    keys.append(f"{k}={val}")
        wkt_text = None
        if wkts:
            raw = wkts[0].record_data_bytes() if hasattr(wkts[0], "record_data_bytes") else wkts[0].record_data
            wkt_text = bytes(raw).rstrip(b"\0").decode(errors="replace") if not isinstance(raw, str) else raw
            if hasattr(wkts[0], "string"):
                wkt_text = wkts[0].string
        crs = None
        try:
            crs = h.parse_crs()
        except Exception:  # noqa: BLE001
            pass
        name, epsg = None, None
        if crs is not None:
            name = crs.name
            try:
                epsg = crs.to_epsg(min_confidence=70)
            except Exception:  # noqa: BLE001
                epsg = None
            if epsg is None and crs.is_compound:
                subs = [s.to_epsg(min_confidence=70) for s in crs.sub_crs_list]
                if all(subs):
                    epsg = "+".join(str(s) for s in subs)
        return {
            "version": f"{h.version.major}.{h.version.minor}", "pf": h.point_format.id, "wkt_bit": int(bool(ge & 16)),
            "ge": ge, "n_wkt": len(wkts), "n_geokeys": len(gks),
            "wkt": _wkt_kind(wkt_text) if wkt_text else "none",
            "geokeys": " ".join(keys) if gks else "none",
            "crs_name": name, "epsg": epsg,
            "mins": [float(v) for v in h.mins], "maxs": [float(v) for v in h.maxs],
        }


def records(d: dict) -> str:
    parts = []
    if d["n_wkt"]:
        parts.append(f"{d['n_wkt']}× WKT")
    if d["n_geokeys"]:
        parts.append(f"{d['n_geokeys']}× GeoKeys")
    return " + ".join(parts) or "none"
