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
    source: str                 # file_wkt | file_geokeys | file_citation | source_crs
    crs: object                 # pyproj.CRS as found (after repairs), may be compound
    horizontal: object          # pyproj.CRS used for checks / transformations
    epsg: int | None
    repairs: list = field(default_factory=list)
    raw: str = ""               # the text the CRS was read from
    reproject_to: object = None  # CrsInfo of --target-crs when the effective source needs conversion
    geokeys: object = None      # CrsInfo the file's GeoKeys name, when they differ from the WKT record
    exact: object = None        # the horizontal CRS as defined (a non-zero datum shift kept, no EPSG guess)
    ellipsoidal_z: bool = False  # the definition has an ellipsoidal height axis (3D geographic/projected, ECEF)
    z_axis: object = None       # (unit factor, direction) of that third axis, when there is one
    defined: object = None      # the CRS as parsed (3D axes kept), for the EPSG check of 3D definitions
    height_unit: object = None  # unit factor the GeoKeys declare for heights without a height system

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
    1: "tmerc", 3: "somerc", 7: "merc", 8: "lcc2", 9: "lcc1", 11: "aea",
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
    if kind == "somerc":
        return _swiss_oblique_mercator(gk, datum)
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


def _swiss_oblique_mercator(gk: GeoKeys, datum: str):
    """Oblique Mercator GeoKeys (3075 = 3) in the Swiss form (LV95, LV03), or None.

    Only azimuth 90 degrees is read: there the false origin is the projection centre, for other azimuths
    the GeoKeys do not say which origin is meant. pyproj also proposes EPSG codes whose parameters differ
    (confidence 25), so the EPSG definition must have the same parameters."""
    pyproj = _pyproj()
    lon, lat, azimuth = gk.value(3088), gk.value(3089), gk.value(3094)
    # writers use the false easting/northing or the easting/northing at the projection centre
    x0, y0 = (gk.value(a) if gk.value(a) is not None else gk.value(b) for a, b in ((3082, 3090), (3083, 3091)))
    grid_angle, scale = gk.value(3096), gk.value(3093)
    if None in (lon, lat, azimuth, x0, y0) or gk.value(3076) not in (None, 0, 9001) or gk.value(2061) not in (None, 0):
        return None
    if azimuth != 90 or grid_angle not in (None, 90):
        return None
    try:
        crs = pyproj.CRS.from_proj4(f"+proj=somerc +lat_0={lat} +lon_0={lon} +k_0={1.0 if scale is None else scale} "
                                    f"+x_0={x0} +y_0={y0} {datum} +units=m +no_defs +type=crs")
        for m in crs.list_authority(min_confidence=MIN_CONFIDENCE):
            if m.auth_name == "EPSG":
                epsg = pyproj.CRS.from_epsg(int(m.code))
                if _same_definition(crs, epsg):
                    return epsg
    except Exception:  # noqa: BLE001
        pass
    return None


@lru_cache(maxsize=1)
def _epsg_names():
    pyproj = _pyproj()
    out = {}
    for info in pyproj.database.query_crs_info(auth_name="EPSG"):
        out.setdefault(info.name.lower(), int(info.code))
    return out


def _from_citation(gk: GeoKeys, explicit: bool = False):
    """A CRS named in the GeoTIFF citation: an EPSG CRS name or an "EPSG:nnnn" code.

    The citation keys (3073, 1026, 2049) are read first; some writers store the text in
    GeoAsciiParams without a key pointing to it, so the whole text is read last.
    With ``explicit`` (used for either CRS flag and GeoKey conflict checks), an explicit EPSG code
    anywhere in the citation wins over a CRS name, every EPSG code counts (not only one per name),
    and "EPSG: 4979" with a space is read."""
    names = _epsg_names()
    texts = [gk.value(key) for key in (3073, 1026, 2049)] + [gk.ascii]
    if explicit:
        for txt in texts:
            for m in re.finditer(r"(?i)\bepsg\s*[: ]\s*(\d{4,6})\b", str(txt or "")):
                try:
                    _pyproj().CRS.from_epsg(int(m.group(1)))
                    return int(m.group(1)), m.group(0)
                except Exception:  # noqa: BLE001
                    pass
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
    exact = _exact_horizontal(crs)
    _o = crs.source_crs if crs.is_bound else crs
    ell = bool(not _o.is_compound and (_o.is_geocentric or (len(_o.axis_info) > 2 and (_o.is_geographic or _o.is_projected))))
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
    if exact is not None and not exact.is_bound and _equivalent(exact, horizontal):
        exact = horizontal
    zax = None
    if not _o.is_compound and len(_o.axis_info) > 2:
        zax = (_o.axis_info[2].unit_conversion_factor, (_o.axis_info[2].direction or "").lower())
    return CrsInfo(source, crs, horizontal, epsg, repairs, raw, exact=exact, ellipsoidal_z=ell, z_axis=zax,
                   defined=_o)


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
    try:
        centre = ((hdr.mins[0] + hdr.maxs[0]) / 2, (hdr.mins[1] + hdr.maxs[1]) / 2)
        alt = _geokeys_info(gk, [], centre, explicit=True)  # the full GeoKeys reader (EPSG, user-defined, citation)
        if alt is not None and vertical_of(alt) is None and _vertical_code(gk) is not None:
            alt = _finish(alt.source, _with_vertical(alt.horizontal, gk, []), list(alt.repairs), alt.raw, centre=centre)
    except Exception:  # noqa: BLE001
        alt = None
    if alt is not None and (not same_crs(alt, info) or _vcode(vertical_of(alt)) != _vcode(vertical_of(info))):
        info.geokeys = alt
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
    return _geokeys_info(gk, repairs, centre)


