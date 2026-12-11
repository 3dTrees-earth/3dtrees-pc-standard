"""1.3.0 CRS reader (3DT-2668, 3DT-1946, 3DT-1297, 3DT-2612).

Order of the sources, first usable one wins:

1. ``file_wkt``      the WKT record (VLR or EVLR, whatever the global-encoding WKT bit says)
2. ``file_geokeys``  GeoKeys with an EPSG code (ProjectedCSType 3072, else GeographicType 2048
                     for geographic models), also when an empty WKT record is present
3. ``file_geokeys``  user-defined GeoKeys (3072 = 32767) rebuilt from the written-out projection
                     parameters and identified to an EPSG code
4. ``file_citation`` GeoTIFF citation text (GTCitation 1026, PCSCitation 3073, GeogCitation 2049)
                     matched against EPSG CRS names

Repairs, each recorded as one sentence:
* BoundCRS (TOWGS84) -> its source CRS
* GEOGCS with the angle unit "Meter" (RIEGL) -> the WKT's own AUTHORITY code
* compound CRS -> the horizontal part is used for checks and transformations (no geoid grid)
EPSG identification uses ``min_confidence = 25``.
"""
from __future__ import annotations

import re
import struct
from dataclasses import dataclass, field
from functools import lru_cache

from . import geo

MIN_CONFIDENCE = 25


@dataclass
class CrsInfo:
    source: str                 # file_wkt | file_geokeys | file_citation | (later: source_crs_*, local)
    crs: object                 # pyproj.CRS as found (after repairs), may be compound
    horizontal: object          # pyproj.CRS used for checks / transformations
    epsg: int | None
    repairs: list = field(default_factory=list)
    raw: str = ""               # the text the CRS was read from
    reproject_to: object = None  # CrsInfo of a given --source-crs that differs from this (file) CRS

    @property
    def name(self) -> str:
        return self.crs.name

    @property
    def kind(self) -> str:
        h = self.horizontal
        if h.is_geocentric:
            return "geocentric"
        if h.is_geographic:
            return "geographic"
        if h.is_projected:
            return "projected"
        return "engineering"

    def to_sf_crs(self) -> geo.Crs:
        """The sf-like object used by the JSON writer (input = EPSG:xxxx when identified)."""
        w = self.crs.to_wkt("WKT2_2019", pretty=True)
        inp = f"EPSG:{self.epsg}" if self.epsg else self.raw or self.crs.name
        if self.crs.is_compound:
            try:
                v = self.crs.sub_crs_list[1].to_epsg(min_confidence=MIN_CONFIDENCE)
            except Exception:  # noqa: BLE001
                v = None
            inp = f"EPSG:{self.epsg}+{v}" if (self.epsg and v) else self.crs.name
        return geo.Crs(inp, w, self.epsg, self.crs)


def _pyproj():
    return geo._pyproj()


# ---------------------------------------------------------------------------
# GeoKeys
# ---------------------------------------------------------------------------
@dataclass
class GeoKeys:
    keys: dict
    doubles: tuple
    ascii: str

    def value(self, key):
        if key not in self.keys:
            return None
        loc, cnt, val = self.keys[key]
        if loc == 0:
            return val
        if loc == 34736:
            return self.doubles[val] if val < len(self.doubles) else None
        if loc == 34737:
            return self.ascii[val:val + cnt].rstrip("|\0 ")
        return None


