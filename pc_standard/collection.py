"""Port of src/run_collection.R (3dtrees-pc-standard 1.2.1)."""
from __future__ import annotations

import math
import os
import re

import numpy as np

from . import geo
from .lasio import column_layout, decode_points, iter_raw_chunks, read_header
from .resources import Resources
from .rjson import NULL, RDataFrame, RList, RVec, dumps_pretty
from .single import RError
from .stats import StatsSet

R_CLASS = {"dbl": "numeric", "int": "integer", "lgl": "logical"}



def _is_std130_output(hdr) -> bool:
    """The tile was written by standardization 1.3.x (its CRS was checked or given then)."""
    return (hdr.generating_software or "").startswith("3Dtrees pc-standard 1.3")


def list_las_files(folder: str) -> list[str]:
    """list.files(f, pattern = "\\.la[sz]$", full.names = TRUE, ignore.case = TRUE)."""
    if not os.path.isdir(folder):
        return []
    names = [n for n in os.listdir(folder) if re.search(r"\.la[sz]$", n, flags=re.IGNORECASE)]
    names.sort(key=r_collate_key)
    return [os.path.join(folder, n) for n in names]


_PUNCT = " _-,;:!?.'\"()[]{}@*/\\&#%`^+<=>|~$"


def _primary(ch: str):
    if ch in _PUNCT:
        return (0, _PUNCT.index(ch))
    if ch.isdigit():
        return (1, ord(ch))
    if ch.isalpha():
        return (2, ch.lower())
    return (3, ord(ch))


def r_collate_key(s: str):
    """sort() order of R in the 1.2.1 image (glibc en_US.UTF-8 / ISO 14651):
    punctuation < digits < letters, case ignored first, lower case before upper case."""
    return (tuple(_primary(c) for c in s), tuple(0 if c.islower() else 1 for c in s))


def r_format_num(x: float, digits: int = 7) -> str:
    """R ``format(x, digits = 7)`` of one double (as used by sf's st_as_text)."""
    if x != x:
        return "NaN"
    if math.isinf(x):
        return "Inf" if x > 0 else "-Inf"
    if x == 0:
        return "0"
    neg = x < 0
    a = abs(x)
    s = "%.*e" % (digits - 1, a)
    mant, exp = s.split("e")
    kp = int(exp)
    mdigits = mant.replace(".", "").rstrip("0")
    nsig = max(1, len(mdigits))
    if kp >= 0:
        rgt = max(0, nsig - kp - 1)
        left = kp + 1
    else:
        rgt = nsig - kp - 1
        left = 1
    wf = neg + left + (rgt + 1 if rgt > 0 else 0)
    we = neg + (nsig + 1 if nsig > 1 else 1) + (5 if abs(kp) >= 100 else 4)
    if wf <= we:
        return "%.*f" % (rgt, x)
    m = "%.*e" % (nsig - 1, x)
    mm, ee = m.split("e")
    e = int(ee)
    return f"{mm}e{'+' if e >= 0 else '-'}{abs(e):02d}"


def multipolygon_wkt(rings: list[np.ndarray]) -> str:
    parts = []
    for r in rings:
        parts.append("((" + ", ".join(f"{r_format_num(float(x))} {r_format_num(float(y))}" for x, y in r) + "))")
    return "MULTIPOLYGON (" + ", ".join(parts) + ")"


def crs_list_json(c: geo.Crs) -> RList:
    return RList.named([("input", RVec("chr", [c.input])), ("wkt", RVec("chr", [c.wkt]))])


def sphere_centroid(rings: list[np.ndarray]) -> tuple[float, float]:
    """Centroid of lon/lat polygons on the sphere (s2 area centroid, small-triangle form)."""
    total = np.zeros(3)
    for r in rings:
        lon = np.radians(r[:, 0])
        lat = np.radians(r[:, 1])
        v = np.column_stack([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)])
        a = v[0]
        for i in range(1, len(v) - 1):
            b, c = v[i], v[i + 1]
            # signed area-weighted centroid of triangle (a, b, c)
            cr = np.cross(b - a, c - a)
            area = np.dot(cr, (a + b + c) / 3.0) / 2.0
            total += area * (a + b + c) / 3.0
    nrm = np.linalg.norm(total)
    if nrm == 0:
        raise ValueError("degenerate")
    total /= nrm
    # the hull rings are clockwise (negative signed area); s2 builds the loops
    # with the smaller-area interpretation, i.e. the polygons themselves
    if np.dot(total, _mean_vec(rings)) < 0:
        total = -total
    return math.degrees(math.atan2(total[1], total[0])), math.degrees(math.asin(max(-1.0, min(1.0, total[2]))))


