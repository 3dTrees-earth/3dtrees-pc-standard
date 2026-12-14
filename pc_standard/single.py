"""Port of src/run_single.R (3dtrees-pc-standard 1.2.1)."""
from __future__ import annotations

import json
import math
import os
import shutil
import random

import numpy as np

from . import geo
from concurrent.futures import ThreadPoolExecutor

from .lasio import (BASE_RECORD_LENGTH, INT_NA, ExtraByte, LasWriter, column_layout, eb_encode, iter_decoded,
                    quantize_coord, read_header)
from .resources import Resources
from .rheader import RHeader
from .rjson import NULL, RList, RVec, dumps_compact, dumps_pretty

TOOL_VERSION = "1.3.0"
from .rlog import RLogger, r_num
from .stats import StatsSet

LASATTRIBUTES = {"X", "Y", "Z", "Intensity", "ReturnNumber", "NumberOfReturns", "ScanDirectionFlag",
                 "EdgeOfFlightline", "Classification", "Synthetic_flag", "Keypoint_flag", "Withheld_flag",
                 "Overlap_flag", "ScanAngle", "ScanAngleRank", "ScannerChannel", "NIR", "UserData", "gpstime",
                 "PointSourceID", "R", "G", "B"}
# R class names of the hot-fix check, indexed by 1-based LAS data type
R_TYPES = ["char", "unsigned_char", "integer", "integer", "integer", "integer", "integer", "integer",
           "numeric", "numeric", "string"]
VALID_SCALES = sorted({1 / 10 ** k for k in range(8)} | {0.5 / 10 ** k for k in range(8)} | {0.25 / 10 ** k for k in range(8)})


LOCAL_CS_WKT1 = ('LOCAL_CS["Local coordinates (metres)",LOCAL_DATUM["Unknown local datum",32767],'
                 'UNIT["metre",1,AUTHORITY["EPSG","9001"]],AXIS["Easting",EAST],AXIS["Northing",NORTH]]')


class RError(RuntimeError):
    """An R ``stop()``: the tool exits with status 1 and no further outputs."""


def crs_json(c: geo.Crs) -> RVec:
    """jsonlite::toJSON(lapply(st_crs(las), as.list)) -> a 'json' string."""
    inner = RList([RList([RVec("chr", [c.input])]), RList([RVec("chr", [c.wkt])])], ["input", "wkt"])
    return RVec("chr", [dumps_compact(inner)])


def las_info(stats: StatsSet, names: list[str], bbox: tuple[float, float, float, float], n: int, crs: geo.Crs) -> RList:
    xmin, ymin, xmax, ymax = bbox
    return RList.named([
        ("bbox", RList.named([("xmin", RVec("dbl", [xmin])), ("ymin", RVec("dbl", [ymin])),
                              ("xmax", RVec("dbl", [xmax])), ("ymax", RVec("dbl", [ymax]))])),
        ("point_count", RVec("int", [n])),
        ("crs", crs_json(crs)),
        ("dimensions", stats.to_rlist(names)),
    ])


def _check_scale(s: float) -> bool:
    return any(s == v for v in VALID_SCALES)


def run_single(f: str, output_folder: str, min_density: int, log: RLogger,
               res: Resources, source_crs: str | None = None, target_crs: str | None = None) -> None:
    from .validate import Rejected, check_input
    from .resources import StepTimer

    timer = StepTimer()
    timer.start("check input")
    hdr0 = check_input(f)  # 1.3.0: reject unusable input before anything is written
    if source_crs or target_crs:
        from . import crsread as _cr
        # Validate both CRS arguments before writing. The file's CRS and any source override
        # determine whether the points need reprojection to the target.
        _loc = bool(source_crs and source_crs.strip().lower() == "local")
        for what, val in (("source", source_crs), ("target", target_crs)):
            if val and not (_loc and what == "target"):  # local: the target is not applied
                try:
                    _cr.parse_source_crs(val)
                except ValueError as e:
                    raise Rejected(f"The {what} CRS \"{val[:60]}\" cannot be used: {e}.") from e
        decide_crs(hdr0, source_crs, target_crs=target_crs)  # stops before any existing output is removed
    fname = os.path.basename(f)
    import re
    fname = re.sub(r"\.las$|\.laz$", "", fname, count=1)
    log_path = os.path.join(output_folder, fname + ".log.jsonl")
    metadata_path = os.path.join(output_folder, fname + ".json")
    metadata_tmp_path = metadata_path + ".tmp"
    log.info(f"Logging to {log_path}")
    # Earlier outputs are set aside, not deleted: a run that stops puts them back (a rejected
    # retry never destroys a good result); a finished run removes them. The new LAZ replaces the
    # old one only at the very end, together with the metadata (see _run_single_body).
    import tempfile
    from .validate import Rejected as _Rejected
    final_laz = os.path.join(output_folder, fname + ".laz")
    hulls = [os.path.join(output_folder, fname + "_convex_hull_wgs84.GeoJSON"),
             os.path.join(output_folder, fname + "_convex_hull_local.GeoJSON")]
    ours = [log_path, metadata_path, metadata_tmp_path] + hulls
    for p_ in ours + [final_laz]:
        if os.path.isdir(p_) and not os.path.islink(p_):
            raise _Rejected(f"The output path {p_} is a folder; remove or rename it first.")
    aside = None
    kept = []
    stage = None

    def _exists(path):
        # only "not found" means absent; any other error stops before anything is moved
        try:
            os.lstat(path)
            return True
        except FileNotFoundError:
            return False

    def _restore():
        for p_ in kept:
            try:
                os.replace(os.path.join(aside, os.path.basename(p_)), p_)  # over whatever the failed run left
            except OSError:
                pass  # the copy stays in the backup folder, which is then kept
        if aside is not None:
            try:
                os.rmdir(aside)  # only when everything went back
            except OSError:
                pass
    try:
        for p_, msg in ((log_path, f"Log {log_path} already existed and has been removed."),
                        (metadata_path, f"Metadata {metadata_path} already existed and has been removed."),
                        (metadata_tmp_path, f"Temporary metadata {metadata_tmp_path} already existed and has been removed."),
                        (hulls[0], None), (hulls[1], None)):
            if _exists(p_):
                if aside is None:
                    aside = tempfile.mkdtemp(prefix=f".{fname}.previous.", dir=output_folder)
                os.replace(p_, os.path.join(aside, os.path.basename(p_)))
                kept.append(p_)
                if msg:
                    log.warn(msg)
        # new files are written into a private staging folder; the previous LAZ is only replaced by
        # the very last step, after the hull and the metadata are in place
        stage = tempfile.mkdtemp(prefix=f".{fname}.staging.", dir=output_folder)
    except BaseException:
        _restore()
        raise
    log.to_file(log_path)
    try:
        _run_single_body(f, output_folder, fname, log_path, metadata_path, metadata_tmp_path, min_density,
                         log, res, source_crs, timer, stage=stage, target_crs=target_crs)
    except BaseException:
        log.to_file(None)
        try:
            for p_ in ours:  # the LAZ is replaced only as the very last step: never removed here
                try:
                    os.remove(p_)
                except FileNotFoundError:
                    pass
                except OSError:
                    pass
        finally:
            _restore()
            shutil.rmtree(stage, ignore_errors=True)
        raise
    shutil.rmtree(stage, ignore_errors=True)
    if aside is not None:
        shutil.rmtree(aside, ignore_errors=True)