def read_geokeys(hdr) -> GeoKeys | None:
    keys = doubles = asc = None
    for v in list(hdr.vlrs) + list(hdr.evlrs):
        if v.user_id != "LASF_Projection" or not v.data:
            continue
        if v.record_id == 34735 and keys is None:
            keys = {k: (loc, cnt, val) for k, loc, cnt, val in geo.geokey_entries(v.data)}
        elif v.record_id == 34736 and doubles is None:
            doubles = struct.unpack_from("<%dd" % (len(v.data) // 8), v.data, 0)
        elif v.record_id == 34737 and asc is None:
            asc = v.data.decode("latin-1")
    if keys is None:
        return None
    return GeoKeys(keys, doubles or (), asc or "")


_UNITS = {9001: "m", 9002: "ft", 9003: "us-ft"}
_TRANSFORMS = {
    1: "tmerc", 7: "merc", 8: "lcc2", 9: "lcc1", 11: "aea",
}


def _from_user_defined(gk: GeoKeys):
    """Rebuild a user-defined projected CRS (3072 = 32767) from its parameters."""
    pyproj = _pyproj()
    ct = gk.value(3075)
    if ct not in _TRANSFORMS:
        return None
    g = lambda k, d=0.0: float(gk.value(k)) if gk.value(k) is not None else d  # noqa: E731
    gcs = gk.value(2048)
    if gcs not in (None, 0, 32767):
        datum = f"+init=epsg:{gcs}"
        try:
            base = pyproj.CRS.from_epsg(int(gcs))
            ell = base.ellipsoid
            datum = f"+a={ell.semi_major_metre} +rf={ell.inverse_flattening}"
        except Exception:  # noqa: BLE001
            datum = "+datum=WGS84"
    elif gk.value(2057) is not None:
        a = g(2057)
        rf = g(2059) if gk.value(2059) is not None else None
        b = g(2058) if gk.value(2058) is not None else None
        datum = f"+a={a} +rf={rf}" if rf else (f"+a={a} +b={b}" if b else "+datum=WGS84")
    else:
        datum = "+datum=WGS84"
    units = _UNITS.get(gk.value(3076) or 9001, "m")
    kind = _TRANSFORMS[ct]
    if kind == "tmerc":
        p = (f"+proj=tmerc +lat_0={g(3081)} +lon_0={g(3080)} +k={g(3092, 1.0)} "
             f"+x_0={g(3082)} +y_0={g(3083)}")
    elif kind == "merc":
        p = f"+proj=merc +lon_0={g(3080)} +k={g(3092, 1.0)} +x_0={g(3082)} +y_0={g(3083)}"
    elif kind == "lcc2":
        p = (f"+proj=lcc +lat_1={g(3078)} +lat_2={g(3079)} +lat_0={g(3085)} +lon_0={g(3084)} "
             f"+x_0={g(3086)} +y_0={g(3087)}")
    elif kind == "lcc1":
        p = (f"+proj=lcc +lat_1={g(3081)} +lat_0={g(3081)} +lon_0={g(3080)} +k_0={g(3092, 1.0)} "
             f"+x_0={g(3082)} +y_0={g(3083)}")
    else:
        p = (f"+proj=aea +lat_1={g(3078)} +lat_2={g(3079)} +lat_0={g(3085)} +lon_0={g(3084)} "
             f"+x_0={g(3086)} +y_0={g(3087)}")
    if kind == "tmerc" and gcs not in (None, 0, 32767) and units == "m":
        # keep the datum of the GeographicTypeGeoKey so that EPSG identification is unambiguous
        try:
            from pyproj.crs import ProjectedCRS
            from pyproj.crs.coordinate_operation import TransverseMercatorConversion
            conv = TransverseMercatorConversion(latitude_natural_origin=g(3081), longitude_natural_origin=g(3080),
                                                false_easting=g(3082), false_northing=g(3083),
                                                scale_factor_natural_origin=g(3092, 1.0))
            return ProjectedCRS(conversion=conv, geodetic_crs=pyproj.CRS.from_epsg(int(gcs)))
        except Exception:  # noqa: BLE001
            pass
    try:
        return pyproj.CRS.from_proj4(f"{p} {datum} +units={units} +no_defs +type=crs")
    except Exception:  # noqa: BLE001
        return None


@lru_cache(maxsize=1)
def _epsg_names():
    pyproj = _pyproj()
    out = {}
    for info in pyproj.database.query_crs_info(auth_name="EPSG"):
        out.setdefault(info.name.lower(), int(info.code))
    return out


def _from_citation(gk: GeoKeys):
    """A CRS named in the GeoTIFF citation: an EPSG CRS name or an "EPSG:nnnn" code.

    The citation keys (3073, 1026, 2049) are read first; some writers store the text in
    GeoAsciiParams without a key pointing to it, so the whole text is read last."""
    names = _epsg_names()
    texts = [gk.value(key) for key in (3073, 1026, 2049)] + [gk.ascii]
    for txt in texts:
        if not txt:
            continue
        for part in re.split(r"[|\n\0]", str(txt)):
            part = part.strip()
            if not part:
                continue
            if part.lower() in names:
                return names[part.lower()], part
            code = re.fullmatch(r"(?i)epsg[: ]?(\d{4,6})", part)
            if code and int(code.group(1)) in names.values():
                return int(code.group(1)), part
    return None


# ---------------------------------------------------------------------------
# WKT
# ---------------------------------------------------------------------------
_ROOT_AUTH = re.compile(r'AUTHORITY\["EPSG",\s*"?(\d+)"?\]\]\s*$')


def _parse_wkt(text: str, repairs: list):
    pyproj = _pyproj()
    t = text.strip().rstrip("\0")
    if not t:
        return None
    if _geogcs_angle_unit_is_meter(t):
        m = _ROOT_AUTH.search(t)
        if m:
            code = int(m.group(1))
            try:
                crs = pyproj.CRS.from_epsg(code)
                repairs.append(f"The WKT gives the geographic angle unit as \"Meter\"; used the WKT's own "
                               f"AUTHORITY code EPSG:{code}.")
                return crs
            except Exception:  # noqa: BLE001
                pass
    try:
        return pyproj.CRS.from_wkt(t)
    except Exception:  # noqa: BLE001
        try:
            return pyproj.CRS.from_user_input(t)
        except Exception:  # noqa: BLE001
            return None


def _geogcs_angle_unit_is_meter(t: str) -> bool:
    """True when the GEOGCS[...] block's own UNIT (depth 1 inside GEOGCS) is "Meter"."""
    i = t.upper().find("GEOGCS[")
    if i < 0:
        return False
    depth = 0
    j = i + len("GEOGCS")
    start = j
    for k in range(j, len(t)):
        if t[k] == "[":
            depth += 1
        elif t[k] == "]":
            depth -= 1
            if depth == 0:
                block = t[start:k + 1]
                break
    else:
        return False
    # scan the direct children of GEOGCS for UNIT[...]
    depth = 0
    for m in re.finditer(r'\[|\]|UNIT\["([^"]*)"', block, flags=re.IGNORECASE):
        tok = m.group(0)
        if tok == "[":
            depth += 1
        elif tok == "]":
            depth -= 1
        elif depth == 1 and m.group(1).lower() in ("meter", "metre"):
            return True
    return False


def _in_area(code: int, centre) -> bool:
    pyproj = _pyproj()
    try:
        c = pyproj.CRS.from_epsg(code)
        a = c.area_of_use
        lon, lat = (centre[0], centre[1]) if c.is_geographic else \
            pyproj.Transformer.from_crs(c, 4326, always_xy=True).transform(centre[0], centre[1])
        return a is not None and a.west <= lon <= a.east and a.south <= lat <= a.north
    except Exception:  # noqa: BLE001
        return False


def _finish(source, crs, repairs, raw, centre=None) -> CrsInfo:
    pyproj = _pyproj()
    if crs.is_bound:
        repairs.append("Dropped the datum shift (TOWGS84 / BoundCRS) and used its source CRS.")
        crs = crs.source_crs
    horizontal = crs
    if crs.is_compound:
        horizontal = crs.sub_crs_list[0]
        if horizontal.is_bound:
            horizontal = horizontal.source_crs
        repairs.append(f"Compound CRS: the horizontal part \"{horizontal.name}\" is used for checks and "
                       f"transformations.")
    epsg = None
    try:
        cands = [m for m in horizontal.list_authority(min_confidence=MIN_CONFIDENCE) if m.auth_name == "EPSG"]
    except Exception:  # noqa: BLE001
        cands = []
    if cands:
        top = max(m.confidence for m in cands)
        best = [int(m.code) for m in cands if m.confidence == top]
        epsg = best[0]
        if len(best) > 1 and centre is not None:
            # several EPSG definitions fit equally well (e.g. JAD2001 and WGS 84 / UTM zone 17N):
            # take the one whose area of use contains the data
            fit = [c for c in best if _in_area(c, centre)]
            if fit:
                epsg = fit[0]
            repairs.append(f"Several EPSG codes fit the definition equally ({', '.join(map(str, best))}); "
                           f"chose EPSG:{epsg}" + (", whose area of use contains the data." if fit else "."))
    if epsg is not None:
        ident = horizontal.to_json_dict().get("id", {})
        if not (ident.get("authority") == "EPSG" and int(ident.get("code", -1)) == epsg):
            repairs.append(f"Identified the CRS as EPSG:{epsg}.")
        try:
            horizontal = pyproj.CRS.from_epsg(epsg)
            if not crs.is_compound:
                crs = horizontal
        except Exception:  # noqa: BLE001
            pass
    return CrsInfo(source, crs, horizontal, epsg, repairs, raw)


def _vertical_code(gk) -> int | None:
    v = gk.value(4096) if gk is not None else None
    return int(v) if v not in (None, 0, 32767) else None


def _with_vertical(horizontal, gk, repairs: list):
    """Horizontal CRS plus the vertical CRS of GeoKey 4096 (VerticalCSType), when there is one."""
    pyproj = _pyproj()
    code = _vertical_code(gk)
    if code is None or horizontal.is_compound:
        return horizontal
    try:
        vertical = pyproj.CRS.from_epsg(code)
    except Exception:  # noqa: BLE001
        repairs.append(f"The vertical GeoKey names EPSG:{code}, which is not a known CRS; it was left out.")
        return horizontal
    if not vertical.is_vertical:
        repairs.append(f"The vertical GeoKey names EPSG:{code}, which is not a vertical CRS; it was left out.")
        return horizontal
    from pyproj.crs import CompoundCRS

    return CompoundCRS(name=f"{horizontal.name} + {vertical.name}", components=[horizontal, vertical])


def _note_geokey_conflict(hdr, info: "CrsInfo") -> None:
    """Record GeoKeys that name another CRS than the WKT record, which 1.3.0 uses."""
    gk = read_geokeys(hdr)
    if gk is None:
        return
    pcs = gk.value(3072)
    keys_h = int(pcs) if pcs not in (None, 0, 32767) else None
    if keys_h is None and gk.value(1024) in (2, 3) and gk.value(2048) not in (None, 0, 32767):
        keys_h = int(gk.value(2048))
    keys_v = _vertical_code(gk)
    wkt_v = None
    if info.crs.is_compound and len(info.crs.sub_crs_list) > 1:
        try:
            wkt_v = info.crs.sub_crs_list[1].to_epsg(min_confidence=MIN_CONFIDENCE)
        except Exception:  # noqa: BLE001
            wkt_v = None
    parts = []
    if keys_h is not None and info.epsg is not None and keys_h != info.epsg:
        parts.append(f"EPSG:{keys_h} where the WKT has EPSG:{info.epsg}")
    if keys_v is not None and wkt_v is not None and keys_v != wkt_v:
        parts.append(f"the height EPSG:{keys_v} where the WKT has EPSG:{wkt_v}")
    elif keys_v is not None and wkt_v is None and not info.crs.is_compound:
        parts.append(f"the height EPSG:{keys_v} where the WKT names no height system")
    if parts:
        info.repairs.append("The GeoKeys name " + " and ".join(parts) + "; used the WKT record. "
                            "Give --source-crs if the GeoKeys are right.")


def read_crs(hdr) -> CrsInfo | None:
    """The CRS of a LAS header, or None when the file names no usable CRS."""
    pyproj = _pyproj()
    centre = ((hdr.mins[0] + hdr.maxs[0]) / 2, (hdr.mins[1] + hdr.maxs[1]) / 2)
    # 1) WKT record, VLR first, then EVLR, regardless of the global-encoding bit
    w = geo.header_wkt(hdr)
    if w.strip():
        repairs: list = []
        if not hdr.wkt_bit:
            repairs.append("The WKT record was used although the global-encoding WKT bit is not set.")
        crs = _parse_wkt(w, repairs)
        if crs is not None:
            info = _finish("file_wkt", crs, repairs, w, centre=centre)
            _note_geokey_conflict(hdr, info)
            return info
    gk = read_geokeys(hdr)
    if gk is None:
        return None
    repairs = []
    if hdr.wkt_bit:
        repairs.append("The WKT bit is set but the WKT record is empty or missing; used the GeoKeys.")
    # 2) GeoKeys EPSG
    pcs = gk.value(3072)
    model = gk.value(1024)
    code = None
    if pcs not in (None, 0, 32767):
        code = int(pcs)
    elif model in (2, 3) and gk.value(2048) not in (None, 0, 32767):
        code = int(gk.value(2048))
    if code is not None:
        try:
            crs = _with_vertical(pyproj.CRS.from_epsg(code), gk, repairs)
            return _finish("file_geokeys", crs, repairs, f"EPSG:{code}", centre=centre)
        except Exception:  # noqa: BLE001
            pass
    # 3) user-defined GeoKeys
    ud_info = None
    if pcs == 32767:
        crs = _from_user_defined(gk)
        if crs is not None:
            repairs.append("Rebuilt the user-defined GeoKeys projection from its parameters.")
            ud_info = _finish("file_geokeys", crs, repairs, crs.name, centre=centre)
            if ud_info.epsg is not None:
                return ud_info
    # 4) citation text
    c = _from_citation(gk)
    if c is not None:
        code, txt = c
        repairs.append(f"Took the CRS from the GeoTIFF citation \"{txt}\".")
        return _finish("file_citation", pyproj.CRS.from_epsg(code), repairs, txt, centre=centre)
    return ud_info  # a user-defined projection that could not be identified, or None


def parse_source_crs(value: str):
    """--source-crs: an EPSG code ("25832", "EPSG:25832"), a WKT string, or "local".

    Returns (CrsInfo | None, is_local).  Raises ValueError for text that is no CRS."""
    pyproj = _pyproj()
    v = (value or "").strip()
    source = "source_crs"
    if v.lower() == "local":
        return None, True
    repairs: list = []
    if re.fullmatch(r"(?i)(epsg:)?\d+", v):
        code = int(re.sub(r"(?i)epsg:", "", v))
        try:
            crs = pyproj.CRS.from_epsg(code)
        except Exception as e:  # noqa: BLE001
            raise ValueError(f"EPSG:{code} is not a known CRS") from e
        return _finish(source, crs, repairs, f"EPSG:{code}"), False
    crs = _parse_wkt(v, repairs)
    if crs is None:
        raise ValueError("it is neither an EPSG code, nor WKT, nor \"local\"")
    return _finish(source, crs, repairs, v), False


def resolve(file_info, source_value, mins, maxs):
    """Combine the file CRS with --source-crs.  Returns (CrsInfo | None, notes).

    A source CRS is set by a person (the uploader, or the team from a documented source),
    so when it is given it always wins over the file CRS (3DT-3544).  It stops the run on hard
    reasons (the coordinates cannot be in this CRS) and at sea; a wide span becomes a note.  The notes go to the log, not into the metadata JSON."""
    from . import plausible
    from .validate import Rejected

    notes: list = []
    if not source_value:
        return file_info, notes
    try:
        src, is_local = parse_source_crs(source_value)
    except ValueError as e:
        raise Rejected(f"The source CRS \"{source_value[:60]}\" cannot be used: {e}.") from e
    if src is not None and file_info is not None and not same_horizontal(src.horizontal, file_info.horizontal):
        # Kilian, 11 Dec 2026: a usable file CRS that differs from the given one is reprojected into
        # the given CRS (the file says where the points are, the person says where they should be).
        return _reproject(file_info, src, mins, maxs)
    if src is not None:
        hard, soft = plausible.classify(src.horizontal, mins, maxs)
        if hard:
            raise Rejected(f"The source CRS {src.name} does not fit the data: {hard[0].rstrip('.')}.")
        sea = plausible.at_sea(soft)
        if sea:
            raise Rejected(f"The source CRS {src.name} puts the data at sea ({sea.split(': ', 1)[1].rstrip('.')}); "
                           "give the CRS that places it on land, or 'local'.")
        notes += [f"Warning about the source CRS {src.name}: {s}" for s in soft]
    if src is not None and file_info is not None and not src.crs.is_compound and src.horizontal.is_projected:
        # A height system the file names stays when the person gives only a horizontal CRS
        # (Kilian, 11 Dec 2026): the given CRS says where the points lie, the file says what Z is.
        vertical = next((s for s in file_info.crs.sub_crs_list if s.is_vertical), None) \
            if file_info.crs.is_compound else None
        if vertical is not None:
            pyproj = _pyproj()
            compound = pyproj.crs.CompoundCRS(name=f"{src.crs.name} + {vertical.name}",
                                              components=[src.crs, vertical])
            src = _finish("source_crs", compound, [], f"{src.raw} + {vertical.name}")
            notes.append(f"Kept the file's height system {vertical.name} with the source CRS.")
    name = "local coordinates" if is_local else src.name
    if file_info is not None:
        notes.append(f"The source CRS ({name}) overrides the file CRS {file_info.name}.")
    else:
        notes.append(f"Used the source CRS ({name}); the file names no usable CRS.")
    return (None if is_local else src), notes


def _plain(crs):
    """The CRS without a datum-shift wrapper (TOWGS84 / BoundCRS)."""
    return crs.source_crs if crs is not None and crs.is_bound else crs


def same_horizontal(a, b) -> bool:
    """Two horizontal CRSs are the same (pyproj equivalence, axis order and TOWGS84 zeros ignored)."""
    a, b = _plain(a), _plain(b)
    if a is None or b is None:
        return a is b
    try:
        if a.equals(b, ignore_axis_order=True):
            return True
    except Exception:  # noqa: BLE001
        pass
    ea, eb = a.to_epsg(min_confidence=90), b.to_epsg(min_confidence=90)
    return ea is not None and ea == eb


def label(info) -> str:
    return f"EPSG:{info.epsg}" if info.epsg else info.name


def _reproject(file_info, src, mins, maxs):
    """The file's (usable) CRS stays the source of the coordinates; the points are reprojected into
    the given CRS. Stops when the data lie outside the given CRS's area of use."""
    from . import plausible
    from .validate import Rejected

    lon, lat = plausible._ll_points(file_info.horizontal, mins, maxs)
    aou = src.horizontal.area_of_use
    if aou is not None:
        m = plausible.MARGIN_DEG
        w, s_, e, n = aou.west - m, aou.south - m, aou.east + m, aou.north + m
        inside_lon = ((lon >= w) & (lon <= e)) if aou.west <= aou.east else ((lon >= w) | (lon <= e))
        if not bool(((inside_lon) & (lat >= s_) & (lat <= n)).all()):
            raise Rejected(f"The data (centre {lon[0]:.4f}, {lat[0]:.4f} in the file's CRS {label(file_info)}) lie "
                           f"outside the area of use of the given CRS {src.name} "
                           f"({aou.name.split(':')[0].rstrip('.')}); it cannot be reprojected there.")
    note = (f"File CRS {label(file_info)} differs from the given CRS {label(src)}: reprojected to {label(src)}")
    return CrsInfo(file_info.source, file_info.crs, file_info.horizontal, file_info.epsg,
                   list(file_info.repairs), file_info.raw, reproject_to=src), [note]
