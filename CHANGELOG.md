# Changelog

## Unreleased

### Changed
- `--source-crs` and the new `--target-crs` split the two jobs (Kilian, 12 Dec 2026).
  - `--source-crs` (per file) names the CRS the coordinates ARE in. It replaces the file's CRS label and
    never reprojects between CRSs (the 1.3.0 meaning; degrees, feet and Earth-centred coordinates still go
    to UTM metres as in 1.3.0, and feet heights to metres). `--source-crs local` never stops and never moves points; it drops
    the file's CRS and writes a `LOCAL_CS`, also for degree- or Earth-centred-looking numbers. Local tiles
    with offsets keep their layout and pass the collection gate.
  - `--target-crs` (per dataset) names the CRS to deliver in. A file in another CRS (after `--source-crs`) is
    reprojected from its exact definition (a real TOWGS84 datum shift kept, no low-confidence EPSG guess); its
    height system stays (in metres). The target must be a projected CRS in metres (degrees, feet or
    Earth-centred targets stop: they would end in per-tile UTM zones). Data
    outside the target's area of use stop. A file with no usable CRS and no `--source-crs` stops (it cannot
    be reprojected). With `--source-crs local` the target is not applied. `--target-crs local` stops.
  - Both together: relabel first, then reproject into the target if it differs. The points read must
    fit both the source's and the target's area of use.
  - A target with a height system needs the file's own height system (or one given with
    `--source-crs`); a 3D projected target stops. A depth axis is never relabelled as a height.
  - A file CRS dropped as implausible (stale horizontal label) keeps its height system as evidence for a
    `--source-crs` relabel. `--source-crs local` also ignores broken CRS records and the target.
  - Collection: with `--target-crs` every tile must already be in that CRS (run the single-file step with
    `--target-crs` first); the collection step does not reproject.
  - With neither flag, single-file outputs are the same as 1.3.0, except the hull and density of converted inputs (below).
- The collection gate now always compares height systems across georeferenced tiles. It rejects mixed
  datums or units, missing height systems on only some tiles, and depth axes. Without `--target-crs`,
  tiles can still share a height system in feet.
- `--source-crs` accepts CRSs of the EPSG database only (an EPSG code or an equivalent WKT) in metres, feet or
  degrees, or Earth-centred, with an EPSG height system (upward axis); custom projections, km, grads, depth axes
  and another height datum than the file's stop with the reason (Kilian, 12 Dec 2026). Earlier outputs stay
  until the new LAZ, hull and metadata are complete.

### Fixed
- Tiles whose WKT names a geoid grid (`EXTENSION["PROJ4_GRIDS",…]` in the `VERT_DATUM`) failed the collection
  gate with "do not share one height system" although their height systems were the same (dataset 3236). A given
  CRS with that same height system was refused for the same reason.
- User-defined GeoKeys with the Swiss oblique Mercator (LV95, LV03) are recognised when all parameters equal the
  EPSG definition. Such files became local, and `--source-crs EPSG:2056` was refused (dataset 6979).
- Converted input (Earth-centred, degrees, feet): the WGS 84 hull and the point density now come from the
  converted coordinates. An Earth-centred file's hull lay on the equator (dataset 3452); the density of degree
  input was 1e10-1e14 points/m2 and of US-feet input points/ft2 (false low-density warning).

## 1.3.0 (2026-12-10)

Rewritten in Python (the 1.2.1 R code stays in `src/`, its image in `Dockerfile.r-1.2.1`).

### Fixed
- A `--source-crs` with only a horizontal CRS kept nothing of the file's height system; the file's vertical
  CRS now stays (e.g. `--source-crs 25832` on an ETRS89 / UTM 32N + DHHN2016 file gives the same compound).
  A compound `--source-crs` (e.g. `EPSG:25832+5783`) still replaces it.
- A CRS that puts the data at sea stops the run, whether given with `--source-crs` or read from the file
  (0.05 degree coastal buffer). A file CRS that is also outside its area of use still falls back to local,
  so local scans with a stale UTM tag keep working.
- Header bounds written as zeros were taken for longitude/latitude; a `--source-crs` the points cannot be in
  (checked on the points, not the header) now stops the run instead of turning the data local in silence.
- The land check never failed: `length(st_within())` counts query points, not matches. The new plausibility test uses real point-in-polygon checks.
- Flags of the first points could be random (rlas `std::vector<bool>` bug); flags are now copied exactly.
- Extended scan angles changed by ±0.006° on write; they are now copied exactly.
- Unsigned 32-bit extra bytes of 2³¹ or more were written as 0; extra bytes now keep their type and value.
- The 0,0,0 shift for clouds without a CRS wrapped coordinates by 2³² × scale and wrote a fake EPSG:4978. Coordinates are now kept and LOCAL_CS is written (3DT-663, 3DT-1293, 3DT-1262).
- 1.2.1 crashed on:
  - point formats 4, 5, 9 and 10 (now written as 6/7/8 without waveform packets);
  - scale factors outside {1, 0.5, 0.25}·10⁻ᵏ;
  - a geographic CRS over projected coordinates;
  - one-point tiles in collections.
