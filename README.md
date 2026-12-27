# 3Dtrees point cloud standardization (pc-standard) 1.3.0

`pc-standard` checks and standardizes LAS/LAZ point clouds for the 3Dtrees platform. It runs in two modes:

* **single file**: it reads one cloud, finds and checks its coordinate reference system (CRS), converts the coordinates when needed, and writes a LAS 1.4 LAZ, a metadata JSON, a JSON-lines log and the convex hull in WGS 84.
* **collection**: it summarises a folder of clouds and checks that they belong together (the "gate").

1.3.0 is written in Python. The R implementation of 1.2.1 (`src/*.R`) is kept for reference, its image is built from `Dockerfile.r-1.2.1`, and a faithful Python port of it is on the branch `port-python-1.2.1`.

## Usage

```bash
docker build -t pc-standard:1.3.0 .
docker run --rm -v $PWD:/data -w /data -e GALAXY_SLOTS=8 -e GALAXY_MEMORY_MB=16000 pc-standard:1.3.0 python -m pc_standard \
    --dataset-path input.laz --output-dir out --method single_file
docker run --rm -v $PWD:/data -w /data pc-standard:1.3.0 python -m pc_standard --dataset-path tiles/ --output-dir out --method collection
# without Docker
pip install numpy==2.1.3 lazrs==0.7.0 pyproj==3.7.0 shapely==2.0.6 pyshp==2.3.1
PC_STANDARD_PROJ_DATA=/path/to/proj PC_STANDARD_GEODATA=geodata python -m pc_standard --dataset-path input.laz --output-dir out
```

### Options

| option | meaning |
|---|---|
| `--dataset-path`, `--dataset_path` | input file (single file) or folder (collection) |
| `--output-dir`, `--output_dir` | existing output folder |
| `--method` | `single_file` (default) or `collection` |
| `--source-crs` | per file: the CRS the coordinates ARE in (an EPSG code `25832`/`EPSG:25832`, a WKT string, or `local`); relabels, never reprojects (degrees/feet/ECEF still go to UTM metres as without the flag) |
| `--target-crs` | per dataset: the CRS to deliver in (EPSG code or WKT); files in another CRS are reprojected into it |
| `--min-density` | point density warning threshold in points/m² (default 10) |
| `--approx-location "(lon, lat)"`, `--approx-lon/--approx-lat` | collection centroid supplied by the user (WGS 84) |

### Resources

- **Cores:** `GALAXY_SLOTS`; else the cgroup CPU quota; else at most 8 (never the whole node).
- **Memory:** `GALAXY_MEMORY_MB`; else the cgroup limit; else 8 GB.
- **How the file is processed:** it is streamed in chunks sized to the memory grant, about one eighth of it per chunk. LAZ is decoded and encoded on all granted cores (lazrs). Temporary files are not used.
- **Measured:** speed and peak memory are in `compare/REPORT-1.3.0.md`.

## What a single-file run does

The full list of branches and messages is in [`docs/decision-tree.md`](docs/decision-tree.md). In short:

1. **Reject unusable input.** Exit 1, one sentence, nothing written, for:
   - not LAS;
   - a LAS version outside 1.0–1.4;
   - 0 points;
   - a truncated or corrupt file;
   - a scale factor that is NaN, 0 or negative, or an offset that is not finite.

   Odd but valid scale factors (0.002, 0.0003, DJI 1e-8) are read.
2. **Find the CRS.** The first source that gives one wins:
   1. the WKT record (VLR or EVLR, whether the WKT bit is set or not);
   2. the GeoKeys EPSG code (also when the WKT record is empty);
   3. user-defined GeoKeys rebuilt from their projection parameters and identified to EPSG;
   4. the GeoTIFF citation text.

   Repairs are recorded:
   - TOWGS84/BoundCRS → its source CRS;
   - a GEOGCS with angle unit "Meter" → the WKT's own AUTHORITY code;
   - a compound CRS → its horizontal part is used for checks and transformations.

   EPSG codes are identified with `min_confidence = 25`.