def decide_crs(hdr, source_crs, log=None, target_crs=None):
    """Apply any --source-crs relabel and plan any --target-crs reprojection.
    Returns (CrsInfo | None, the file CRS's problems).
    Raises Rejected. Called once before any existing output is touched (log=None) and in the run."""
    from . import crsread
    from .validate import Rejected
    explicit = bool(source_crs or target_crs)
    is_local = bool(source_crs and source_crs.strip().lower() == "local")
    if is_local:
        # --source-crs local never stops: the file's CRS records are not used, so a broken one
        # (e.g. text in GeoKey 3072) must not end the run
        try:
            crs_info = crsread.read_crs(hdr)
        except Exception:  # noqa: BLE001
            crs_info = None
    else:
        crs_info = crsread.read_crs(hdr)  # 1.3.0 CRS reader
    if explicit and not is_local:
        flags = crsread.crs_flags(source_crs, target_crs)
        crs_info = crsread.check_geokeys_with_source(hdr, crs_info, flags)
    crs_problems: list = []
    stale = None
    declared_h = crs_info.height_unit if crs_info is not None else None
    if crs_info is not None:
        from . import plausible
        if explicit:
            # with --source-crs/--target-crs the file CRS may be reprojected from: test its exact definition
            # (no low-confidence EPSG guess, degrees of any datum/unit placed through WGS 84)
            crs_problems = plausible.check(crs_info.exact or crs_info.horizontal, hdr.mins, hdr.maxs,
                                           ll=crsread.wgs84_points, circular=True)
        else:
            crs_problems = plausible.check(crs_info.horizontal, hdr.mins, hdr.maxs)
        sea = plausible.at_sea(crs_problems)
        # Only when nothing else rules the CRS out: local coordinates under a stale tag (outside its
        # area of use) still fall back to local, as before.
        if sea and len(crs_problems) == 1 and not source_crs:
            raise Rejected(f"The file's CRS {crs_info.name} puts the data at sea ({sea.split(': ', 1)[1].rstrip('.')}); "
                           "give the right CRS with --source-crs, or 'local' to keep the coordinates as they are.")
        if crs_problems:
            for p in crs_problems:
                if log is not None:
                    log.warn(f"CRS {crs_info.name} not usable: {p}")
            # the horizontal label is stale, but the height system it names is still evidence of
            # what Z is: a --source-crs relabel keeps it (Codex review 11.3)
            stale = crs_info if (source_crs and not is_local) else None
            crs_info = None
    else:
        stale = None
    crs_info, crs_notes = crsread.resolve(crs_info, source_crs, hdr.mins, hdr.maxs, target_value=target_crs,
                                          stale_info=stale)
    out_v = crsread.vertical_of(crs_info) if crs_info is not None else None
    if declared_h is not None and out_v is not None and \
            abs(out_v.axis_info[0].unit_conversion_factor - declared_h) > 1e-9:
        raise Rejected(f"The file's GeoKeys declare heights in {'metres' if declared_h == 1.0 else 'feet'}; the given "
                       f"CRS names {out_v.name} in {out_v.axis_info[0].unit_name}. Give a height system in the file's "
                       "height unit, or the horizontal CRS alone.")
    if declared_h is not None and crs_info is not None and crsread.vertical_of(crs_info) is None:
        # the GeoKeys declare the height unit (e.g. metres): a given CRS in another unit would rescale Z
        h_ = crsread._base(crs_info.exact or crs_info.horizontal)
        if h_.is_projected and abs(h_.axis_info[0].unit_conversion_factor - declared_h) > 1e-9:
            raise Rejected(f"The file's GeoKeys declare heights in {'metres' if declared_h == 1.0 else 'feet'}; the given "
                           f"CRS {crs_info.name} is in {h_.axis_info[0].unit_name}, so Z would be rescaled. Give a CRS "
                           "in the height unit of the file, or a compound CRS with an explicit height system.")
    for n_ in crs_notes:  # relabelling and reprojection notes go to the log only (3DT-3544)
        if log is not None:
            log.warn(n_)
    return crs_info, crs_problems