- A coastal plot just beyond the Natural Earth coastline (mangroves, tidal flats) lost its valid
  file CRS as "at sea"; the land test now allows 0.05 degrees, the same as the upload check.
- The collection step dropped a CRS the single-file step had accepted or been given with
  `--source-crs`; files written by 1.3.0 now only lose their CRS on hard reasons.
- Longitude/latitude values without a CRS (in range, under a degree across, scale 1e-5 or finer)
  were written as metres in a LOCAL_CS; the run now stops and asks for `--source-crs EPSG:4326`
  or `local`, like Earth-centred coordinates do.
- The collection step counted identical or nested tiles as "no overlap" (`shapely.overlaps` is False
  for them); it now uses `intersects`, and a tile chosen twice under two names gets a gate warning.
- A height system was lost when coordinates were converted to UTM (degrees or feet with a compound
  CRS); the output is now the UTM zone + that vertical CRS, in metres (a vertical CRS in feet becomes
  the same datum in metres and Z is scaled by its own unit, not the horizontal one). Earth-centred and
  3D geographic inputs keep ellipsoidal heights, and the conversion note says so.
- A plain LAS file that kept a LASzip record from an earlier decompression was read as LAZ and
  rejected; the record now counts only when the file is too small to hold the points uncompressed.
- Two extra-bytes fields with one name produced an output that laspy and PDAL cannot read; the
  repeat is now numbered (`deviation_2`) and the metadata notes it.
- `crs_epsg_values` turned into strings when one file had no CRS; it is now integers with `null` for none.
- Statistics (median, q05, q95, distinct) stopped at 50 million distinct values per attribute, and a file
  with several such attributes needed far more memory than the grant (60 M points with distinct X, Y, Z
  and GPS time: 13.6 GB at an 8 GB grant). Statistics are now exact at any size: past a limit set from
  the memory grant, the sorted counting tables move to scratch disk (`TMPDIR`) and are merged in bounded
  blocks at the end, read in plain blocks (same file: 3.6 GB peak, 5.3 GB scratch, removed afterwards;
  1.06 B-point ALS at 8 GB: 3.5 GB peak, 20.5 GB scratch, GPS time with 666 M distinct values exact).
- A vertical CRS given only in the GeoKeys (VerticalCSType 4096) was dropped; it is now kept as a compound
  CRS (case F5).
- A CRS named only in the GeoTIFF citation text, without a key pointing to it, or as an
  "EPSG:nnnn" code, was missed; the whole GeoAsciiParams text is now read last. This also places
  incomplete user-defined projections whose text names the zone (the 1214 pattern) correctly.
- GeoKeys that name another CRS than the WKT record were dropped silently; the conflict is now recorded in
  `crs.repairs`, and the WKT is still used unless `--source-crs` says otherwise (cases H1, H2, I3).

### Added
- The convex hull of local data, in local coordinates (`NAME_convex_hull_local.GeoJSON`); it was not written before.
- Input rejection with one clear sentence and no output (3DT-2048, 3DT-2585).
- CRS reader:
  - reads WKT records with the bit unset, WKT in EVLRs, GeoKeys next to an empty WKT, user-defined GeoKeys and GeoTIFF citations;
  - repairs TOWGS84, the "Meter" angle unit and compound CRSs;
  - identifies EPSG codes (3DT-2668, 3DT-1946, 3DT-1297, 3DT-2612).
- CRS plausibility test: area of use, land, units.
- `--source-crs <EPSG|WKT|local>` (3DT-2611, 3DT-3544). It is set by a person (the uploader, or the team from a documented source), so it always overrides the file's CRS. The run stops only when the coordinates cannot be in that CRS (wrong units, not transformable, outside its area of use); at sea or a wide span only logs a warning. What happened to it is written to the log, not to the metadata JSON.
- Conversion of geographic, Earth-centred and feet coordinates to UTM, and a stop for Earth-centred coordinates without a CRS (3DT-2288, 3DT-1563).
- LAS 1.4 writer:
  - PF 6/7/8, one WKT record;
  - array extra bytes split, undocumented bytes dropped and listed;
  - return numbers clamped, GPS bit set from the values;
  - read-back verification (3DT-2840, 3DT-1972).
- Exact median, q05, q95 and distinct at any point count, per file and per collection (3DT-2438, 3DT-1962).
- Collection gate on the standardized outputs: PROJ CRS equality, local/georeferenced mix, distant tiles (3DT-2273, 3DT-1737).
- Metadata `crs`, `repairs` and `conversion`. The tool version, resources and per-step timings (wall time, busy cores, peak RSS) go to the log; Galaxy records the version.
- Resources from `GALAXY_SLOTS`/`GALAXY_MEMORY_MB`, streaming in chunks; memory stays flat with file size.

### Changed
- The output is always LAS 1.4 (PF 6/7/8). The `after_standardization` statistics describe the written file.
- In the `crs` text fields, `input` names the identified EPSG code.
- `--removeable_attributes` is gone; every attribute is kept.

## 1.2.1

- R implementation (lidR 4.3.2, rlas 1.9.5). See `compare/REPORT.md` for its exact behaviour, reproduced by the faithful Python port on the branch `port-python-1.2.1`.