def _geom(ring):
    """Convex hull geometry of a closed hull ring: Polygon, or LineString/Point for 1-2 point tiles."""
    import shapely

    return shapely.convex_hull(shapely.multipoints(np.asarray(ring, dtype=float)))


def _mean_vec(rings):
    v = np.zeros(3)
    for r in rings:
        lon = np.radians(r[:, 0])
        lat = np.radians(r[:, 1])
        v += np.column_stack([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)]).sum(axis=0)
    return v


def _s2_invalid_multipolygon(rings) -> bool:
    """s2 rejects a MULTIPOLYGON whose polygons' boundaries cross or touch (sf then
    falls back to the bbox centre in collection_centroid)."""
    import shapely

    polys = [_geom(r) for r in rings]
    for i in range(len(polys)):
        for j in range(i + 1, len(polys)):
            if shapely.intersects(polys[i].boundary, polys[j].boundary):
                return True
    return False


def is_valid_wgs84_point(lon, lat) -> bool:
    try:
        lon = float(lon)
        lat = float(lat)
    except (TypeError, ValueError):
        return False
    return math.isfinite(lon) and math.isfinite(lat) and -180 <= lon <= 180 and -90 <= lat <= 90


def _base_geocentric(ci) -> bool:
    h = ci.exact or ci.horizontal
    h = h.source_crs if h is not None and h.is_bound else h
    return bool(h is not None and h.is_geocentric)


def _height_errors(heights, *, target=None, off_target=()) -> list[str]:
    """Compare the georeferenced tiles' height systems, in metres when a target is set."""
    from . import crsread

    errors = []
    bad = []
    for name, vertical in heights:
        if vertical is None:
            continue
        axis = vertical.axis_info[0]
        upward = (axis.direction or "").lower() == "up"
        unit_ok = target is None or abs(axis.unit_conversion_factor - 1.0) < 1e-9
        if not (upward and unit_ok):
            bad.append(name)
    if bad:
        if target is not None:
            errors.append("Tiles whose heights are not upward metres (standardize them with --target-crs "
                          f"first): {', '.join(bad)}.")
        else:
            errors.append(f"Tiles whose heights are not upward: {', '.join(bad)}.")

    def matches(a, b, *, datum_only=False):
        if a is None or b is None:
            return a is b
        if a.datum is None or b.datum is None or a.datum.name != b.datum.name:
            return False
        if datum_only:
            return True
        axis_a, axis_b = a.axis_info[0], b.axis_info[0]
        return (abs(axis_a.unit_conversion_factor - axis_b.unit_conversion_factor) < 1e-9
                and (axis_a.direction or "").lower() == (axis_b.direction or "").lower())

    tv = crsread.vertical_of(target) if target is not None else None
    if tv is not None:
        # The single-file step writes metres even when the target names heights in feet.
        excluded = set(off_target).union(bad)
        different = [name for name, v in heights if name not in excluded and not matches(v, tv, datum_only=True)]
        if different:
            errors.append(f"Tiles without the target's height system {tv.name}: {', '.join(different)}.")
    elif not off_target:
        ref_name, ref = heights[0]
        different = [name for name, v in heights[1:] if not matches(v, ref)]
        if different and target is None:
            details = ", ".join(f"{name} ({v.name if v is not None else 'none'})" for name, v in heights)
            errors.append(f"The tiles do not share one height system: {details}.")
        elif different:
            errors.append(f"The tiles do not share one height system ({ref_name}: "
                          f"{ref.name if ref is not None else 'none'}; differing: {', '.join(different)}).")
    return errors