def _run_single_body(f, output_folder, fname, log_path, metadata_path, metadata_tmp_path, min_density,
                     log, res, source_crs=None, timer=None, stage=None, target_crs=None):
    from .validate import Rejected
    log.info(f"Attempting to read file directly: {f}")
    log.info(f"File size: {os.path.getsize(f)} bytes")
    log.info(f"Loading data from {f}...")

    hdr = read_header(f)
    layout = column_layout(hdr)
    names = [n for n, _ in layout]
    kinds = dict(layout)
    n_total = hdr.point_count
    from . import crsread
    crs_info, crs_problems = decide_crs(hdr, source_crs, log, target_crs=target_crs)
    explicit = bool(source_crs or target_crs)
    from . import convert
    if crs_info is None and convert.looks_earth_centred(hdr.mins, hdr.maxs) and \
            not (source_crs and source_crs.strip().lower() == "local"):
        raise Rejected("The coordinates look Earth-centred (ECEF) but nothing names their CRS; give it with "
                       "--source-crs, for example EPSG:4978.")
    if crs_info is None and convert.looks_like_degrees(hdr.mins, hdr.maxs, hdr.scale) and not source_crs:
        raise Rejected("The coordinates look like longitude and latitude in degrees but nothing names their "
                       "CRS; give it with --source-crs, for example EPSG:4326, or 'local' to keep them as they are.")
    if crs_info is not None:
        full = crs_info.to_sf_crs()
        crs_in = geo.Crs(full.input, full.wkt, full.epsg, crs_info.horizontal)
    else:
        crs_in = geo.NA_CRS
    crs_121 = geo.las_crs(hdr)

    from .resources import StepTimer
    timer = timer or StepTimer()
    repairs_all: list = []
    if crs_info is not None:
        repairs_all += list(crs_info.repairs)
    repairs_all += [f"File CRS not usable: {p}" for p in crs_problems]
    timer.start("read, statistics and hull (pass A)")
    # ------------------------------------------------------------------ pass A
    stats_pre = StatsSet(layout, n_total)
    hull = geo.HullAccumulator()
    xr = [math.inf, -math.inf]
    yr = [math.inf, -math.inf]
    zr = [math.inf, -math.inf]
    sample_pts: list[tuple[float, float, float]] = []
    seen = 0
    na_cols: set[str] = set()
    chk = _CheckAcc(names)
    n_read = 0
    pool = ThreadPoolExecutor(max_workers=max(1, res.cores))
    try:
        chunks = list_free_iter(iter_decoded(hdr, res.chunk_points(hdr.record_length)))
    except Exception as e:  # noqa: BLE001
        raise Rejected(f"The point data cannot be decoded; the file is truncated or corrupt ({e}).") from e
    for raw, cols in chunks:
        m = raw.shape[0]
        n_read += m
        X, Y, Z = cols["X"], cols["Y"], cols["Z"]
        fut_hull = pool.submit(hull.add, X, Y)
        fut_chk = pool.submit(chk.add, cols)
        stats_pre.add_chunk(cols, pool)
        xr = [min(xr[0], float(X.min())), max(xr[1], float(X.max()))]
        yr = [min(yr[0], float(Y.min())), max(yr[1], float(Y.max()))]
        zr = [min(zr[0], float(Z.min())), max(zr[1], float(Z.max()))]
        fut_hull.result()
        fut_chk.result()
        # the EPSG:4978 transform test uses 100 points (R: an unseeded random sample)
        take = min(100 - len(sample_pts), m)
        if take > 0:
            for i in range(take):
                sample_pts.append((float(X[i]), float(Y[i]), float(Z[i])))
        seen += m
    n = n_read
    if n == 0:
        raise RError("Cannot write a file with 0 point")

    log.info("LAS file loaded successfully")
    log.info(f"Number of points: {n}")
    log.info(f"Point format: {hdr.point_format}")
    errors, warnings, messages = chk.messages(hdr, crs_in, stats_pre)
    for e in errors:
        log.error(f"Errors found in the LAS object: {e}")
    for w in warnings:
        log.warn(f"Warnings found in the LAS object: {w}")
    for msg in messages:
        log.warn(f"Messages found in the LAS object: {msg}")

    extend_x = xr[1] - xr[0]
    extend_y = yr[1] - yr[0]
    extend_z = zr[1] - zr[0]
    log.info(f"Extend in X: {r_num(extend_x)}")
    log.info(f"Extend in Y: {r_num(extend_y)}")
    log.info(f"Extend in Z: {r_num(extend_z)}")
    if extend_z < -100 or extend_z > 5500:
        log.error("Z coordinate range is not plausible: < -100 or > 5500")

    if explicit and crs_info is not None:
        # The header bounds may be stale. Recheck source and target areas with the points read.
        crsread.recheck_area(crs_info, (xr[0], yr[0], zr[0]), (xr[1], yr[1], zr[1]))
    ring = hull.result()  # R: chull on all points (sampled above 5e8 points, unseeded)
    # Degrees, Earth-centred X/Y and feet are no metric plane: when the coordinates will be
    # converted, the hull and the density come from the converted points (pass B).
    deferred_density = _may_convert(crs_info)
    if not deferred_density:
        _log_density(log, ring, n, min_density)
    log.info("Extend check compleate, start attribute check.")

    rh = RHeader(hdr)
    # extra-bytes data type hot-fix
    if any(nm not in LASATTRIBUTES for nm in names):
        ebs = rh.extra_bytes()
        real = ["numeric" if kinds[eb.name] == "dbl" else "integer" for eb in ebs]
        want = [R_TYPES[int(eb.data_type) - 1] for eb in ebs]
        if not all(w == r for w, r in zip(want, real)):
            log.warn("Extra byte arguments with the wrong data type detected")
            for i, (w, r) in enumerate(zip(want, real)):
                if w != r:
                    ebs[i].data_type = 10.0 if r == "numeric" else 6.0

    out_names = list(names)
    log.info("Attributes compleate, start CRS check.")

    has_crs = not crs_in.is_na
    log.info(f"CRS is not NA: {'TRUE' if crs_in.is_na else 'FALSE'}")
    convex_hull_wgs84 = None
    if not has_crs:
        log.warn("CRS is NA")
        is_transformable = False
    else:
        is_transformable = True
        try:
            t = geo.transformer(crs_in, 4978)
            xs, ys, zs = zip(*sample_pts)
            t.transform(np.array(xs), np.array(ys), np.array(zs))
        except Exception:  # noqa: BLE001
            # sf/GDAL's message when PROJ finds no operation (e.g. engineering CRS)
            log.error("Error in transforming CRS: OGRCreateCoordinateTransformation(): transformation not available")
            is_transformable = False
        log.info(f"CRS is transformable to 4978: {'TRUE' if is_transformable else 'FALSE'}")
        if is_transformable:
            closed = np.vstack([ring, ring[:1]])
            t4326 = geo.transformer(crs_in, 4326)
            if crs_in.pj is not None and crs_in.pj.is_geocentric:
                # X/Y alone are no position on an Earth-centred CRS (Z = 0 would put the ring on the
                # equator): this ring only tests the transform; pass B rebuilds the hull in UTM.
                zc = np.full(closed.shape[0], (zr[0] + zr[1]) / 2)
                lon, lat, _ = t4326.transform(closed[:, 0], closed[:, 1], zc)
            else:
                lon, lat = t4326.transform(closed[:, 0], closed[:, 1])
            convex_hull_wgs84 = np.column_stack([lon, lat])
            if np.any((lon >= 180) | (lon <= -180) | (lat >= 90) | (lat <= -90)) or not np.all(np.isfinite(convex_hull_wgs84)):
                log.warn("Implausible bbox detected.")
                if crs_info.source.startswith("source_crs") or crs_info.reproject_to is not None:
                    # A given CRS never falls back to local in silence: the header bounds let it
                    # pass (zeroed in dataset 3374), the points do not.
                    raise Rejected(f"The source CRS {crs_info.name} does not fit the data: the points land "
                                   "outside valid longitude and latitude.")
                is_transformable = False

    # point data record format downgrade
    out_pf = hdr.point_format
    move_nir = False
    if hdr.point_format > 7:
        if "NIR" in out_names:
            move_nir = True
            nir = stats_pre.by_name["NIR"]
            eb = ExtraByte(0, 6.0, 6, "NIRe", "the NIR channel changed to an e",
                           min=float(nir.mn), max=float(nir.mx))
            rh.add_extrabytes(eb)
        out_pf = 7
        log.warn("Las point data record format was >= 7 and has been downgraded. Full waveform might be lost. NIR might be renamed.")
    rh.point_format = out_pf
    if move_nir:
        out_names = [nm for nm in out_names if nm != "NIR"] + ["NIRe"]

    # land check: done by plausible.check() before (1.2.1's check never failed)
    if is_transformable:
        log.info("Centroid is within land area: TRUE")

    shift = None
    crs_out = crs_in
    if crs_info is not None and is_transformable and (crs_121.is_na or crs_info.repairs
                                                      or crs_info.source.startswith("source_crs")):
        # the CRS was found where 1.2.1 did not look (or repaired): write it into the header
        if hdr.version_minor >= 4 or not (crs_info.epsg and crs_info.horizontal.is_projected):
            rh.set_wkt(geo.wkt1(crs_info.crs))
        else:
            rh.set_epsg(crs_info.epsg)
        for r in crs_info.repairs:
            log.warn(f"CRS repair: {r}")
    if not is_transformable:
        # 1.3.0 (3DT-663, 3DT-1293, 3DT-1262): keep the coordinates and say explicitly
        # that they are local; no shift to 0,0,0 and no EPSG:4978 stand-in
        log.warn("No usable CRS: the coordinates are kept unchanged and marked as local (LOCAL_CS, metres).")
        local = geo.local_crs()
        rh.set_wkt(LOCAL_CS_WKT1)
        crs_out = local

    conv = None
    if crs_info is not None and is_transformable:
        full_crs = crs_info.crs
        vertical = (next((s for s in full_crs.sub_crs_list if s.is_vertical), None)
                    if full_crs is not None and full_crs.is_compound else None)
        if crs_info.reproject_to is not None:
            conv = convert.plan_reproject(crs_info, crs_info.reproject_to, (xr[0], yr[0], zr[0]), (xr[1], yr[1], zr[1]))
        else:
            conv = convert.plan(crs_info.horizontal, (xr[0], yr[0], zr[0]), (xr[1], yr[1], zr[1]), vertical,
                                wgs84_zone=explicit)
            if conv is None and explicit and crsread._height_not_metric(crs_info):
                # With either CRS flag, convert heights in feet to metres in the same datum.
                conv = convert.plan_reproject(crs_info, crs_info, (xr[0], yr[0], zr[0]), (xr[1], yr[1], zr[1]))
                if conv is not None:
                    # only Z changes: keep the file's X/Y scale and offset (no 1 mm requantisation)
                    conv.scale = (hdr.scale[0], hdr.scale[1], conv.scale[2])
                    conv.offset = (hdr.offset[0], hdr.offset[1], conv.offset[2])
        if conv is not None:
            log.warn(conv.method)
            tgt = conv.target
            crs_out = geo.Crs(f"EPSG:{conv.target_epsg}" if conv.target_epsg else tgt.name,
                              tgt.to_wkt("WKT2_2019", pretty=True), conv.target_epsg, tgt)
            if hdr.version_minor >= 4 or not conv.target_epsg:
                rh.set_wkt(geo.wkt1(tgt))
            else:
                rh.set_geokeys_projected(conv.target_epsg)
    log.info("CRS compleate, write outputs.")
    has_rgb = all(c in out_names for c in ("R", "G", "B"))
    log.info(f"Point cloud contains RGB values: {'TRUE' if has_rgb else 'FALSE'}")

    timer.start("write LAS 1.4 (pass B)")
    # ---------------------------------------------------------- output plan (1.3.0 writer)
    from . import writer14
    from .lasio import read_header as _read_header

    lay = writer14.plan_layout(hdr)
    if conv is not None:
        scale, offset = conv.scale, conv.offset
    else:
        scale, offset = hdr.scale, hdr.offset
        rng = ((xr[0], xr[1]), (yr[0], yr[1]), (zr[0], zr[1]))
        safe = all(-2147483648 <= (lo - o) / sc_ and (hi - o) / sc_ <= 2147483647
                   for (lo, hi), o, sc_ in zip(rng, offset, scale))
        if not safe:
            scale = (0.001, 0.001, 0.001)
            offset = (math.floor(xr[0]), math.floor(yr[0]), math.floor(zr[0]))
            lay.notes.append(f"The source scale/offset cannot store the coordinates in 32-bit integers; written "
                             f"with scale 0.001 and offsets {offset}.")
    keep_ints = conv is None and tuple(scale) == tuple(hdr.scale) and tuple(offset) == tuple(hdr.offset)
    if crs_out is crs_in and crs_info is not None:
        out_pj = crs_info.crs
    else:
        out_pj = crs_out.pj
    try:
        wkt_out = out_pj.to_wkt("WKT1_GDAL")
    except Exception:  # noqa: BLE001
        wkt_out = out_pj.to_wkt("WKT2_2019")
    if not wkt_out:
        wkt_out = out_pj.to_wkt("WKT2_2019")
    if crs_out.input == "local":
        wkt_out = LOCAL_CS_WKT1
    from .lasio import VLR
    out_vlrs = []
    if lay.eb:
        out_vlrs.append(VLR("LASF_Spec", 4, "Extra bytes", writer14.eb_vlr_bytes(lay)))
    out_vlrs.append(VLR("LASF_Projection", 2112, "OGC WKT coordinate system", wkt_out.encode("utf-8") + b"\0"))
    for v in hdr.vlrs + hdr.evlrs:
        if (v.user_id, v.record_id) in (("LASF_Spec", 4), ("laszip encoded", 22204)):
            continue
        if v.user_id == "LASF_Spec" and v.record_id == 3 and v.data:
            out_vlrs.append(VLR("LASF_Spec", 3, v.description[:31], v.data))
            continue
        lay.notes.append(f"Dropped the {'EVLR' if v.extended else 'VLR'} {v.user_id}/{v.record_id} "
                         f"(\"{v.description}\").")
    for note in lay.notes:
        log.warn(note)

    # ------------------------------------------------------------------ pass B
    output_file = fname + ".laz"
    final_path = os.path.join(output_folder, output_file)
    # write to a temporary name: the output may have the input's name (Galaxy: ./input.laz),
    # possibly a symlink to the source dataset, and the input is still read while writing
    out_path = os.path.join(stage, output_file) if stage else \
        os.path.join(output_folder, f".{output_file}.{os.getpid()}.tmp")
    writer = LasWriter(out_path, version_major=1, version_minor=4, header_size=375,
                       file_source_id=hdr.file_source_id, global_encoding=0x10, guid=hdr.guid,
                       creation_day=hdr.creation_day, creation_year=hdr.creation_year, point_format=lay.pf_out,
                       scale=scale, offset=offset, vlrs=out_vlrs, evlrs=[],
                       eb_size=lay.record_length - BASE_RECORD_LENGTH[lay.pf_out],
                       generating_software=writer14.TOOL)
    est = writer14.EncodeStats()
    hull_conv = geo.HullAccumulator()
    try:
        for raw, cols in iter_decoded(hdr, res.chunk_points(hdr.record_length)):
            m = raw.shape[0]
            buf = np.ascontiguousarray(raw).reshape(-1)
            if keep_ints:
                Xi = np.ndarray((m,), "<i4", buf, 0, (raw.shape[1],)).copy()
                Yi = np.ndarray((m,), "<i4", buf, 4, (raw.shape[1],)).copy()
                Zi = np.ndarray((m,), "<i4", buf, 8, (raw.shape[1],)).copy()
            else:
                X, Y, Z = cols["X"], cols["Y"], cols["Z"]
                if conv is not None:
                    X, Y, Z = convert_parallel(pool, conv, X, Y, Z, res.cores)
                    hull_conv.add(np.asarray(X), np.asarray(Y))
                Xi = quantize_coord(X, offset[0], scale[0])
                Yi = quantize_coord(Y, offset[1], scale[1])
                Zi = quantize_coord(Z, offset[2], scale[2])
            rec, rn = writer14.encode_records(hdr, raw, lay, Xi, Yi, Zi, est)
            writer.write_records(rec, Xi, Yi, Zi, rn)
        writer.global_encoding = 0x10 | (1 if est.gps_outside_week else 0)
    except BaseException:
        writer.close()
        if os.path.exists(out_path):
            os.remove(out_path)
        raise
    writer.close()
    if est.clamped_returns:
        log.warn(f"{est.clamped_returns} points had return numbers outside 1..n; they were clamped.")
    if conv is not None:
        # hull and density of the converted (metric, UTM) coordinates; the WGS 84 hull from that ring
        ring = hull_conv.result()
        if is_transformable and ring.shape[0] >= 1:
            closed = np.vstack([ring, ring[:1]])
            tw = geo._pyproj().Transformer.from_crs(conv.target_horizontal or conv.target, 4326, always_xy=True)
            lon, lat = tw.transform(closed[:, 0], closed[:, 1])
            convex_hull_wgs84 = np.column_stack([np.asarray(lon), np.asarray(lat)])
    if deferred_density:
        _log_density(log, ring, n, min_density)

    timer.start("read-back check and statistics (pass C)")
    # ------------------------------------------------- pass C: read back, verify, statistics
    out_hdr = _read_header(out_path)
    try:
        stats_post, bbox_post = _verify_and_stats(hdr, out_hdr, conv, keep_ints, scale, offset, wkt_out, res,
                                                  pool, n)
    except RError:
        for p_ in (out_path,):
            if os.path.exists(p_):
                os.remove(p_)
        raise
    # verified; it is put under its final name at the very end, with the metadata
    out_names = [nm for nm, _ in column_layout(out_hdr)]
    post_stats = stats_post.to_rlist()
    timer.start("hull GeoJSON and metadata")

    if is_transformable and crs_out.input != "local":
        write_geojson(os.path.join(output_folder, fname + "_convex_hull_wgs84.GeoJSON"),
                      fname + "_convex_hull_wgs84", convex_hull_wgs84)
        log.info("CRS is valid and transformable and the convex hull was written to convex_hull_wgs84.GeoJSON")
    else:
        write_geojson(os.path.join(output_folder, fname + "_convex_hull_local.GeoJSON"),
                      fname + "_convex_hull_local", np.vstack([ring, ring[:1]]), local=True)
        log.info("The convex hull was written in local coordinates to convex_hull_local.GeoJSON")
    log.info(f"File {fname} is valid and has been written to {output_file}.")
    log.info("Writing Lasinfo for pointcloud before and after standardization.")
    pre = las_info(stats_pre, names, (xr[0], yr[0], xr[1], yr[1]), n, crs_in)
    post = RList.named([
        ("bbox", RList.named([("xmin", RVec("dbl", [bbox_post[0]])), ("ymin", RVec("dbl", [bbox_post[1]])),
                              ("xmax", RVec("dbl", [bbox_post[2]])), ("ymax", RVec("dbl", [bbox_post[3]]))])),
        ("point_count", RVec("int", [n])),
        ("crs", crs_json(crs_out)),
        ("dimensions", post_stats),
    ])
    pre.items.append(RVec("lgl", [False]))
    pre.names.append("standardized")
    post.items.append(RVec("lgl", [True]))
    post.names.append("standardized")
    # 1.3.0 metadata blocks (fix 10)
    repairs_all += [n_ for n_ in lay.notes if n_ not in repairs_all]
    if est.clamped_returns:
        repairs_all.append(f"{est.clamped_returns} points had return numbers outside 1..n; they were clamped.")
    if not is_transformable and crs_out.input == "local":
        repairs_all.append("No usable CRS: coordinates kept unchanged and marked as local (LOCAL_CS, metres).")
    if conv is not None:
        repairs_all.append(conv.method)
    if crs_out.input == "local":
        cblock = [("source", "local"), ("kind", "local"), ("epsg", None), ("name", "Local coordinates (metres)"),
                  ("wkt", LOCAL_CS_WKT1)]
    else:
        pj = conv.target if conv is not None else crs_info.crs
        kind = ("compound" if (conv is not None and conv.kind == "reproject" and pj.is_compound) else
                "projected" if pj.is_projected else "geographic" if pj.is_geographic else
                "geocentric" if pj.is_geocentric else "compound" if pj.is_compound else "other")
        cblock = [("source", "target_crs" if crs_info.reproject_to is not None else crs_info.source), ("kind", kind),
                  ("epsg", conv.target_epsg if conv is not None else crs_info.epsg), ("name", pj.name),
                  ("wkt", wkt_out)]
        if crs_info.reproject_to is not None and conv is not None:
            from .crsread import label as _label
            from .crsread import label_full as _label_full
            cblock.append(("reprojected_from", f"{_label_full(crs_info)} ({crs_info.source})"))
    crs_block = RList.named([(k, RVec("int" if k == "epsg" else "chr", [v])) for k, v in cblock] +
                            [("repairs", RVec("chr", list(crs_info.repairs) if crs_info is not None else [], asis=True))])
    conv_block = NULL if conv is None else RList.named([
        ("source_crs", RVec("chr", [conv.source.name])), ("target_crs", RVec("chr", [conv.target.name])),
        ("target_epsg", RVec("int", [conv.target_epsg])), ("kind", RVec("chr", [conv.kind])),
        ("method", RVec("chr", [conv.method]))])
    timer.stop()
    # resources and step timings go to the log only; Galaxy records the tool version (3DT-3544)
    log.info(f"Standardization {TOOL_VERSION}; resources: {res.cores} cores, {res.memory_mb} MB")
    from .stats import scratch_usage

    files, size = scratch_usage()
    if files:
        log.info(f"Exact statistics used {size / 1048576:.0f} MB of scratch disk ({files // 2} sorted tables).")
    for st_ in timer.steps:
        log.info(f"Step {st_['step']}: {st_['wall_s']:.1f} s, {st_['busy_cores']:.1f} busy cores, "
                 f"peak {st_['peak_rss_mb']:.0f} MB")
    doc = RList.named([("before_standardization", pre), ("after_standardization", post),
                       ("crs", crs_block),
                       ("repairs", RVec("chr", repairs_all, asis=True)), ("conversion", conv_block)])
    if stage:
        metadata_tmp_path = os.path.join(stage, os.path.basename(metadata_path))
    with open(metadata_tmp_path, "w", encoding="utf-8") as fh:
        fh.write(dumps_pretty(doc) + "\n")
    os.replace(metadata_tmp_path, metadata_path)
    os.replace(out_path, final_path)  # verified, sidecars in place: the LAZ goes last