3. **Check that the CRS fits the data.** The header-bounds centre and corners must lie in the CRS area of use (+2°) and on land (Natural Earth 10 m land or minor islands). Degrees and Earth-centred coordinates must have plausible ranges. A CRS that fails is not used, and the reasons are recorded.
4. **Apply `--source-crs`, then `--target-crs`.**
   - `--source-crs` relabels: the given CRS replaces the file's CRS label; the coordinates are not reprojected into another CRS (degrees, feet and Earth-centred coordinates still go to UTM metres as in step 6, feet heights to metres; X/Y keep their scale when only Z changes). It stops when the coordinates cannot be in it (wrong units, outside its area of use, at sea) or when it names another height datum than the file's.
   - `--source-crs local` never stops and never moves points: the file's CRS is dropped and a `LOCAL_CS` is written (also for numbers that look like degrees or Earth-centred). A `--target-crs` is then not applied.
   - `--target-crs` reprojects: when the CRS after relabelling differs, the points are reprojected from it, as written (a real TOWGS84 datum shift is used, a weak EPSG guess is not), into the target (`conversion.kind = reproject`, `crs.reprojected_from`, `crs.source = target_crs`). The height system stays (in metres); a target height system of the same datum in other units converts Z; ellipsoidal heights of Earth-centred or 3D geographic files stay ellipsoidal. Data outside the target's area of use (+2°, checked on the points read) stop. The target must be a projected CRS in metres (one CRS for the whole dataset); degrees, feet or Earth-centred targets stop. A file with no usable CRS and no `--source-crs` stops: it cannot be reprojected.
   - A target with a height system needs the file's own height system (or one given with `--source-crs`); a 3D projected target stops; depth axes are never relabelled as heights. A stale horizontal label keeps its height system as evidence for a relabel. With both flags the points read must fit the source's and the target's area of use.
   - With either flag every output is metric: a height system in feet becomes the same height datum in metres (Z converted).
   - Supported for both flags (and for a file CRS that is reprojected): CRSs of the EPSG database (an EPSG code, or a WKT that means the same) in metres, feet or degrees, or Earth-centred, optionally with an EPSG height system with an upward axis in metres or feet. Anything else stops with the reason: custom projections, other units (km, grads), depth axes, 3D or Earth-centred definitions with a datum shift, a 3D CRS whose height unit differs from its map unit, and a height datum other than the file's (a geoid model would be needed). A height-only or engineering CRS stops; `--target-crs local` stops.
   - Earlier outputs are kept until the new ones are complete; a run that stops leaves them unchanged. All of this is decided before existing outputs are touched. The collection step does not reproject: with `--target-crs` every tile must already be in it.
5. **No usable CRS:** the coordinates are kept and an explicit `LOCAL_CS` in metres is written; the hull GeoJSON is in local coordinates. Earth-centred coordinates with nothing naming their CRS stop the run and ask for `--source-crs`.
6. **Convert to UTM:**
   - geographic degrees, Earth-centred coordinates and projected CRSs in feet go to the UTM zone of the data centre;
   - target: WGS 84 → 326xx/327xx, ETRS89 → 258xx, other datums → their EPSG "… / UTM zone" CRS when it exists;
   - 1 mm scale; source, target and method are recorded.
7. **Write LAS 1.4.**
   - Point formats: 0/1/4/6/9 → 6, 2/3/5/7 → 7, 8/10 → 8 (NIR kept); waveform packets are dropped.
   - One WKT record with the WKT bit set; GeoKeys and other VLRs are dropped and listed (Text Area kept).
   - Values are copied exactly: scan angles, flags, classification, extra bytes of every type. Deprecated array extra bytes are split into scalar fields; undocumented bytes are dropped and listed.
   - The source scale/offset is kept when it fits int32. Return numbers outside 1..n are clamped and counted. The GPS time bit is set from the values.
8. **Read the file back** and compare the point count, CRS record, header bounds and coordinates with the input. A mismatch deletes the LAZ and fails the run.
9. **Write the metadata JSON** and the hull GeoJSON.

## Outputs

**`NAME.laz`**: LAS 1.4, PF 6/7/8, LASzip compressed.

