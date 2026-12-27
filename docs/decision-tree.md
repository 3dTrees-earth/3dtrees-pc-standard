# Decision tree of pc-standard 1.3.0 (single-file mode)

The branches below are the ones the code takes, in order, with the function that
decides each step. The messages are quoted as the tool writes them (`Error: …` on
stderr for stops, log/`repairs` entries otherwise). Use this list to draw the figure.

## 0. Options (`cli.main`)

- Bad option values stop with argparse's message (exit 1).
  This covers `--approx-location` without two numbers, and `--approx-location` together with `--approx-lon/--approx-lat`.
- Cores = `GALAXY_SLOTS`; else the cgroup CPU quota; else min(8, the CPUs the process may use). Memory = `GALAXY_MEMORY_MB`; else the cgroup limit; else 8192 MB.

## 1. Input checks (`validate.check_input`) — STOP, nothing written

| test | message |
|---|---|
| no `LASF` signature | The input is not a LAS/LAZ file (the LASF signature is missing). |
| header shorter than 227 bytes | The file is truncated: the LAS header is incomplete. |
| version not 1.0–1.4 | LAS version X.Y is not supported; only LAS 1.0 to 1.4 can be standardized. |
| point format not 0–10 / record too short | Point data format N is not defined … / The point record length … is shorter … |
| scale NaN, 0 or negative | The X scale factor in the header is …; it must be a positive finite number. |
| offset NaN or infinite | The X offset in the header is …; it must be a finite number. |
| 0 points | The file contains no points. |
| point data start beyond the file end | The file is truncated: it ends before the point data starts. |
| LAZ without a LASzip record, or chunk table beyond the end | The LAZ file has no LASzip record … / The file is truncated: the LAZ chunk table lies beyond the end of the file. |
| LAS shorter than header + n × record length | The file is truncated: the header announces N points, but the file holds only M. |
| LAZ that fails to decode while reading | The point data cannot be decoded; the file is truncated or corrupt (…). |

Odd but valid scale factors (0.002, 0.0003, 1e-8) pass.

## 2. Source and target CRS option check (`crsread.resolve`, before anything is written)

If `--source-crs` or `--target-crs` is given:

- **Cannot be parsed** → STOP: The source CRS "…" cannot be used: it is neither an EPSG code, nor WKT, nor "local".
- **Fails the plausibility test (step 4)** → STOP: The {detected|uploader} source CRS NAME does not fit the data: REASON.

## 3. File CRS (`crsread.read_crs`), first hit wins

1. **WKT record**: VLR, else EVLR, whatever the global-encoding bit says.
   - Bit unset → repair "The WKT record was used although the global-encoding WKT bit is not set."
   - GEOGCS angle unit "Meter" → repair "… used the WKT's own AUTHORITY code EPSG:N."
2. **GeoKeys EPSG**: ProjectedCSType 3072, else GeographicType 2048 when the model type is geographic/geocentric.
   - WKT bit set but the WKT record is empty → repair "The WKT bit is set but the WKT record is empty or missing; used the GeoKeys."
3. **User-defined GeoKeys** (3072 = 32767): rebuilt from 3075 (TM, Mercator, LCC 1SP/2SP, Albers) and parameters 3078–3092, units 3076, datum 2048 or ellipsoid 2057/2059.
   - Oblique Mercator (3075 = 3) only in the Swiss form (azimuth 90°, metres; LV95, LV03) and only when all parameters equal an EPSG definition; otherwise not used.
   - Repair "Rebuilt the user-defined GeoKeys projection from its parameters."
   - Used when identified as EPSG; otherwise kept as a last resort after step 4 below.
4. **GeoTIFF citation** (3073, 1026, 2049) matching an EPSG CRS name → repair "Took the CRS from the GeoTIFF citation "…"."
5. **None** → no CRS.

Every hit then goes through `_finish`:

- BoundCRS/TOWGS84 → source CRS, with repair "Dropped the datum shift (TOWGS84 / BoundCRS) and used its source CRS."
- Compound CRS → horizontal part used for checks and transforms, with repair "Compound CRS: the horizontal part "…" is used …".
- EPSG identification with min_confidence 25 → repair "Identified the CRS as EPSG:N." when the definition had no EPSG ID.