def _may_convert(crs_info) -> bool:
    """True when convert.plan() can convert this CRS (degrees, Earth-centred, feet)."""
    if crs_info is None:
        return False
    if crs_info.reproject_to is not None:
        return True
    h = crs_info.horizontal
    if h.is_geographic or h.is_geocentric:
        return True
    if h.is_projected and h.axis_info:
        return abs(h.axis_info[0].unit_conversion_factor - 1.0) >= 1e-12 and \
            "foot" in (h.axis_info[0].unit_name or "").lower()
    return False


def _log_density(log, ring, n, min_density):
    covered_area = geo.polygon_area(ring) if ring.shape[0] >= 3 else 0.0
    point_density = n / covered_area if covered_area > 0 else math.inf
    log.info(f"Point density: {r_num(point_density)} points/m², minimum threshold: {min_density} points/m²")
    if point_density <= min_density:
        log.warn(f"Point density is less than or equal to {min_density} points per square meter. Is this maybe ALS data or multiple separated plots in one file?")


def list_free_iter(it):
    """Wrap a chunk iterator so decoding errors surface as exceptions of the first next()."""
    first = []
    try:
        first.append(next(it))
    except StopIteration:
        return iter(())
    def gen():
        yield first[0]
        try:
            yield from it
        except Exception as e:  # noqa: BLE001
            from .validate import Rejected
            raise Rejected(f"The point data cannot be decoded; the file is truncated or corrupt ({e}).") from e
    return gen()