def run_collection(f: str, output_folder: str, approx_lon, approx_lat, res: Resources,
                   source_crs: str | None = None, log=None, target_crs: str | None = None) -> None:
    from . import crsread
    flags = crsread.crs_flags(source_crs, target_crs)
    files = list_las_files(f)
    files_info = []
    heights = []
    for i, file in enumerate(files, start=1):
        from .validate import Rejected, check_input
        try:
            hdr = check_input(file)
        except Rejected as e:
            raise Rejected(f"{os.path.basename(file)}: {e}") from e
        layout = column_layout(hdr)
        _is_loc = bool(source_crs and source_crs.strip().lower() == "local")
        if _is_loc:
            try:  # local never stops on broken CRS records (they are not used)
                _ci = crsread.read_crs(hdr)
            except Exception:  # noqa: BLE001
                _ci = None
        else:
            _ci = crsread.read_crs(hdr)
        # with a target the tiles must ALREADY be in it: the source is not applied before the gate
        _src = source_crs if (_is_loc or not target_crs) else None
        if (source_crs or target_crs) and not _is_loc:
            _ci = crsread.check_geokeys_with_source(hdr, _ci, flags)
        if _ci is not None:
            from . import plausible
            # A 1.3.0 single-file output already passed this test, or carries the CRS a person
            # gave with --source-crs, which the collection step may not receive (Galaxy
            # wrapper). Only hard reasons (the data cannot be in this CRS) drop it here.
            if source_crs or target_crs:
                hard, soft = plausible.classify(_ci.exact or _ci.horizontal, hdr.mins, hdr.maxs,
                                                ll=crsread.wgs84_points, circular=True)
            else:  # 1.3.0 behaviour, unchanged
                hard, soft = plausible.classify(_ci.horizontal, hdr.mins, hdr.maxs)
            if hard or (soft and not _is_std130_output(hdr)):
                _ci = None
        if source_crs and _src is None:
            (log.warn if log is not None else print)(
                f"{os.path.basename(file)}: the source CRS is not applied with a target CRS; the tiles are checked as written.")
        _ci, _notes = crsread.resolve(_ci, _src, hdr.mins, hdr.maxs)
        if source_crs and _ci is not None and _base_geocentric(_ci):
            from .validate import Rejected as _Rj
            raise _Rj(f"{os.path.basename(file)}: Earth-centred tiles are not summarised directly; run the "
                      "single-file step first (it converts them to UTM).")
        for n_ in _notes:  # log only (3DT-3544)
            (log.warn if log is not None else print)(f"{os.path.basename(file)}: {n_}")
        if _ci is not None:
            # Keep the vertical CRS before selecting the horizontal part for geometry.
            heights.append((os.path.basename(file), crsread.vertical_of(_ci)))
            _full = _ci.to_sf_crs()
            _ex = (_ci.exact or _ci.horizontal) if source_crs else _ci.horizontal
            if _ex is _ci.horizontal:
                crs = geo.Crs(_full.input, _full.wkt, _full.epsg, _ci.horizontal)
            else:
                # the exact definition (custom projection, real datum shift), not a near-match EPSG code
                crs = geo.Crs(_ex.name, _ex.to_wkt("WKT2_2019", pretty=True), None, _ex)
        else:
            crs = geo.NA_CRS
        stats = StatsSet(layout, hdr.point_count)
        hull = geo.HullAccumulator()
        n = 0
        from concurrent.futures import ThreadPoolExecutor
        from .lasio import iter_decoded
        with ThreadPoolExecutor(max_workers=max(1, res.cores)) as pool:
            for raw, cols in iter_decoded(hdr, res.chunk_points(hdr.record_length)):
                fut = pool.submit(hull.add, cols["X"], cols["Y"])
                stats.add_chunk(cols, pool)
                fut.result()
                n += raw.shape[0]
        files_info.append({
            "id": i, "f_name": os.path.basename(file), "crs": crs,
            "attributes": [nm for nm, _ in layout], "attr_types": [R_CLASS[k] for _, k in layout],
            "hull": hull.result(), "n_points": n, "stats": stats,
        })
    if not files_info:
        raise RError("subscript out of bounds")

    # 1) CRS homogeneity
    crs_list = [fi["crs"] for fi in files_info]
    # sapply(crs_list, function(x) x$epsg): NA crs give NA_character_, which turns
    # the whole vector into character ("32632") when mixed with codes
    epsg_kind = "int"  # 1.3.0: always integers, null for "none" (1.2.1 turned them into strings)
    crs_epsg = [c.epsg for c in crs_list]
    unique_epsg = list(dict.fromkeys(crs_epsg))
    # 1.3.0 gate (3DT-2273, 3DT-1737): compare CRSs with PROJ equality; local = no usable CRS
    gate_errors, gate_warnings = [], []
    names_ = [fi["f_name"] for fi in files_info]
    local = [nm for nm, c in zip(names_, crs_list) if c.is_na]
    geo_ = [(nm, c) for nm, c in zip(names_, crs_list) if not c.is_na]
    if local and geo_:
        gate_errors.append(f"Local and georeferenced tiles are mixed (local: {', '.join(local)}; "
                           f"georeferenced: {', '.join(nm for nm, _ in geo_)}).")
    if geo_:
        ref_nm, ref = geo_[0]
        differ = [(nm, c) for nm, c in geo_[1:] if not c.pj.equals(ref.pj, ignore_axis_order=True)]
        if differ:
            gate_errors.append("The tiles do not share one CRS: " + ", ".join(
                f"{nm} ({c.input if c.epsg is None else 'EPSG:' + str(c.epsg)})" for nm, c in [(ref_nm, ref)] + differ)
                + ".")
    _src_local = bool(source_crs and source_crs.strip().lower() == "local")
    if target_crs and _src_local:
        # local coordinates have no target: the target is not applied (owner rule, 12 Dec 2026)
        (log.warn if log is not None else print)("The target CRS is not applied: the source CRS is local coordinates.")
    elif target_crs and local and not geo_:
        from .validate import Rejected as _Rj
        raise _Rj(f"The target CRS {target_crs} is given, but every tile has local coordinates ({', '.join(local)}); "
                  "give --source-crs local to keep them local, or standardize them with a source CRS first.")
    elif target_crs and geo_:
        from . import crsread as _cr
        from .validate import Rejected as _Rj
        try:
            _t, _tl = _cr.parse_source_crs(target_crs)
        except ValueError as e:
            raise _Rj(f"Could not read the target CRS '{target_crs}': {e}")
        if _tl:
            raise _Rj("The target CRS cannot be local coordinates.")
        if _t is not None:
            _cr.check_target_metric(_t)
            _t = _cr.check_supported(_t, "target CRS", flags)
            th = _cr._base(_t.exact or _t.horizontal)
            off = [nm for nm, c in geo_ if c.pj is None or not _cr.same_horizontal(_cr._base(c.pj.sub_crs_list[0] if c.pj.is_compound else c.pj), th)]
            if off:
                gate_errors.append(f"Tiles not in the target CRS {_cr.label(_t)}: {', '.join(off)} (run the single-file "
                                   "step with --target-crs first).")
            gate_errors.extend(_height_errors(heights, target=_t, off_target=off))
    elif geo_ and not local:
        gate_errors.extend(_height_errors(heights))
    homogeneous_crs = not gate_errors

    # 2) attribute names
    attr_names_list = [fi["attributes"] for fi in files_info]
    ref_attr_names = attr_names_list[0]
    homogeneous_attr_names = all(x == ref_attr_names for x in attr_names_list)
    all_attr_names = sorted(set(a for x in attr_names_list for a in x), key=r_collate_key)
    common = list(ref_attr_names)
    for x in attr_names_list[1:]:
        common = [a for a in dict.fromkeys(common) if a in x]
    common = list(dict.fromkeys(common))
    non_overlapping = [a for a in all_attr_names if a not in common]

    stat_tables = [{c.name: c.result() for c in fi["stats"].cols} for fi in files_info]

    only_na = []
    for a in all_attr_names:
        nv = []
        for t in stat_tables:
            nv.append(t[a]["n"][1] if a in t else 0)
        if all(v is None for v in nv):
            only_na.append(a)
    zero_attr = []
    for a in all_attr_names:
        all_zero = True
        for t in stat_tables:
            if a in t:
                st = t[a]
                nn = st["n"][1]
                if nn is not None and nn > 0:
                    av = st["average"][1]
                    sd = st["stddev"][1]
                    # 1.3.0: a single value has no sd; 1.2.1 stopped here ("missing value where
                    # TRUE/FALSE needed"), e.g. on one-point tiles
                    if av is None or av != 0:
                        all_zero = False
                        break
                    if sd is not None and sd != 0:
                        all_zero = False
                        break
        if all_zero:
            zero_attr.append(a)
    non_na_attr = [a for a in all_attr_names if a not in only_na]
    non_na_0_attr = [a for a in non_na_attr if a not in zero_attr]

    # 3) attribute types
    ref_types = dict(zip(files_info[0]["attributes"], files_info[0]["attr_types"]))
    homogeneous_attr_types = all(
        all(dict(zip(fi["attributes"], fi["attr_types"])).get(k) == v for k, v in ref_types.items())
        for fi in files_info)

    # 4) polygons, overlaps
    import shapely

    rings = [np.vstack([fi["hull"], fi["hull"][:1]]) for fi in files_info]
    polys = [_geom(r) for r in rings]  # 1.3.0: one- and two-point tiles give a point / line
    far = []
    if homogeneous_crs and len(polys) > 1:
        gm = polys
        if not crs_list[0].is_na and geo.is_longlat(crs_list[0]):
            from .convert import _target_for
            lon0, lat0 = rings[0][0]
            tgt, _ = _target_for(crs_list[0].pj, float(lon0), float(lat0))
            t_ = geo._pyproj().Transformer.from_crs(crs_list[0].pj, tgt, always_xy=True)
            gm = [_geom(np.column_stack(t_.transform(r[:, 0], r[:, 1]))) for r in rings]
        for i_, g_ in enumerate(gm):
            d_ = min(shapely.distance(g_, h_) for j_, h_ in enumerate(gm) if j_ != i_)
            if d_ > 100.0:
                far.append(names_[i_])
                gate_warnings.append(f"{names_[i_]} is {d_:.0f} m from every other tile.")
    # The same tile twice (under two names): same point count and the same hull.
    seen_tiles: dict = {}
    for fi in files_info:
        key = (fi["n_points"], np.round(np.asarray(fi["hull"], dtype=float), 3).tobytes())
        if key in seen_tiles:
            gate_warnings.append(f"{fi['f_name']} looks identical to {seen_tiles[key]} (same points and outline).")
        else:
            seen_tiles[key] = fi["f_name"]
    if homogeneous_crs:
        c0 = crs_list[0]
        if geo.is_longlat(c0):
            buf_m1 = [_geodesic_buffer(p, -1.0) for p in polys]
            buf_100 = [_geodesic_buffer(p, 100.0) for p in polys]
        else:
            buf_m1 = [shapely.buffer(p, -1.0, quad_segs=30) for p in polys]
            buf_100 = [shapely.buffer(p, 100.0, quad_segs=30) for p in polys]
        k = len(polys)
        # intersects, not overlaps: overlaps() is False for identical or nested hulls, so a tile
        # chosen twice counted as "no overlap" (multi-file mikro set, 10 Dec 2026).
        any_overlap = any(shapely.intersects(buf_m1[a], polys[b]) for a in range(k) for b in range(k) if a != b)
        all_disjoint = all(a == b or shapely.disjoint(buf_100[a], polys[b]) for a in range(k) for b in range(k))
    else:
        any_overlap = None
        all_disjoint = None

    # 5) geometry and centroid
    geometry_rings = rings
    mp_is_wgs84 = False
    mp_available = False
    src_epsg = crs_list[0].epsg
    if homogeneous_crs and src_epsg is not None:
        geometry_crs = f"EPSG:{src_epsg}"
    elif homogeneous_crs:
        geometry_crs = "LOCAL_OR_UNKNOWN"
    else:
        geometry_crs = "MIXED_OR_UNKNOWN"
    geometry_source = "source"
    wgs_rings = None
    if homogeneous_crs:
        mp_available = True
        c0 = crs_list[0]
        if not c0.is_na and _transformable(c0):
            try:
                t = geo.transformer(c0, 4326)
                wr = []
                for r in rings:
                    lon, lat = t.transform(r[:, 0], r[:, 1], errcheck=True)
                    wr.append(np.column_stack([lon, lat]))
                if all(is_valid_wgs84_point(x, y) for r in wr for x, y in r):
                    wgs_rings = wr
                    mp_is_wgs84 = True
                    geometry_rings = wr
                    geometry_crs = "EPSG:4326"
                    geometry_source = "wgs84_transform"
            except Exception:  # noqa: BLE001
                pass
    mp_wkt = multipolygon_wkt(wgs_rings if mp_is_wgs84 else rings) if mp_available else None

    if is_valid_wgs84_point(approx_lon, approx_lat):
        centroid = RList.named([("longitude", RVec("dbl", [float(approx_lon)])),
                                ("latitude", RVec("dbl", [float(approx_lat)])),
                                ("crs", RVec("chr", ["EPSG:4326"])), ("source", RVec("chr", ["approximate_input"])),
                                ("available", RVec("lgl", [True]))])
    else:
        centroid = None
        if mp_is_wgs84:
            try:
                if _s2_invalid_multipolygon(wgs_rings):
                    raise ValueError("s2: loops cross")
                lon, lat = sphere_centroid(wgs_rings)
                if is_valid_wgs84_point(lon, lat):
                    centroid = _centroid(lon, lat, "geometry")
            except Exception:  # noqa: BLE001
                centroid = None
            if centroid is None:
                allp = np.vstack(wgs_rings)
                lon = (allp[:, 0].min() + allp[:, 0].max()) / 2
                lat = (allp[:, 1].min() + allp[:, 1].max()) / 2
                if is_valid_wgs84_point(lon, lat):
                    centroid = _centroid(lon, lat, "geometry_bbox")
        if centroid is None:
            centroid = RList.named([("longitude", RVec("dbl", [None])), ("latitude", RVec("dbl", [None])),
                                    ("crs", RVec("chr", ["EPSG:4326"])), ("source", RVec("chr", ["unavailable"])),
                                    ("available", RVec("lgl", [False]))])

    # 6) global attribute statistics
    gstats = []
    for a in non_na_0_attr:
        nv, sv, qv = [], [], []
        for fi, t in zip(files_info, stat_tables):
            if a in t:
                st = t[a]
                nv.append(st["n"][1])
                sv.append(st["sumofvals"][1])
                qv.append(st["sumofsqvals"][1])
            else:
                nv.append(0)
                sv.append(0.0)
                qv.append(0.0)
        N = _ld_sum(nv)
        if N is None:
            raise RError("missing value where TRUE/FALSE needed")
        if N == 0:
            mean = var = sd = None
        else:
            s1 = _ld_sum(sv)
            s2 = _ld_sum(qv)
            mean = None if s1 is None else s1 / N
            var = None if (s2 is None or mean is None) else (s2 / N) - mean * mean
            sd = None if var is None or var < 0 else math.sqrt(var)
        # 1.3.0: exact collection statistics from the merged counting tables of all files
        from .stats import ColumnStats
        kinds = [fi["stats"].by_name[a].kind for fi in files_info if a in fi["stats"].by_name]
        cs = ColumnStats(a, kinds[0] if kinds else "dbl", 0)
        mins_, maxs_ = [], []
        for fi in files_info:
            c_ = fi["stats"].by_name.get(a)
            if c_ is None:
                continue
            cs.merge_from(c_)
            if c_.mn is not None:
                mins_.append(c_.mn)
                maxs_.append(c_.mx)
        num = cs.kind in ("int", "dbl")
        med = None
        n_ = cs.total() if num else 0
        if n_:
            half = (n_ + 1) // 2
            med = float(cs._value_at(half - 1)) if n_ % 2 else \
                (float(cs._value_at(half - 1)) + float(cs._value_at(half))) / 2
        gstats.append(RList.named([("name", RVec("chr", [a])), ("n_total", RVec("dbl", [N])),
                                   ("mean", RVec("dbl", [mean])), ("variance", RVec("dbl", [var])),
                                   ("stddev", RVec("dbl", [sd])),
                                   ("minimum", RVec("dbl", [float(min(mins_)) if mins_ else None])),
                                   ("maximum", RVec("dbl", [float(max(maxs_)) if maxs_ else None])),
                                   ("median", RVec("dbl", [med])),
                                   ("q05", RVec("dbl", [cs.quantile7(0.05) if num else None])),
                                   ("q95", RVec("dbl", [cs.quantile7(0.95) if num else None])),
                                   ("distinct", RVec("int", [cs.distinct()])),
                                   ("statistics_method", RVec("chr", [cs.method()]))]))

    # JSON
    files_json = []
    for fi, ring in zip(files_info, geometry_rings):
        files_json.append(RList.named([
            ("id", RVec("dbl", [float(fi["id"])])),
            ("f_name", RVec("chr", [fi["f_name"]])),
            ("crs", crs_list_json(fi["crs"])),
            ("attributes", RVec("chr", fi["attributes"])),
            ("attr_types", RVec("chr", fi["attr_types"])),
            ("concave_hull", RDataFrame([("X", RVec("dbl", list(map(float, ring[:, 0])))),
                                         ("Y", RVec("dbl", list(map(float, ring[:, 1]))))])),
            ("n_points", RVec("int", [fi["n_points"]])),
            ("attribute_stats", fi["stats"].to_rlist()),
            ("concave_hull_crs", RVec("chr", [geometry_crs])),
            ("concave_hull_source", RVec("chr", [geometry_source])),
            ("concave_hull_available", RVec("lgl", [True])),
        ]))
    removeable = only_na + zero_attr
    collection = RList.named([
        ("n_tiles", RVec("int", [len(files_info)])),
        ("homogeneous_crs", RVec("lgl", [homogeneous_crs])),
        ("first_crs", crs_list_json(crs_list[0])),
        ("crs_epsg_values", RVec(epsg_kind, unique_epsg)),
        ("homogeneous_attribute_names", RVec("lgl", [homogeneous_attr_names])),
        ("reference_attribute_names", RVec("chr", ref_attr_names)),
        ("homogeneous_attribute_types", RVec("lgl", [homogeneous_attr_types])),
        ("reference_attribute_types", RVec("chr", files_info[0]["attr_types"])),
        ("tiles_any_overlap", RVec("lgl", [any_overlap])),
        ("tiles_all_disjoint", RVec("lgl", [all_disjoint])),
        ("global_attribute_stats", RList(gstats)),
        ("multipolygon_wkt", RVec("chr", [mp_wkt])),
        ("multipolygon_crs", RVec("chr", [geometry_crs])),
        ("multipolygon_source", RVec("chr", [geometry_source])),
        ("multipolygon_available", RVec("lgl", [mp_available])),
        ("multipolygon_wgs84_available", RVec("lgl", [mp_is_wgs84])),
        ("centroid", centroid),
        ("all_attribute_names", RVec("chr", all_attr_names)),
        ("common_attribute_names", RVec("chr", common)),
        ("non_overlapping_attributes", RVec("chr", non_overlapping)),
        ("removeable_attributes", RVec("chr", removeable) if removeable else NULL),
        ("gate", RList.named([("passed", RVec("lgl", [not gate_errors])),
                              ("errors", RVec("chr", gate_errors, asis=True)),
                              ("warnings", RVec("chr", gate_warnings, asis=True)),
                              ("tiles_far_from_others", RVec("chr", far, asis=True))])),
    ])
    if log is not None:
        log.info(f"Standardization collection check; resources: {res.cores} cores, {res.memory_mb} MB")
        from .stats import scratch_usage

        files, size = scratch_usage()
        if files:
            log.info(f"Exact statistics used {size / 1048576:.0f} MB of scratch disk ({files // 2} sorted tables).")
    doc = RList.named([("collection", collection),
                       ("files", RList(files_json, [fi["f_name"] for fi in files_info]))])
    with open(os.path.join(output_folder, "collection_summary.json"), "w", encoding="utf-8") as fh:
        fh.write(dumps_pretty(doc) + "\n")
    if gate_errors:
        from .validate import Rejected
        raise Rejected(" ".join(gate_errors))