## 4. Plausibility of the file CRS (`plausible.check`) on the header bounds

The first failing test returns a reason. A failure is logged as "CRS NAME not usable: REASON", recorded in `repairs`, and the file CRS is dropped (treated as none).

| test | reason |
|---|---|
| geographic CRS, coordinates outside ±180/±90 | The coordinates (…) are not longitudes/latitudes, but NAME is geographic. |
| geographic CRS spanning > 5° | The data span more than 5 degrees, implausible for a point cloud in NAME. |
| geocentric CRS, centre > 100 km from radius 6371 km | The coordinates lie N km from the Earth's centre, not near its surface, but NAME is Earth-centred. |
| centre/corners cannot be transformed to WGS 84 (e.g. engineering CRS) | The header bounds cannot be transformed from NAME to WGS 84 (…). / … do not map to valid longitudes/latitudes … |
| centre or a corner outside the area of use + 2° | The data (centre lon, lat) lie outside the area of use of NAME (AREA). |
| neither the centre nor a corner on Natural Earth land or minor islands | Neither the centre (…) nor a corner of the data lies on land. |

## 5. Combine with `--source-crs` and `--target-crs` (`crsread.resolve`)

First `--source-crs` (relabel, per file):

| file CRS | given source CRS | result | log note |
|---|---|---|---|
| any | `local` | local coordinates, points unchanged, never stops | Used the source CRS (local coordinates); the file's CRS, if any, is not used. |
| none or not usable | any map CRS | source CRS labels the coordinates (area of use checked on header and points) | Used the source CRS (…); the file names no usable CRS. |
| usable (same or different) | any map CRS | source CRS labels the coordinates; points not moved | The source CRS (…) replaces the file's CRS … (no reprojection). |
| height system | other height datum (or file heights ellipsoidal) | stop: needs a geoid model | — |
| any | height-only or engineering CRS | stop | — |

Then `--target-crs` (reproject, per dataset), on the CRS after the first step:

| CRS after step 1 | target | result | log note |
|---|---|---|---|
| local (`--source-crs local`) | any | target not applied, local coordinates | … the target CRS is not applied … |
| none (no source given, file CRS missing or not usable) | any | stop: cannot reproject without a source | — |
| same as the target (pyproj equivalence) | map CRS | points stay; feet heights become metres of the same datum | The data are already in the target CRS … |
| differs | projected CRS in metres | reprojected (exact definition) into the target | CRS … differs from the target CRS …: reprojected to … |
| any | `local`, height-only, engineering, geographic, Earth-centred or feet | stop | The target CRS … is …; give a projected CRS in metres … |

Collection with `--target-crs`: every tile must already be in the target CRS, else STOP "Tiles not in the target CRS …: … (run the single-file step with --target-crs first)."; with `--source-crs local` the target is not applied.

## 6. Earth-centred without a CRS (`convert.looks_earth_centred`)

No CRS, and the header-bounds centre lies within 100 km of radius 6371 km (and `--source-crs` is not `local`) → STOP: The coordinates look Earth-centred (ECEF) but nothing names their CRS; give it with --source-crs, for example EPSG:4978.

## 7. Read pass A: statistics, convex hull, transform test (`single._run_single_body`)

- The 1.2.1 EPSG:4978 transform test on 100 points remains. If it fails: log "Error in transforming CRS: …", then no usable CRS.
- The hull goes to WGS 84. A vertex outside ±180/±90 → log "Implausible bbox detected.", then no usable CRS.

## 8. No usable CRS → local (`single`, 3DT-663/1293/1262)

- Coordinates are kept unchanged and LOCAL_CS["Local coordinates (metres)"] is written.
- Repair: "No usable CRS: coordinates kept unchanged and marked as local (LOCAL_CS, metres)."
- The hull GeoJSON is in local coordinates (`NAME_convex_hull_local.GeoJSON`, `crs` = that LOCAL_CS).

## 9. Conversion (`convert.plan`), only with a usable CRS

| CRS kind | action |
|---|---|
| geographic (degrees) | → UTM zone of the data centre |
| geocentric | → lon/lat of the centre (via 4979 / 4937) → UTM zone |
| projected, unit foot / US survey foot | → UTM zone; Z multiplied by the unit factor |
| projected in metres, other | no conversion |