def _geokeys_info(gk, repairs, centre, explicit=False):
    """The CRS the GeoKeys name: EPSG code, else a user-defined projection, else the citation."""
    pyproj = _pyproj()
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
    c = _from_citation(gk, explicit)
    if c is not None:
        code, txt = c
        repairs.append(f"Took the CRS from the GeoTIFF citation \"{txt}\".")
        return _finish("file_citation", pyproj.CRS.from_epsg(code), repairs, txt, centre=centre)
    return ud_info  # a user-defined projection that could not be identified, or None


def parse_source_crs(value: str):
    """Parse an EPSG code ("25832", "EPSG:25832") or WKT for either CRS flag.
    Only --source-crs accepts "local". Callers reject it for --target-crs.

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
    info = _finish(source, crs, repairs, v)
    ex = info.exact
    if ex is not None and ex.is_bound:
        # a real datum shift (TOWGS84) is part of what the person gave: keep it, also when labelling
        info.horizontal = ex
        if info.crs.is_compound:
            try:
                info.crs = pyproj.crs.CompoundCRS(name=info.crs.name, components=[ex, info.crs.sub_crs_list[1]])
            except Exception:  # noqa: BLE001
                pass
        else:
            info.crs = ex
        info.repairs = [r for r in info.repairs if not r.startswith("Dropped the datum shift")]
    elif ex is not None and not _equivalent(ex, info.horizontal):
        # the EPSG code was only a guess (e.g. confidence 25): the given definition stays
        info.horizontal = ex
        info.crs = ex if not info.crs.is_compound else \
            pyproj.crs.CompoundCRS(name=f"{ex.name} + {info.crs.sub_crs_list[1].name}",
                                   components=[ex, info.crs.sub_crs_list[1]])
        info.epsg = ex.to_epsg(min_confidence=90)
        info.repairs = [r for r in info.repairs if not r.startswith("Identified the CRS as")]
    return info, False


def crs_flags(source_crs, target_crs):
    """CLI flags to name in validation errors, in source/target order."""
    return tuple(flag for flag, value in (("--source-crs", source_crs), ("--target-crs", target_crs)) if value)


def resolve(file_info, source_value, mins, maxs, target_value=None, stale_info=None):
    """Combine the file CRS with --source-crs (relabel) and --target-crs (reproject).
    Returns (CrsInfo | None, notes).

    1. --source-crs (per file, set by a person): the CRS the coordinates ARE in. It replaces the file's
       CRS label; nothing moves. 'local': coordinates kept as stored, any file CRS dropped, never stops.
    2. --target-crs (per dataset): the CRS to deliver in. When the effective CRS (step 1, else the file's)
       differs, the points are reprojected into it (Kilian, 12 Dec 2026). Ignored for local data.
    Both: EPSG CRSs only (option C), metric output. The notes go to the log, not into the metadata JSON."""
    from . import plausible
    from .validate import Rejected

    notes: list = []
    if not source_value and not target_value:
        return file_info, notes
    flags = crs_flags(source_value, target_value)
    is_local = False
    effective = file_info
    if source_value:
        try:
            src, is_local = parse_source_crs(source_value)
        except ValueError as e:
            raise Rejected(f"The source CRS \"{source_value[:60]}\" cannot be used: {e}.") from e
        if is_local:
            if target_value:
                notes.append("The coordinates are local ('local' source CRS): the target CRS is not applied.")
            notes.append("Used the source CRS (local coordinates); the file's CRS, if any, is not used.")
            return None, notes
        effective = _relabel(file_info, src, mins, maxs, notes, flags, stale_info=stale_info)
    if not target_value:
        return effective, notes
    try:
        tgt, t_local = parse_source_crs(target_value)
    except ValueError as e:
        raise Rejected(f"The target CRS \"{target_value[:60]}\" cannot be used: {e}.") from e
    if t_local:
        raise Rejected("The target CRS cannot be 'local'; leave it out for local data.")
    _check_map_crs(tgt, "target CRS")
    check_target_metric(tgt)
    tgt = check_supported(tgt, "target CRS", flags)
    if effective is None:
        # A target asks for georeferenced output; without a known source it cannot be honoured.
        # Local data opt out explicitly with --source-crs local (the target is then not applied).
        raise Rejected(f"The file names no usable CRS for these coordinates, so they cannot be reprojected "
                       f"to the target CRS {label_full(tgt)}: give the file's CRS as the source CRS, "
                       "or 'local' for local coordinates.")
    check_supported(effective, "file's CRS" if not source_value else "source CRS", flags)
    _check_heights(effective, tgt)
    tv = vertical_of(tgt)
    if tv is not None and vertical_of(effective) is None:
        # the target's height system would only be a label on heights nobody named: one tile kept
        # as it is and another reprojected would end in different heights (Codex review 11.3)
        raise Rejected(f"The target CRS {label_full(tgt)} names the height system {tv.name}, but the file's "
                       f"heights have none ({label_full(effective)}). Give the height system with --source-crs "
                       f"(e.g. {label(effective)}+<height EPSG>), or a target without one.")
    if not same_crs(tgt, effective) or _height_units_differ(effective, tgt) or _height_not_metric(effective):
        return _reproject(effective, tgt, mins, maxs, notes)
    try:
        lon, lat = wgs84_points(tgt.exact or tgt.horizontal, mins, maxs)
        check_given_area(tgt, lon, lat, "the data")
    except Rejected:
        raise
    except Exception:  # noqa: BLE001
        pass
    notes.append(f"The data are already in the target CRS {label_full(tgt)}.")
    return effective, notes


def check_target_metric(tgt):
    """--target-crs is one CRS for the whole dataset, so it must be the CRS the outputs are written in:
    a projected CRS in metres. Degrees, feet or Earth-centred would end in a per-tile UTM zone, and the
    tiles would then not share the requested CRS (Codex review 11.2)."""
    from .validate import Rejected
    base = _base(tgt.exact or tgt.horizontal)
    raw = tgt.crs if tgt.crs is not None else base
    three_d = raw is not None and not raw.is_compound and len(raw.axis_info) > 2
    ok = base is not None and base.is_projected and not three_d and all(
        abs((a.unit_conversion_factor or 0) - 1.0) < 1e-12 for a in base.axis_info[:2])
    if not ok:
        kind = ("geographic (degrees)" if base is not None and base.is_geographic else
                "Earth-centred" if base is not None and base.is_geocentric else
                "a 3D projected CRS" if three_d else
                "not in metres")
        raise Rejected(f"The target CRS {label_full(tgt)} is {kind}; give a projected CRS in metres "
                       "(for example the UTM zone of the data, EPSG:326xx or EPSG:258xx).")


def _check_map_crs(src, role):
    from .validate import Rejected
    base = _base(src.exact or src.horizontal)
    if base is None or not (base.is_projected or base.is_geographic or base.is_geocentric):
        raise Rejected(f"The {role} {src.name} has no map coordinates (it is "
                       f"{'a height system only' if src.crs.is_vertical else 'an engineering or local CRS'}); "
                       "give a projected, geographic or Earth-centred CRS" + (", or 'local'." if role == "source CRS" else "."))


def _relabel(file_info, src, mins, maxs, notes, flags, stale_info=None):
    """--source-crs: the CRS the coordinates are in; it replaces the file's label (no reprojection).
    The file's height system stays when only a horizontal CRS is given."""
    from . import plausible
    from .validate import Rejected
    _check_map_crs(src, "source CRS")
    src = check_supported(src, "given CRS", flags)
    hard, soft = plausible.classify(src.exact or src.horizontal, mins, maxs, ll=wgs84_points, circular=True)
    if hard:
        raise Rejected(f"The source CRS {src.name} does not fit the data: {hard[0].rstrip('.')}.")
    sea = plausible.at_sea(soft)
    if sea:
        raise Rejected(f"The source CRS {src.name} puts the data at sea ({sea.split(': ', 1)[1].rstrip('.')}); "
                       "give the CRS that places it on land, or 'local'.")
    notes += [f"Warning about the source CRS {src.name}: {s_}" for s_ in soft]
    replaced = file_info  # what the note says was replaced (None: the file names no usable CRS)
    if file_info is None and stale_info is not None and (
            vertical_of(stale_info) is not None or stale_info.height_unit is not None or is_ellipsoidal(stale_info)
            or (stale_info.geokeys is not None and vertical_of(stale_info.geokeys) is not None)):
        file_info = stale_info  # only its height evidence is used below
    if file_info is not None and vertical_of(src) is None and not src.horizontal.is_geocentric \
            and not (src.ellipsoidal_z or is_ellipsoidal(src)):
        # A height system the file names stays when the person gives only a horizontal CRS
        # (Kilian, 11 Dec 2026): the given CRS says where the points lie, the file says what Z is.
        vertical = vertical_of(file_info)
        if vertical is None and file_info.geokeys is not None:
            vertical = vertical_of(file_info.geokeys)
        if vertical is not None:
            _check_vertical(vertical, "file's CRS", file_info.name, flags)
            pyproj = _pyproj()
            keep = src.exact if (src.exact is not None and src.exact.is_bound) else None
            compound = pyproj.crs.CompoundCRS(name=f"{src.crs.name} + {vertical.name}",
                                              components=[keep if keep is not None else src.crs, vertical])
            src = _finish("source_crs", compound, [], f"{src.raw} + {vertical.name}")
            if keep is not None:
                src.horizontal = src.exact = keep
                src.repairs = [r for r in src.repairs if not r.startswith("Dropped the datum shift")]
            notes.append(f"Kept the file's height system {vertical.name} with the source CRS.")
    elif file_info is not None and vertical_of(src) is None and vertical_of(file_info) is not None \
            and (src.ellipsoidal_z or is_ellipsoidal(src)):
        raise Rejected(f"The given CRS {src.name} has ellipsoidal heights; the file names {vertical_of(file_info).name}. "
                       "Converting needs a geoid model, which this tool does not apply.")
    if file_info is not None and vertical_of(src) is not None:
        # a given height system relabels Z only within the same datum and unit the file declares;
        # another datum (or ellipsoidal heights) needs a geoid model
        _check_heights(file_info, src)
    try:
        lon, lat = wgs84_points(src.exact or src.horizontal, mins, maxs)
        check_given_area(src, lon, lat, "the data")
    except Rejected:
        raise
    except Exception:  # noqa: BLE001
        pass
    if replaced is not None:
        notes.append(f"The source CRS ({src.name}) replaces the file's CRS {replaced.name} (no reprojection).")
    else:
        notes.append(f"Used the source CRS ({src.name}); the file names no usable CRS.")
    return src


def _shift_nonzero(crs) -> bool:
    """A BoundCRS whose datum shift (TOWGS84) moves the coordinates."""
    try:
        return any(abs(float(p.value)) > 1e-12 for p in crs.coordinate_operation.params)
    except Exception:  # noqa: BLE001
        return True


def _exact_horizontal(crs):
    """The horizontal CRS as the definition gives it; a zero datum shift is dropped, a real one kept."""
    pyproj = _pyproj()
    c = crs
    if c.is_bound and not _shift_nonzero(c):
        c = c.source_crs
    if c.is_compound:
        h = c.sub_crs_list[0]
    elif c.is_bound and c.source_crs.is_compound:
        h = pyproj.crs.BoundCRS(c.source_crs.sub_crs_list[0], c.target_crs, c.coordinate_operation)
    else:
        h = c
    if h.is_bound and not _shift_nonzero(h):
        h = h.source_crs
    if not h.is_bound and h.is_projected and len(h.axis_info) > 2:
        h = h.to_2d()  # ellipsoidal height axis: the height meaning is read from the full CRS
    return h


def is_ellipsoidal(info) -> bool:
    """Z of this CRS is an ellipsoidal height (Earth-centred, 3D geographic or 3D projected)."""
    if info.ellipsoidal_z:
        return True
    c = _base(info.crs)
    if c is None or c.is_compound:
        return False
    return bool(c.is_geocentric or (len(c.axis_info) > 2 and (c.is_geographic or c.is_projected)))


def _vcode(v):
    if v is None:
        return None
    try:
        return v.to_epsg(min_confidence=70) or v.name
    except Exception:  # noqa: BLE001
        return v.name


def _base(crs):
    return crs.source_crs if crs is not None and crs.is_bound else crs


def _equivalent(a, b) -> bool:
    try:
        return bool(a.equals(b, ignore_axis_order=True))
    except Exception:  # noqa: BLE001
        return False


def same_crs(a, b) -> bool:
    """The horizontal CRSs of two CrsInfos are the same: pyproj equivalence of the exact definitions
    (axis order and a zero TOWGS84 ignored); a real datum shift only matches the same shift."""
    ea, eb = a.exact or a.horizontal, b.exact or b.horizontal
    if ea.is_bound or eb.is_bound:
        return _equivalent(ea, eb)
    if _equivalent(ea, eb):
        return True
    ca, cb = ea.to_epsg(min_confidence=90), eb.to_epsg(min_confidence=90)
    return ca is not None and ca == cb


def same_horizontal(a, b) -> bool:
    """Kept for callers with bare pyproj CRSs."""
    a, b = _base(a), _base(b)
    if a is None or b is None:
        return a is b
    if _equivalent(a, b):
        return True
    ca, cb = a.to_epsg(min_confidence=90), b.to_epsg(min_confidence=90)
    return ca is not None and ca == cb


def vertical_of(info):
    """The height system of a CrsInfo, or None. A geoid grid named in the WKT (PROJ4_GRIDS) makes it a
    BoundCRS without a datum of its own; the height system is that one's source CRS."""
    c = _base(info.crs)
    return next((_base(x) for x in c.sub_crs_list if _base(x).is_vertical), None) if c.is_compound else None


def _height_not_metric(file_info) -> bool:
    """With either CRS flag, convert heights in feet to metres in the same datum
    even when the horizontal CRS stays the same."""
    fv = vertical_of(file_info)
    try:
        return fv is not None and abs(fv.axis_info[0].unit_conversion_factor - 1.0) > 1e-12
    except Exception:  # noqa: BLE001
        return False


def _height_units_differ(file_info, src) -> bool:
    """Same horizontal CRS, both name a height system of the same datum in different units
    (NAVD88 in US feet against NAVD88 in metres): Z is converted, so it goes the reprojection way."""
    fv, gv = vertical_of(file_info), vertical_of(src)
    if fv is None or gv is None:
        return False
    try:
        same_datum = bool(fv.datum and gv.datum and fv.datum.name == gv.datum.name)
        fu = fv.axis_info[0].unit_conversion_factor
        gu = gv.axis_info[0].unit_conversion_factor
    except Exception:  # noqa: BLE001
        return False
    return same_datum and abs(fu - gu) > 1e-12


def _given_is_geokeys(file_info, src) -> bool:
    """The given CRS is the one the file's GeoKeys name, where the WKT record names another
    (horizontal or height): the person chose between the file's own records."""
    alt = file_info.geokeys
    if alt is None or not same_crs(src, alt):
        return False
    gv = vertical_of(src)
    if gv is not None and _vcode(gv) != _vcode(vertical_of(alt)):
        return False
    if gv is None:
        # only a horizontal choice: it is a choice between the records only when they differ there
        return not same_crs(src, file_info)
    return not same_crs(src, file_info) or _vcode(gv) != _vcode(vertical_of(file_info))


def _check_heights(file_info, src):
    """A given height system of another datum than the file's (or than ellipsoidal heights) would
    need a geoid model: stop instead of relabelling or silently keeping the heights."""
    from .validate import Rejected
    gv = vertical_of(src)
    if gv is None:
        return
    if file_info.height_unit is not None and vertical_of(file_info) is None and \
            abs(gv.axis_info[0].unit_conversion_factor - file_info.height_unit) > 1e-9:
        raise Rejected(f"The file declares its heights in {'metres' if file_info.height_unit == 1.0 else 'feet'}; "
                       f"the given CRS names {gv.name} in {gv.axis_info[0].unit_name}. Give the horizontal CRS "
                       "alone, or a height system in the file's unit.")
    if _geogcs_angle_unit_is_meter(file_info.raw or "") and "VERT_CS" in (file_info.raw or "").upper():
        # a RIEGL "Meter" WKT repaired to its 2D EPSG code had a VERT_CS (ellipsoidal heights)
        raise Rejected(f"The file's WKT names its own height system; the given CRS names {gv.name}. Converting "
                       "heights between datums needs a geoid model, which this tool does not apply: give the "
                       "horizontal CRS alone to keep the file's heights.")
    fv = vertical_of(file_info)
    if fv is not None and (fv.axis_info[0].direction or "").lower() != "up":
        raise Rejected(f"The file's height system {fv.name} is a depth (axis {fv.axis_info[0].direction}); "
                       f"the given CRS names {gv.name}. Depths are not relabelled as heights.")
    if fv is not None:
        if fv.datum is not None and gv.datum is not None and fv.datum.name == gv.datum.name:
            return
        have = fv.name
    elif is_ellipsoidal(file_info):
        have = "ellipsoidal heights"
    else:
        return
    raise Rejected(f"The file has {have}; the given CRS names {gv.name}. Converting heights between "
                   "datums needs a geoid model, which this tool does not apply: give the horizontal CRS "
                   "alone to keep the file's heights, or a CRS with the same height datum.")


def check_given_area(src, lon, lat, what="the data"):
    """Stop when the points (lon, lat in WGS 84) lie outside the given CRS's area of use (+ margin);
    a compound CRS's own area (e.g. a national height system) counts."""
    from . import plausible
    from .validate import Rejected
    import numpy as np
    lon, lat = np.asarray(lon, dtype=float), np.asarray(lat, dtype=float)
    if not (np.all(np.isfinite(lon)) and np.all(np.isfinite(lat))):
        raise Rejected(f"The CRS {src.name} cannot place {what}: they do not map to longitudes/latitudes.")
    _check_vertical_area(src, lon, lat, what)
    aou = None
    for c in (src.crs, _base(src.exact or src.horizontal)):
        try:
            aou = _base(c).area_of_use
        except Exception:  # noqa: BLE001
            aou = None
        if aou is not None:
            break
    if aou is None:
        return
    m = plausible.MARGIN_DEG
    inside = _in_lon(lon, aou.west, aou.east, m) & (lat >= aou.south - m) & (lat <= aou.north + m)
    if not bool(np.all(inside)):
        raise Rejected(f"The source CRS {src.name} does not fit the data: {what} (centre {lon[0]:.4f}, "
                       f"{lat[0]:.4f}) lie outside its area of use ({aou.name.split(':')[0].rstrip('.')}).")


def _check_vertical_area(src, lon, lat, what):
    """A height system has its own area of use (e.g. DHHN2016: Germany); a compound CRS built from a
    horizontal CRS and a height system may have no registered area, so check the height system's."""
    from . import plausible
    from .validate import Rejected
    import numpy as np
    v = vertical_of(src)
    if v is None:
        return
    try:
        aou = v.area_of_use
    except Exception:  # noqa: BLE001
        aou = None
    if aou is None:
        return
    m = plausible.MARGIN_DEG
    inside = _in_lon(lon, aou.west, aou.east, m) & (lat >= aou.south - m) & (lat <= aou.north + m)
    if not bool(np.all(inside)):
        raise Rejected(f"The height system {v.name} does not fit the data: {what} (centre {float(lon[0]):.4f}, "
                       f"{float(lat[0]):.4f}) lie outside its area of use ({aou.name.split(':')[0].rstrip('.')}).")


def recheck_area(info, mins, maxs):
    """Check the effective source and any reprojection target against the bounds of the
    points read. The header bounds used to resolve --source-crs and --target-crs may be stale."""
    if info is None:
        return
    if info.reproject_to is not None:
        # both: the CRS the points are in (the given source, or the file's) and the target
        try:
            lon, lat = wgs84_points(info.exact or info.horizontal, mins, maxs)
        except Exception:  # noqa: BLE001
            lon = None
        if lon is not None:
            check_given_area(info, lon, lat, "the points read")
        check_reproject_area(info, info.reproject_to, mins, maxs)
        return
    try:
        lon, lat = wgs84_points(info.exact or info.horizontal, mins, maxs)
    except Exception:  # noqa: BLE001
        return
    check_given_area(info, lon, lat, "the points read")


def label(info) -> str:
    return f"EPSG:{info.epsg}" if info.epsg else info.name


def label_full(info) -> str:
    """Horizontal and height system, e.g. EPSG:25832+7837."""
    v = vertical_of(info)
    if v is None:
        return label(info)
    code = v.to_epsg(min_confidence=70)
    return f"{label(info)}+{code if code else v.name}"


def wgs84_points(crs, mins, maxs):
    """Centre and corners (lon, lat) in WGS 84 of header-like bounds in ``crs`` (any unit, datum or
    prime meridian; plausible._ll_points takes geographic coordinates as WGS 84 degrees)."""
    from . import plausible
    import numpy as np
    pyproj = _pyproj()
    base = _base(crs)
    if base.is_geographic and not _equivalent(base, pyproj.CRS.from_epsg(4326)):
        x0, y0, _ = mins
        x1, y1, _ = maxs
        xs = np.array([(x0 + x1) / 2, x0, x0, x1, x1])
        ys = np.array([(y0 + y1) / 2, y0, y1, y0, y1])
        lon, lat = pyproj.Transformer.from_crs(crs, 4326, always_xy=True).transform(xs, ys)
        return np.asarray(lon, dtype=float), np.asarray(lat, dtype=float)
    return plausible._ll_points(crs, mins, maxs)


def _in_lon(lon, west, east, margin):
    """Longitudes inside [west - margin, east + margin] on the circle (antimeridian safe)."""
    import numpy as np
    span = (east - west) % 360.0
    if span == 0 and east != west:
        span = 360.0
    full = span + 2 * margin
    if full >= 360.0:
        return np.ones_like(np.asarray(lon, dtype=float), dtype=bool)
    return ((np.asarray(lon, dtype=float) - (west - margin)) % 360.0) <= full


def check_reproject_area(file_info, src, mins, maxs):
    """Stop when the data in the effective source CRS lie outside the target's area of use (+ margin).
    The compound CRS's own area is used when it has one (e.g. a national height system)."""
    from . import plausible
    from .validate import Rejected
    import numpy as np
    try:
        lon, lat = wgs84_points(file_info.exact or file_info.horizontal, mins, maxs)
    except Exception as e:  # noqa: BLE001
        raise Rejected(f"The data cannot be placed with the file's CRS {label(file_info)} ({e}).") from e
    if not (np.all(np.isfinite(lon)) and np.all(np.isfinite(lat))):
        raise Rejected(f"The data cannot be placed with the file's CRS {label(file_info)}.")
    _check_vertical_area(src, lon, lat, "the data")
    aou = None
    for c in (src.crs, _base(src.exact or src.horizontal)):
        try:
            aou = _base(c).area_of_use
        except Exception:  # noqa: BLE001
            aou = None
        if aou is not None:
            break
    if aou is None:
        return
    m = plausible.MARGIN_DEG
    inside = _in_lon(lon, aou.west, aou.east, m) & (lat >= aou.south - m) & (lat <= aou.north + m)
    if not bool(np.all(inside)):
        raise Rejected(f"The data (centre {lon[0]:.4f}, {lat[0]:.4f} in the file's CRS {label(file_info)}) lie "
                       f"outside the area of use of the given CRS {src.name} "
                       f"({aou.name.split(':')[0].rstrip('.')}); it cannot be reprojected there.")


def _reproject(file_info, src, mins, maxs, notes=None):
    """The effective CRS (file's, or relabelled) stays the source of the coordinates; the points are
    reprojected into the target CRS. Stops when the data lie outside the target's area of use."""
    import dataclasses
    check_reproject_area(file_info, src, mins, maxs)
    base = _base(src.exact or src.horizontal)
    unit = base.axis_info[0].unit_name if base.axis_info else ""
    metric_note = "" if (base.is_projected and "foot" not in (unit or "").lower()) else \
        " (it is not in metres: then to metres in its UTM zone)"
    note = (f"CRS {label_full(file_info)} differs from the target CRS {label_full(src)}: "
            f"reprojected to {label_full(src)}{metric_note}")
    reps = list(file_info.repairs)
    if file_info.exact is not None and file_info.exact.is_bound:
        reps = [r for r in reps if not r.startswith("Dropped the datum shift")]  # it is applied
    out = (notes or []) + [note]
    return dataclasses.replace(file_info, repairs=reps, reproject_to=src), out


def _unit_ok(axis, kinds) -> bool:
    name = (axis.unit_name or "").lower()
    if "metre" in kinds and (abs(axis.unit_conversion_factor - 1.0) < 1e-12 or name in ("metre", "meter")):
        return True
    if "foot" in kinds and ("foot" in name or "feet" in name):
        return True
    if "degree" in kinds and "degree" in name:
        return True
    return False


def _unsupported(role, name, why, flags):
    from .validate import Rejected
    subject = f"{role} {name}" if name is not None else role
    context = f"with {'/'.join(flags)}" if len(flags) > 1 else f"for {flags[0]}"
    if role == "target CRS":
        hint = "Give a projected CRS in metres as EPSG code."
    elif "--source-crs" not in flags:
        # the file's own CRS cannot be reprojected from: the person names it
        hint = ("Give the file's CRS as an EPSG code with --source-crs (metric, feet, degree or Earth-centred, "
                "optionally + an EPSG height system), or 'local'.")
    else:
        hint = "Give the EPSG code of a metric, feet, degree or Earth-centred CRS (optionally + an EPSG height system)."
    return Rejected(f"The {subject} is not supported {context}: {why}. {hint}")


def check_supported(info, role, flags):
    """A CRS used for --source-crs relabelling or --target-crs reprojection must be an EPSG CRS (the
    definition matches the EPSG database, a WKT may be given) in metres, feet or degrees, or
    Earth-centred, with an upward height axis. Anything else stops with the reason, instead of a
    guess (12 Dec 2026, Codex review 3). Returns ``info`` with a matching EPSG compound definition,
    so its area of use is known."""
    pyproj = _pyproj()

    def stop(why):
        raise _unsupported(role, info.name, why, flags)
    h = info.exact or info.horizontal
    hb = _base(h)
    if h.is_bound and (hb.is_geocentric or len(hb.axis_info) > 2):
        stop("an Earth-centred or 3D definition with a datum shift (TOWGS84)")
    c0 = _base(info.crs)
    if c0 is not None and c0.is_compound and (len(c0.sub_crs_list) != 2 or not c0.sub_crs_list[1].is_vertical):
        stop("it combines other parts than a horizontal CRS and a height system")
    code = hb.to_epsg(min_confidence=70)
    ok = code is not None and _equivalent(pyproj.CRS.from_epsg(code), hb)
    if role == "given CRS" and info.defined is not None and not info.defined.is_compound and hb.is_projected \
            and len(info.defined.axis_info) > 2:
        stop("it is a 3D projected CRS (ellipsoidal heights would need a 3D transformation); give its 2D EPSG code")
    if not ok and info.defined is not None and not info.defined.is_compound and len(info.defined.axis_info) > 2:
        c3 = info.defined.to_epsg(min_confidence=70)  # a 3D EPSG CRS (e.g. 9895) whose 2D part has no code
        ok = c3 is not None and _equivalent(pyproj.CRS.from_epsg(c3), info.defined)
    if not ok:
        stop("its definition matches no CRS of the EPSG database")
    meter = _meter_repair_mismatch(info)
    if meter:
        stop(meter)
    if hb.is_projected and not _unit_ok(hb.axis_info[0], ("metre", "foot")):
        stop(f"its unit is {hb.axis_info[0].unit_name}")
    if hb.is_geographic and not _unit_ok(hb.axis_info[0], ("degree",)):
        stop(f"its angles are in {hb.axis_info[0].unit_name}")
    if info.z_axis is not None and not hb.is_geocentric:
        zf, zd = info.z_axis
        if zd and zd != "up":
            stop(f"its height axis points {zd}")
        if hb.is_projected and abs(zf - hb.axis_info[0].unit_conversion_factor) > 1e-12:
            stop("its height axis has another unit than its map coordinates")
        if abs(zf - 1.0) > 1e-12:
            stop("its ellipsoidal heights are not in metres")
    v = vertical_of(info)
    if v is not None:
        _check_vertical(v, role, info.name, flags)
        if not h.is_bound:
            try:
                ccode = info.crs.to_epsg(min_confidence=70)
                if ccode and _equivalent(pyproj.CRS.from_epsg(ccode), _base(info.crs)):
                    info.crs = pyproj.CRS.from_epsg(ccode)  # the EPSG compound, with its area of use
            except Exception:  # noqa: BLE001
                pass
    return info


def _check_vertical(v, role, name, flags):
    """A height system the tool keeps or labels with: EPSG, upward axis, metres or feet."""
    pyproj = _pyproj()

    def stop(why):
        raise _unsupported(role, name, why, flags)
    vcode = v.to_epsg(min_confidence=70)
    if vcode is None or not _equivalent(pyproj.CRS.from_epsg(vcode), v):
        stop(f"its height system {v.name} matches no EPSG height system")
    ax = v.axis_info[0]
    if (ax.direction or "").lower() != "up":
        stop(f"its height system {v.name} is a depth (axis {ax.direction})")
    if not _unit_ok(ax, ("metre", "foot")):
        stop(f"its height unit is {ax.unit_name}")


_METER_UNIT = re.compile(r'UNIT\["Meter",\s*1(?:\.0*)?(?:\s*,\s*AUTHORITY\["EPSG",\s*"9001"\])?\]', re.IGNORECASE)


def _meter_repair_mismatch(info):
    """For either CRS flag, the RIEGL WKT with its "Meter" angle unit corrected must be
    equivalent to the EPSG CRS it claims."""
    raw = info.raw or ""
    if not _geogcs_angle_unit_is_meter(raw):
        return None
    pyproj = _pyproj()
    for m in re.finditer(r"(?i)TOWGS84\s*[\[(]([^\])]*)[\])]", raw):
        if any(abs(float(x)) > 1e-12 for x in re.findall(r"-?\d+(?:\.\d*)?(?:[eE][-+]?\d+)?", m.group(1))):
            return "its WKT has the \"Meter\" angle unit and a datum shift (TOWGS84); it cannot be repaired safely"
    i = raw.upper().find("GEOGCS[")
    fixed = raw[:i] + _METER_UNIT.sub('UNIT["degree",0.0174532925199433]', raw[i:], count=1)
    try:
        given = _base(pyproj.CRS.from_wkt(fixed))
        claimed = pyproj.CRS.from_epsg(info.epsg) if info.epsg else None
    except Exception:  # noqa: BLE001
        return "its WKT with the \"Meter\" angle unit cannot be checked against its EPSG code"
    if claimed is None:
        return "its WKT with the \"Meter\" angle unit names no EPSG code"
    g = _base(given.sub_crs_list[0] if given.is_compound else given)
    c = _base(claimed.sub_crs_list[0] if claimed.is_compound else claimed)
    if given.is_compound and len(given.sub_crs_list) > 1:
        v = given.sub_crs_list[1]  # RIEGL writes ellipsoidal heights as a VERT_CS: up, in metres
        ax = v.axis_info[0] if v.axis_info else None
        if ax is None or (ax.direction or "").lower() != "up" or abs(ax.unit_conversion_factor - 1.0) > 1e-12:
            return f"its WKT (with the \"Meter\" angle unit) has a height axis that is not up in metres"
    if _equivalent(g, c) or _same_definition(g, c):
        return None
    return f"its WKT (with the \"Meter\" angle unit) is not the same CRS as EPSG:{info.epsg}, the code it claims"


def _same_definition(g, c) -> bool:
    """Name-agnostic comparison (RIEGL writers use odd datum/CRS names): kind, ellipsoid, prime
    meridian, projection method and parameter values in SI units, and the axis unit."""
    try:
        if (g.is_projected, g.is_geographic) != (c.is_projected, c.is_geographic):
            return False
        ge, ce = g.ellipsoid, c.ellipsoid
        if abs(ge.semi_major_metre - ce.semi_major_metre) > 1e-3 or abs(ge.inverse_flattening - ce.inverse_flattening) > 1e-6:
            return False
        gpm, cpm = g.prime_meridian, c.prime_meridian
        if abs(gpm.longitude * gpm.unit_conversion_factor - cpm.longitude * cpm.unit_conversion_factor) > 1e-12:
            return False
        if len(g.axis_info) > 2:
            # COMPD_CS with an ellipsoidal VERT_CS (RIEGL) is read as a 3D CRS: the height axis must be up, metres
            z = g.axis_info[2]
            if (z.direction or "").lower() != "up" or abs(z.unit_conversion_factor - 1.0) > 1e-12:
                return False
        for ga, ca in zip(g.axis_info[:2], c.axis_info[:2]):
            if (ga.direction or "").lower() != (ca.direction or "").lower() or \
                    abs(ga.unit_conversion_factor - ca.unit_conversion_factor) > 1e-12:
                return False
        if g.is_projected:
            go, co = g.coordinate_operation, c.coordinate_operation
            if go is None or co is None or (go.method_code or go.method_name) != (co.method_code or co.method_name):
                return False
            gp = {(p.code or p.name): p.value * p.unit_conversion_factor for p in go.params}
            cp = {(p.code or p.name): p.value * p.unit_conversion_factor for p in co.params}
            if set(gp) != set(cp) or any(abs(gp[k] - cp[k]) > 1e-9 * max(1.0, abs(cp[k])) for k in gp):
                return False
        return True
    except Exception:  # noqa: BLE001
        return False


_LINEAR_OK = {9001, 9002, 9003}      # metre, foot, US survey foot
_ANGULAR_OK = {9102, 9122}           # degree


def check_geokeys_with_source(hdr, info, flags, role="file's CRS"):
    """With either CRS flag, the GeoKeys must not declare units or height systems the tool would read
    wrongly (km, grads, a user-defined or unknown height system). Returns ``info`` with the height
    system the GeoKeys name, when they name one and ``info`` has none (user-defined, citation)."""
    gk = read_geokeys(hdr)
    if gk is None:
        return info

    def stop(why):
        raise _unsupported(role, None, f"its GeoKeys declare {why}", flags)
    if info is None:
        centre0 = ((hdr.mins[0] + hdr.maxs[0]) / 2, (hdr.mins[1] + hdr.maxs[1]) / 2)
        try:
            info = _geokeys_info(gk, [], centre0, explicit=True)  # e.g. "EPSG: 4805" the 1.3.0 reader misses
        except Exception:  # noqa: BLE001
            info = None
    if info is not None and info.source == "file_citation":
        centre0 = ((hdr.mins[0] + hdr.maxs[0]) / 2, (hdr.mins[1] + hdr.maxs[1]) / 2)
        again = _geokeys_info(gk, list(info.repairs), centre0, explicit=True)
        if again is not None:
            info = again
    for key, ok, what in ((3076, _LINEAR_OK, "a linear unit"), (2052, _LINEAR_OK, "a linear unit"),
                          (4099, _LINEAR_OK, "a height unit"), (2054, _ANGULAR_OK, "an angular unit")):
        v = gk.value(key)
        if v not in (None, 0) and int(v) not in ok:
            stop(f"{what} with code {int(v)}")
    vk = gk.value(4096)
    vcrs = None
    if vk not in (None, 0):
        vk = int(vk)
        if vk == 32767:
            stop("a user-defined height system")
        try:
            vcrs = _pyproj().CRS.from_epsg(vk)
        except Exception:  # noqa: BLE001
            stop(f"the unknown height system code {vk}")
        if not vcrs.is_vertical:
            stop(f"the height system code {vk}, which is not a height system")
        _check_vertical(vcrs, role, f"EPSG:{vk}", flags)
        if info is not None and (info.source != "file_wkt" or vertical_of(info) is None):
            # declared by the GeoKeys and not overruled by a WKT height system; kept if the CRS is dropped
            info.height_unit = vcrs.axis_info[0].unit_conversion_factor
    hunit = gk.value(4099)
    if hunit not in (None, 0):
        f_ = {9001: 1.0, 9002: 0.3048, 9003: 0.3048006096012192}[int(hunit)]
        if vcrs is not None and abs(vcrs.axis_info[0].unit_conversion_factor - f_) > 1e-9:
            stop(f"height unit code {int(hunit)} for EPSG:{vk}, whose unit is {vcrs.axis_info[0].unit_name}")
        if vcrs is None and int(hunit) != 9001:
            # metres without a height system is the usual LAStools pattern; feet would be misread
            stop(f"heights in feet (unit code {int(hunit)}) without a height system")
        if vcrs is None and info is not None:
            h_ = _base(info.exact or info.horizontal)
            if h_.is_projected and abs(h_.axis_info[0].unit_conversion_factor - f_) > 1e-9:
                stop(f"heights in metres while its map coordinates are in {h_.axis_info[0].unit_name}")
            info.height_unit = f_
    if info is None and any(gk.value(k) not in (None, 0) for k in (4096, 4099, 3076, 2052, 2054)):
        stop("units or a height system but no horizontal CRS the tool can read")
    lunit = gk.value(3076) or gk.value(2052)
    if lunit not in (None, 0) and info is not None:
        f_ = {9001: 1.0, 9002: 0.3048, 9003: 0.3048006096012192}[int(lunit)]
        h_ = _base(info.exact or info.horizontal)
        if h_.is_projected and abs(h_.axis_info[0].unit_conversion_factor - f_) > 1e-9:
            stop(f"linear unit code {int(lunit)} for a CRS in {h_.axis_info[0].unit_name}")
    if info is not None and info.source == "file_wkt" and vertical_of(info) is None and vcrs is not None \
            and not info.ellipsoidal_z and (info.exact is info.horizontal or (info.exact is not None and info.exact.is_bound)):
        # (a custom WKT gets no height attached: it is either relabelled to the GeoKeys or stopped later)
        # the WKT names no height system, the GeoKeys do: the file says what Z is
        try:
            centre = ((hdr.mins[0] + hdr.maxs[0]) / 2, (hdr.mins[1] + hdr.maxs[1]) / 2)
            exact = info.exact
            base_h = exact if (exact is not None and exact.is_bound) else info.crs
            comp = _pyproj().crs.CompoundCRS(name=f"{info.crs.name} + {vcrs.name}", components=[base_h, vcrs])
            keep_geokeys = info.geokeys
            info = _finish(info.source, comp, list(info.repairs), info.raw, centre=centre)
            info.geokeys = keep_geokeys
            if exact is not None and exact.is_bound:
                info.exact = info.horizontal = exact  # keep the datum shift
        except Exception:  # noqa: BLE001
            stop("a height system that cannot be combined with the WKT's CRS")
    if info is not None and info.source in ("file_geokeys", "file_citation") and vertical_of(info) is None \
            and _vertical_code(gk) is not None and info.exact is not info.horizontal:
        stop("a height system next to a CRS that is not an exact EPSG definition")
    if info is not None and info.source in ("file_geokeys", "file_citation") and vertical_of(info) is None \
            and _vertical_code(gk) is not None:
        try:
            centre = ((hdr.mins[0] + hdr.maxs[0]) / 2, (hdr.mins[1] + hdr.maxs[1]) / 2)
            info = _finish(info.source, _with_vertical(info.horizontal, gk, []), list(info.repairs), info.raw,
                           centre=centre)
        except Exception:  # noqa: BLE001
            stop("a height system that cannot be combined with its horizontal CRS")
    return info