def _centroid(lon, lat, source):
    return RList.named([("longitude", RVec("dbl", [float(lon)])), ("latitude", RVec("dbl", [float(lat)])),
                        ("crs", RVec("chr", ["EPSG:4326"])), ("source", RVec("chr", [source])),
                        ("available", RVec("lgl", [True]))])


def _ld_sum(vals):
    if any(v is None for v in vals):
        return None
    s = np.longdouble(0)
    for v in vals:
        s += np.longdouble(v)
    return float(s)


def _transformable(c: geo.Crs) -> bool:
    try:
        t = geo.transformer(c, 4326)
        t.transform(0.0, 0.0, errcheck=True)
        return True
    except Exception:  # noqa: BLE001
        return False


def _geodesic_buffer(poly, dist):
    """s2 buffer approximation for lon/lat polygons: buffer in a local azimuthal projection."""
    import shapely
    from shapely.ops import transform as sh_transform

    pyproj = geo._pyproj()
    c = poly.centroid
    aeqd = pyproj.CRS.from_proj4(f"+proj=aeqd +lat_0={c.y} +lon_0={c.x} +datum=WGS84 +units=m")
    fwd = pyproj.Transformer.from_crs(4326, aeqd, always_xy=True).transform
    inv = pyproj.Transformer.from_crs(aeqd, 4326, always_xy=True).transform
    return sh_transform(inv, shapely.buffer(sh_transform(fwd, poly), dist, quad_segs=30))