UTM target:
1. ETRS89 datum, north, zones 28–38 → EPSG 258zz.
2. Other datum → the EPSG CRS named "DATUM / UTM zone NNx" if it exists.
3. Otherwise WGS 84 326zz / 327zz.

Scale 0.001 m; offsets = floor of the converted minimum. Repair: "Converted … from SOURCE to TARGET (EPSG:N) with PROJ (…); scale 0.001 m[, Z multiplied by F]."

## 10. Writer (`writer14`, 3DT-2840/1972)

- **Point format:** PF 0/1/4/6/9 → 6; 2/3/5/7 → 7; 8/10 → 8. Repairs: "Point data format N written as M (LAS 1.4)."; for 4/5/9/10 "Waveform packet descriptors were dropped …"; for 0/2 "The input has no GPS time; it is written as 0."; for PF < 6 "Legacy scan angle ranks … converted to 0.006 degree units."
- **Extra bytes:**
  - Types 1–10 are kept as they are.
  - Types 11–30 are split into NAME_0…NAME_k; repair "Deprecated array extra bytes … were split …".
  - Type 0 is dropped; repair "Undocumented extra bytes … were dropped."
  - Bytes without a description are dropped; repair "N undescribed extra bytes per point were dropped."
- **VLRs:** written are one WKT record (WKT1_GDAL, WKT2 if not expressible), the extra-bytes record and Text Area records. Every other VLR/EVLR is dropped; repair "Dropped the VLR USER/ID ("…")."
- **Scale/offset:** the source scale and offset are kept when every coordinate fits an int32. Otherwise scale 0.001 with offsets near the data; repair "The source scale/offset cannot store …". After a conversion, step 9 decides them.
- **Coordinates:** the stored integers are copied exactly when scale and offset are kept and nothing was converted; otherwise they are quantised.
- **Return numbers:** outside 1..n they are clamped (n < 1 → n = max(r, 1); r → clip(r, 1, n)) and counted; repair "N points had return numbers outside 1..n; they were clamped."
- **GPS bit:** global-encoding bit 0 is set when any GPS time is outside 0…604800 s. The WKT bit is always set.

## 11. Read-back check, pass C (`single._verify_and_stats`) — STOP on mismatch

The written file is read back and compared with the input:

- point count;
- the WKT record against the one that was meant to be written;
- header bounds against the points;
- coordinates: equal when copied, within 0.5 scale units otherwise.

Any mismatch removes the LAZ and stops: Read-back check of the written file failed: ….

The statistics of `after_standardization` are computed in this pass, on the written file.

## 12. Outputs

- `NAME.laz`
- `NAME.json`: before/after statistics plus `tool_version`, `crs`, `repairs`, `conversion`, `resources`, `steps`
- `NAME.log.jsonl`
- `NAME_convex_hull_wgs84.GeoJSON` when the CRS is usable, else `NAME_convex_hull_local.GeoJSON`

# Collection mode (`collection.run_collection`)

1. List `*.las`/`*.laz` (case-insensitive) in the folder, sorted like R's `sort()`. An empty folder stops.
2. For each file: input checks (step 1, the message names the file); CRS as in steps 3–5; statistics with counting tables; exact hull.
3. **Gate** (meant to run on the standardized outputs):
   - Local and georeferenced files mixed → error "Local and georeferenced tiles are mixed (local: …; georeferenced: …)."
   - Horizontal CRSs unequal by PROJ (`CRS.equals`, axis order ignored) → error "The tiles do not share one CRS: a (EPSG:…), b (EPSG:…)."
   - All tiles georeferenced, with or without flags → compare height systems. Every tile must use the same height datum and unit with an upward axis, or all must omit the height system. A mismatch or depth axis → error naming the tiles. Without `--target-crs`, matching heights in feet pass.
   - With `--target-crs`, declared heights must be upward metres. If the target names a height datum, every tile must have that datum, even if the target names it in feet.
   - A file more than 100 m from every other file (lon/lat collections measured in UTM) → warning "NAME is D m from every other tile."
   - One- and two-point tiles give point/line hulls.
4. `collection_summary.json` is always written: the 1.2.1 keys plus `collection.gate`, exact collection statistics in `global_attribute_stats`, `tool_version` and `resources`. If the gate has errors, the run then stops with exit 1 and the error text.
