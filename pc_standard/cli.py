"""Command line of the Python port; same options and validation as src/parameters.R."""
from __future__ import annotations

import argparse
import math
import os
import re
import sys

from . import __version__
from .resources import Resources


def _stop(msg: str, fn: str = "parse_parameters()") -> None:
    sys.stderr.write(f"Error in {fn} : {msg}\nExecution halted\n")
    sys.exit(1)


def parse_approx_location(value):
    if value is None:
        return None
    trimmed = str(value).strip()
    if not trimmed:
        return None
    pat = r"[-+]?(?:[0-9]*\.[0-9]+|[0-9]+\.?[0-9]*)(?:[eE][-+]?[0-9]+)?"
    matches = re.findall(pat, trimmed)
    if len(matches) != 2:
        _stop("Approximate location must contain exactly two numbers in lon, lat order, for example: (7.85, 47.99)",
              "parse_approx_location(args$approx_location)")
    lon = float(matches[0])
    lat = float(matches[1])
    if not math.isfinite(lon) or lon < -180 or lon > 180:
        _stop("Approximate location longitude must be between -180 and 180.", "parse_approx_location(args$approx_location)")
    if not math.isfinite(lat) or lat < -90 or lat > 90:
        _stop("Approximate location latitude must be between -90 and 90.", "parse_approx_location(args$approx_location)")
    return lon, lat


def validate_pair(lon, lat):
    lon_missing = lon is None or (isinstance(lon, float) and math.isnan(lon))
    lat_missing = lat is None or (isinstance(lat, float) and math.isnan(lat))
    fn = "validate_approx_coordinate_pair(args$approx_lon, args$approx_lat)"
    if lon_missing != lat_missing:
        _stop("Approximate longitude and latitude must be provided together.", fn)
    if not lon_missing and not lat_missing:
        if not math.isfinite(lon) or lon < -180 or lon > 180:
            _stop("Approximate longitude must be between -180 and 180.", fn)
        if not math.isfinite(lat) or lat < -90 or lat > 90:
            _stop("Approximate latitude must be between -90 and 90.", fn)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="3DTrees LAS/LAZ validation and standardization tool")
    p.add_argument("--version", action="version", version=__version__)
    p.add_argument("--dataset-path", "--dataset_path", dest="dataset_path", type=str, required=True, default="/in/",
                   help="Input dataset path of (LAS/LAZ) files or folders")
    p.add_argument("--output-dir", "--output_dir", dest="output_dir", type=str, required=True, default="/out",
                   help="Output directory")
    p.add_argument("--min-density", "--min_density", dest="min_density", type=int, required=False, default=10,
                   help="Minimum point density threshold (points per square meter)")
    p.add_argument("--method", type=str, default="single_file",
                   help="Is the input a single las/laz file or a colelction. Collection will check the collection while single files get standardized.")
    p.add_argument("--approx-location", "--approx_location", dest="approx_location", type=str, required=False,
                   help="Approximate collection WGS84 point as a lon, lat tuple, for example: (7.85, 47.99). Overrides the calculated collection centroid.")
    p.add_argument("--approx-lon", "--approx_lon", dest="approx_lon", type=float, required=False,
                   help="Deprecated. Approximate collection longitude in EPSG:4326. Use --approx-location instead.")
    p.add_argument("--approx-lat", "--approx_lat", dest="approx_lat", type=float, required=False,
                   help="Deprecated. Approximate collection latitude in EPSG:4326. Use --approx-location instead.")
    p.add_argument("--source-crs", "--source_crs", dest="source_crs", type=str, required=False, default=None,
                   help="The CRS the file's coordinates ARE in, named by a person (per file): an EPSG code, a WKT "
                        "string, or 'local'. It replaces the file's CRS label (no reprojection; degrees/feet/ECEF still go to UTM metres). 'local' keeps the "
                        "coordinates as stored and never stops. The run stops if the CRS cannot fit the coordinates.")
    p.add_argument("--target-crs", "--target_crs", dest="target_crs", type=str, required=False, default=None,
                   help="The CRS to deliver the points in (one per dataset): a projected CRS in metres (EPSG code or WKT). Files in another "
                        "CRS (after --source-crs) are reprojected into it. Not applied "
                        "with --source-crs local; a file with no usable CRS and no --source-crs stops.")
    return p


def main(argv=None) -> int:
    res = Resources.from_env()
    res.apply_threads()
    try:
        args = build_parser().parse_args(argv)
    except SystemExit as e:  # R's argparse stops with status 1
        return 1 if e.code else 0
    if not os.path.exists(args.dataset_path):
        _stop(f"Input dataset path does not exist: {args.dataset_path}")
    if not os.path.isdir(args.output_dir):
        _stop(f"Output directory does not exist: {args.output_dir}")
    loc = parse_approx_location(args.approx_location)
    if loc is not None:
        if args.approx_lon is not None or args.approx_lat is not None:
            _stop("Use either --approx-location or --approx-lon/--approx-lat, not both.")
        args.approx_lon, args.approx_lat = loc
    validate_pair(args.approx_lon, args.approx_lat)
    from . import stats as _stats

    _stats.configure(res.memory_mb)

    from .rlog import RLogger
    from .single import RError
    from .validate import Rejected

    try:
        if args.method == "single_file":
            from .single import run_single

            run_single(args.dataset_path, args.output_dir, args.min_density, RLogger(), res,
                       source_crs=args.source_crs, target_crs=args.target_crs)
        elif args.method == "collection":
            from .collection import run_collection

            run_collection(args.dataset_path, args.output_dir, args.approx_lon, args.approx_lat, res,
                           source_crs=args.source_crs, target_crs=args.target_crs, log=RLogger())
        else:
            sys.stderr.write("Error: Method not recognized. Use 'single_file' or 'collection'\nExecution halted\n")
            return 1
    except Rejected as e:
        sys.stderr.write(f"Error: {e}\nExecution halted\n")
        return 1
    except RError as e:
        msg = str(e)
        sys.stderr.write((msg if msg.startswith("Error") else f"Error: {msg}") + "\nExecution halted\n")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