def _verify_and_stats(hdr, out_hdr, conv, keep_ints, scale, offset, wkt_out, res, pool, n):
    """Read the written file back: compare count, CRS, bounds and coordinates with the input;
    compute the statistics of the written file."""
    from . import crsread

    problems = []
    if out_hdr.point_count != n:
        problems.append(f"point count {out_hdr.point_count} instead of {n}")
    got = geo.header_wkt(out_hdr)
    if got.strip() != wkt_out.strip():
        problems.append("the CRS record differs from the CRS that was meant to be written")
    stats_post = StatsSet(column_layout(out_hdr), out_hdr.point_count)
    mins = [math.inf] * 3
    maxs = [-math.inf] * 3
    worst = 0.0
    cp = res.chunk_points(max(hdr.record_length, out_hdr.record_length))
    # two streams at once (input and written file): half-size chunks and one chunk of
    # read-ahead each, so pass C holds about as much as pass A
    cp = max(250_000, cp // 2)
    it_in = iter_decoded(hdr, cp, prefetch=1)
    count = 0
    for raw_o, cols_o in iter_decoded(out_hdr, cp, prefetch=1):
        raw_i, cols_i = next(it_in)
        count += raw_o.shape[0]
        stats_post.add_chunk(cols_o, pool)
        for k, ax in enumerate("XYZ"):
            mins[k] = min(mins[k], float(cols_o[ax].min()))
            maxs[k] = max(maxs[k], float(cols_o[ax].max()))
        if keep_ints:
            for ax in "XYZ":
                if not np.array_equal(cols_o[ax], cols_i[ax]):
                    problems.append(f"{ax} coordinates changed")
                    break
        else:
            X, Y, Z = cols_i["X"], cols_i["Y"], cols_i["Z"]
            if conv is not None:
                X, Y, Z = convert_parallel(pool, conv, X, Y, Z, res.cores)
            for k, (ax, ref) in enumerate((("X", X), ("Y", Y), ("Z", Z))):
                d = float(np.max(np.abs(cols_o[ax] - ref))) if ref.size else 0.0
                worst = max(worst, d / scale[k])
    if count != n:
        problems.append(f"{count} points read back instead of {n}")
    if worst > 0.5 + 1e-6:
        problems.append(f"coordinates differ by {worst:.3f} scale units from the expected values")
    for k, (lo, hi) in enumerate(zip(out_hdr.mins, out_hdr.maxs)):
        if count and (lo != mins[k] or hi != maxs[k]):
            problems.append(f"header bounds of {'XYZ'[k]} do not match the points")
    if problems:
        raise RError("Read-back check of the written file failed: " + "; ".join(problems) + ".")
    return stats_post, (mins[0], mins[1], maxs[0], maxs[1])


def _renamed(cs, name):
    rl = cs.to_rlist()
    rl.items[0] = RVec("chr", [name])
    return rl


def convert_parallel(pool, conv, x, y, z, nblocks):
    n = x.shape[0]
    if nblocks <= 1 or n < 200_000:
        X, Y, Z = conv.apply(x, y, z)
        return np.asarray(X, dtype=np.float64), np.asarray(Y, dtype=np.float64), np.asarray(Z, dtype=np.float64)
    b = np.linspace(0, n, nblocks + 1).astype(np.int64)
    parts = list(pool.map(lambda ab: conv.apply(x[ab[0]:ab[1]], y[ab[0]:ab[1]], z[ab[0]:ab[1]]), zip(b[:-1], b[1:])))
    return tuple(np.concatenate([np.asarray(p[i], dtype=np.float64) for p in parts]) for i in range(3))


def encode_parallel(pool, cols, pf, hdr, eb_layout, eb_size, nblocks):
    n = cols["X"].shape[0]
    if nblocks <= 1 or n < 200_000:
        return encode_points(cols, pf, hdr, eb_layout, eb_size)
    bounds = np.linspace(0, n, nblocks + 1).astype(np.int64)
    parts = list(pool.map(lambda ab: encode_points({k: v[ab[0]:ab[1]] for k, v in cols.items()}, pf, hdr,
                                                   eb_layout, eb_size), zip(bounds[:-1], bounds[1:])))
    return tuple(np.concatenate([p[i] for p in parts]) for i in range(5))


_F32_0006 = np.float64(np.float32(0.006))


def encode_points(cols: dict, pf: int, hdr, eb_layout, eb_size: int):
    """Build raw point records the way rlas C_writer fills LASpoint (no compression)."""
    n = cols["X"].shape[0]
    rl = BASE_RECORD_LENGTH[pf] + eb_size
    rec = np.zeros((n, rl), dtype=np.uint8)
    flat = rec.reshape(-1)

    def put(off: int, arr: np.ndarray, dt: str):
        v = np.ndarray((n,), dtype=np.dtype(dt), buffer=flat, offset=off, strides=(rl,))
        v[...] = arr

    sx, sy, sz = hdr.scale
    ox, oy, oz = hdr.offset
    Xi = quantize_coord(cols["X"], ox, sx)
    Yi = quantize_coord(cols["Y"], oy, sy)
    Zi = quantize_coord(cols["Z"], oz, sz)
    put(0, Xi, "<i4")
    put(4, Yi, "<i4")
    put(8, Zi, "<i4")

    def g(name, default=0):
        return cols.get(name, None)

    def u8(a):
        return (np.asarray(a, dtype=np.int64) & 0xFF).astype(np.uint8)

    if "Intensity" in cols:
        put(12, (cols["Intensity"].astype(np.int64) & 0xFFFF).astype(np.uint16), "<u2")
    ext = pf >= 6 and hdr.version_minor >= 4
    zeros = np.zeros(n, dtype=np.int64)
    rn_out = np.zeros(n, dtype=np.int64)
    if not ext:
        rn = np.minimum(u8(g("ReturnNumber") if "ReturnNumber" in cols else zeros), 7).astype(np.int64)
        nr = np.minimum(u8(g("NumberOfReturns") if "NumberOfReturns" in cols else zeros), 7).astype(np.int64)
        sd = u8(cols["ScanDirectionFlag"]).astype(np.int64) & 1 if "ScanDirectionFlag" in cols else zeros
        ed = u8(cols["EdgeOfFlightline"]).astype(np.int64) & 1 if "EdgeOfFlightline" in cols else zeros
        b14 = (rn & 7) | ((nr & 7) << 3) | (sd << 6) | (ed << 7)
        cl = u8(cols["Classification"]).astype(np.int64) if "Classification" in cols else zeros
        cl = np.where(cl < 32, cl, 0)  # set_classification ignores >= 32
        sy_ = cols["Synthetic_flag"].astype(np.int64) if "Synthetic_flag" in cols else zeros
        kp = cols["Keypoint_flag"].astype(np.int64) if "Keypoint_flag" in cols else zeros
        wh = cols["Withheld_flag"].astype(np.int64) if "Withheld_flag" in cols else zeros
        b15 = (cl & 31) | (sy_ << 5) | (kp << 6) | (wh << 7)
        put(14, b14.astype(np.uint8), "u1")
        put(15, b15.astype(np.uint8), "u1")
        if "ScanAngleRank" in cols:
            put(16, (cols["ScanAngleRank"].astype(np.int64) & 0xFF).astype(np.uint8), "u1")
        if "UserData" in cols:
            put(17, u8(cols["UserData"]), "u1")
        if "PointSourceID" in cols:
            put(18, (cols["PointSourceID"].astype(np.int64) & 0xFFFF).astype(np.uint16), "<u2")
        if pf in (1, 3, 4, 5) and "gpstime" in cols:
            put(20, cols["gpstime"], "<f8")
        rgb_off = {2: 20, 3: 28, 5: 28}.get(pf)
        nir_off = None
        rn_out = rn
    else:
        rn = u8(cols["ReturnNumber"]).astype(np.int64) if "ReturnNumber" in cols else zeros
        nr = u8(cols["NumberOfReturns"]).astype(np.int64) if "NumberOfReturns" in cols else zeros
        put(14, ((rn & 15) | ((nr & 15) << 4)).astype(np.uint8), "u1")
        sy_ = cols["Synthetic_flag"].astype(np.int64) if "Synthetic_flag" in cols else zeros
        kp = cols["Keypoint_flag"].astype(np.int64) if "Keypoint_flag" in cols else zeros
        wh = cols["Withheld_flag"].astype(np.int64) if "Withheld_flag" in cols else zeros
        ov = cols["Overlap_flag"].astype(np.int64) if "Overlap_flag" in cols else zeros
        ch = (u8(cols["ScannerChannel"]).astype(np.int64) & 3) if "ScannerChannel" in cols else zeros
        sd = u8(cols["ScanDirectionFlag"]).astype(np.int64) & 1 if "ScanDirectionFlag" in cols else zeros
        ed = u8(cols["EdgeOfFlightline"]).astype(np.int64) & 1 if "EdgeOfFlightline" in cols else zeros
        b15 = sy_ | (kp << 1) | (wh << 2) | ((ov & 1) << 3) | (ch << 4) | (sd << 6) | (ed << 7)
        put(15, b15.astype(np.uint8), "u1")
        if "Classification" in cols:
            put(16, u8(cols["Classification"]), "u1")
        if "UserData" in cols:
            put(17, u8(cols["UserData"]), "u1")
        if "ScanAngle" in cols:
            # (I16)((ESA[j]/0.006f)): double division, truncation toward zero
            q = np.trunc(cols["ScanAngle"] / _F32_0006).astype(np.int64)
            put(18, (q & 0xFFFF).astype(np.uint16), "<u2")
        if "PointSourceID" in cols:
            put(20, (cols["PointSourceID"].astype(np.int64) & 0xFFFF).astype(np.uint16), "<u2")
        if "gpstime" in cols:
            put(22, cols["gpstime"], "<f8")
        rgb_off = 30 if pf in (7, 8, 10) else None
        nir_off = 36 if pf in (8, 10) else None
        rn_out = rn
    if rgb_off is not None:
        for k, c in enumerate(("R", "G", "B")):
            if c in cols:
                put(rgb_off + 2 * k, (cols[c].astype(np.int64) & 0xFFFF).astype(np.uint16), "<u2")
    if nir_off is not None and "NIR" in cols:
        put(nir_off, (cols["NIR"].astype(np.int64) & 0xFFFF).astype(np.uint16), "<u2")
    base = BASE_RECORD_LENGTH[pf]
    for eb, dt0, start, has_nd, nd, offset, scale in eb_layout:
        v = eb_encode(cols[eb.name], dt0, offset, scale, has_nd, nd)
        put(base + start, v, v.dtype.str)
    return rec, Xi, Yi, Zi, rn_out


def write_geojson(path: str, layer: str, ring: np.ndarray, local: bool = False) -> None:
    """The hull as GeoJSON in WGS 84, or with local=True in local coordinates. GeoJSON without a CRS
    (or with "crs": null) is read as WGS 84, so a local one names the LOCAL_CS of the LAZ, which GDAL reads."""
    crs = json.dumps(LOCAL_CS_WKT1) if local else '"urn:ogc:def:crs:OGC:1.3:CRS84"'
    coords = ", ".join(f"[ {repr(float(x))}, {repr(float(y))} ]" for x, y in ring)
    txt = ('{\n"type": "FeatureCollection",\n'
           f'"name": "{layer}",\n'
           f'"crs": {{ "type": "name", "properties": {{ "name": {crs} }} }},\n'
           '"features": [\n'
           '{ "type": "Feature", "properties": { }, "geometry": { "type": "Polygon", "coordinates": [ [ '
           + coords + ' ] ] } }\n]\n}\n')
    if os.path.exists(path):
        os.remove(path)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(txt)


class _CheckAcc:
    """The subset of lidR::las_check() diagnostics that is cheap to stream."""

    def __init__(self, names):
        self.names = names
        self.below0 = 0
        self.n = 0
        self.zero_counts = {k: 0 for k in ("gpstime", "PointSourceID", "ScanDirectionFlag", "EdgeOfFlightline")}
        self.ground = 0
        self.flags = {"Withheld_flag": 0, "Synthetic_flag": 0, "Keypoint_flag": 0}
        self.userdata_nonzero = 0
        self.has_na: dict[str, bool] = {}
        self.cells: dict[tuple[int, int], float] = {}

    def add(self, cols):
        self.n += cols["X"].shape[0]
        self.below0 += int((cols["Z"] < 0).sum())
        for k in self.zero_counts:
            if k in cols:
                self.zero_counts[k] += int((cols[k] == 0).sum())
        if "Classification" in cols:
            self.ground += int((cols["Classification"] == 2).sum())
        for k in self.flags:
            if k in cols:
                self.flags[k] += int(cols[k].sum())
        if "UserData" in cols:
            self.userdata_nonzero += int((cols["UserData"] != 0).sum())
        for k, v in cols.items():
            if v.dtype.kind == "f":
                if np.isnan(v).any():
                    self.has_na[k] = True
            elif v.dtype == np.int32:
                if (v == INT_NA).any():
                    self.has_na[k] = True

    def messages(self, hdr, crs, stats):
        errors, warnings, infos = [], [], []
        nas = [k for k in self.names if self.has_na.get(k)]
        if nas:
            errors.append("The following attributes contain NAs: " + ", ".join(nas))
        if not hdr.wkt_bit:
            code = geo.header_epsg(hdr)
            if code != 0 and geo.crs_from_epsg(code).is_na:
                errors.append(f"EPSG code {code} unknown")
        else:
            w = geo.header_wkt(hdr)
            if w != "" and geo.crs_from_wkt(w).is_na:
                errors.append("WKT OGC CS not parsed")
        if self.below0 > 0:
            warnings.append(f"{self.below0} points below 0")
        for k in ("gpstime", "PointSourceID", "ScanDirectionFlag", "EdgeOfFlightline"):
            if k in self.names and self.zero_counts[k] == self.n:
                infos.append(f"'{k}' attribute is not populated")
        for k, label in (("Withheld_flag", "withheld"), ("Synthetic_flag", "synthetic"), ("Keypoint_flag", "keypoint")):
            if self.flags[k] > 0:
                infos.append(f"{self.flags[k]} points flagged '{label}'")
        if "UserData" in self.names and self.userdata_nonzero > 0:
            infos.append(f"{self.userdata_nonzero} points have a non 0 UserData attribute. This probably has a meaning")
        if "Classification" in self.names:
            infos.append("The point cloud is ground classified" if self.ground > 0 else "The point cloud is not ground classified")
        return errors, warnings, infos