**`NAME.json`**:
- `before_standardization` / `after_standardization` (the 1.2.1 keys): `bbox`, `point_count`, `crs` (JSON text with `input` and `wkt`), `dimensions` (per attribute), `standardized`. The "after" statistics describe the written file.
- `tool_version`: `"1.3.0"`.
- `crs`: `source` (`file_wkt` | `file_geokeys` | `file_citation` | `source_crs` | `target_crs` | `local`), `kind`, `epsg`, `name`, `wkt`, `repairs`; `reprojected_from` when the points were reprojected into the target CRS.
- `repairs`: every repair, conversion, dropped record and clamp, as sentences.
- `conversion`: `source_crs`, `target_crs`, `target_epsg`, `kind` (`geographic` | `geocentric` | `feet` | `reproject`), `method` (`{}` when there was no conversion).
- `resources` (`cores`, `memory_mb`) and `steps`: per step `wall_s`, `busy_cores`, `peak_rss_mb`.

**`NAME.log.jsonl`**: logger JSON lines (1.2.1 layout).

**`NAME_convex_hull_wgs84.GeoJSON`**: the convex hull in WGS 84, with a usable CRS.

**`NAME_convex_hull_local.GeoJSON`**: the convex hull in local coordinates, without one. Its `crs` is the `LOCAL_CS` of the LAZ; GDAL and QGIS read that, but a reader that ignores `crs` takes the numbers for longitude and latitude.

**`collection_summary.json`** (collection mode):
- the 1.2.1 keys;
- `collection.gate` (`passed`, `errors`, `warnings`, `tiles_far_from_others`);
- exact collection statistics in `global_attribute_stats`;
- `tool_version` and `resources`.

### Statistics

The statistics are computed per attribute in `dimensions`, per file in collection mode, and per collection:

| key | definition |
|---|---|
| `count`, `nulls`, `n` | values, missing values (extra-bytes no_data), non-missing values |
| `minimum`, `maximum` | exact |
| `average`, `stddev` | from the sum and the sum of squares (as in 1.2.1) |
| `sumofvals`, `sumofsqvals` | sum and sum of squares (integer sums beyond int32 become doubles) |
| `median` | exact, as R `median()` (mean of the two middle values for an even count) |
| `q05`, `q95` | exact, as R `quantile(type = 7)` |
| `distinct` | exact number of distinct values |
| `statistics_method` | how the values were computed |

Medians, quantiles and distinct counts come from a counting table of the stored values. The table is merged over all chunks and, for collections, over all files, so they are exact at any point count.

Limit: above 5·10⁷ distinct values per attribute (in practice `gpstime` of very large clouds), `median`, `q05`, `q95` and `distinct` are `null` and `statistics_method` says so.

Logical flags carry `count`, `nulls` and `distinct` only.

### Collection gate

The gate runs on the standardized outputs. It compares horizontal CRSs with PROJ and always checks height systems when all tiles are georeferenced.

- **Fails** (exit 1, naming the files, summary still written) when horizontal CRSs differ, local and georeferenced tiles are mixed, or the height checks fail.
- **Warns** when a tile is more than 100 m from every other tile.

Either every tile must specify the same height datum and unit with an upward axis, or every tile must omit the height system. Depth axes always fail. A geoid grid named in the WKT (`EXTENSION["PROJ4_GRIDS",…]`) does not change the height system. Without `--target-crs`, tiles can share a height system in feet even when X and Y are in metres.

With `--target-crs`, any declared heights must be in metres. If the target specifies a height datum, every tile must specify that datum.

One- and two-point tiles are handled.

## Development

```bash
python -m pytest tests                   # tests with small synthetic files
python compare/make_synthetic.py OUT     # 1.2.1 comparison corpus
python compare/make_synthetic_130.py OUT # 1.3.0 cases (CRS patterns, rejects, conversions)
python compare/compare_versions.py run  --corpus LIST --tool-dir REPO --out DIR
python compare/compare_versions.py diff --base DIR_121 --new DIR_130   # every changed output with its reason
python compare/compare.py run --case C --input F                       # R 1.2.1 vs Python, in Docker
```

Reports:
- `compare/REPORT.md`: the faithful port vs 1.2.1.
- `compare/REPORT-1.3.0.md`: 1.3.0 vs 1.2.1.
- `compare/changes/fixNN-*.md`: changes per fix.
- `compare/linear-examples.md`: 1.2.1 bugs with reproductions.
- `CHANGELOG.md`
