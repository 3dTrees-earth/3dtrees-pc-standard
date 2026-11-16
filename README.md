# 3DTrees LAS/LAZ Validation and Standardization Tool

This repository provides a command‑line tool (with a Docker image) to:

- **Validate and standardize single LAS/LAZ point clouds**, and  
- **Check consistency and basic quality of LAS/LAZ collections** (tile sets),

with a focus on LiDAR / TLS datasets for tree and forest applications.

The core logic is written in R version 4.5 using [`lidR`](https://github.com/r-lidar/lidR),  [`sf`](https://r-spatial.github.io/sf/), and [`jsonlite`](https://github.com/jeroen/jsonlite).  
A ready‑to‑use Docker image is defined in the `Dockerfile`.

---

## Features

### Single‑file mode (`--method single_file`)

For a single LAS/LAZ file, the tool:

- Loads the file via `lidR::readLAS()`
- Runs `lidR::las_check()` and logs errors, warnings, and messages
- Fixes some header issues:
  - If points lie outside the header bounding box, `las_update()` is applied
- Checks basic geometry / plausibility:
  - Reports extent in X, Y, and Z
  - Warns if Z range is implausible (`< -100` or `> 5500`)
- Computes point density:
  - Via a convex hull of XY coordinates
  - Warns if density is ≤ `--min-density` (points / m²)
- Checks and fixes attributes:
  - Computes per‑column statistics (`attribute_stats()`):  
    counts, NA counts, distinct values, min / max / mean / median / SD, sums, etc.
  - Validates LAS “Extra Bytes” definitions against actual R data types and hot‑fixes mismatches in the header
  - Optionally **removes attributes** by name (`--removeable_attributes`)
- Checks and handles CRS:
  - Verifies that a CRS is defined
  - Tries to transform a random sample to **EPSG:4978**
  - Builds a convex hull polygon, transforms it to **EPSG:4326**, and checks:
    - Longitude/latitude plausibility (inside world bounds)
    - Whether the bounding box centroid lies on land  
      (using `/src/geodata/ne_10m_land.shp` and `ne_10m_minor_islands.shp`)
  - If CRS is not transformable or implausible:
    - Logs an error
    - Re‑offsets X, Y, Z so the cloud starts at (0, 0, 0)
    - Assigns a **fake CRS EPSG:4978** (so that later processes still have a defined CRS)
- Harmonizes point data format:
  - If `Point Data Format ID > 7`, demotes it to **7**
  - If a `NIR` channel exists, moves it to an Extra Byte (`NIRe`) and drops the original `NIR` column
- Writes outputs:
  - A **standardized `.laz`** file
  - A **GeoJSON** convex hull in WGS84 (`*_convex_hull_wgs84.GeoJSON`) when CRS is usable
  - A **JSON log file** with LAS metadata pre‑ and post‑standardization

---

### Collection mode (`--method collection`)

For a directory containing multiple LAS/LAZ files, the tool:

1. **Scans the folder** for `*.las` and `*.laz` files.

2. For each file:
   - Reads the LAS/LAZ
   - Stores:
     - File ID and name
     - CRS (`sf::st_crs`)
     - Attribute names and R data types
     - A convex hull of XY coordinates (sampled if extremely large)
     - Number of points
     - Per‑attribute statistics via `attribute_stats()` (as above)

3. **Collection‑level checks**:

   - **CRS homogeneity**
     - Extracts CRS for each file and compares EPSG codes
     - Reports whether all tiles share the same CRS

   - **Attribute name homogeneity**
     - Checks if all tiles have the same set and order of columns
     - Computes:
       - All attribute names (union)
       - Common attribute names (intersection)
       - Non‑overlapping attribute names (present only in some tiles)

   - **Attribute content screening**
     - Identifies attributes that are:
       - **Only NA** in all tiles
       - **Always zero** (mean = 0 and SD = 0 in every tile where they are present)
     - Derives a set of **“removable” attributes**:  
       attributes that are either all‑NA or constant zero across the collection

   - **Attribute type homogeneity**
     - Compares R classes of attributes against the first tile
     - Reports whether types are consistent across the collection

   - **Tile geometry / tiling sanity checks**  
     (using convex hull polygons of each tile):
     - Builds per‑tile `sf` polygons from the convex hulls
     - Uses buffered geometry to:
       - Detect overlaps (using `st_overlaps` on slightly **shrunk** polygons)
       - Check whether tiles are (approximately) disjoint (using `st_disjoint` on slightly **expanded** polygons)

   - **Concave hull / coverage map**
     - Combines per‑tile polygons into a single `MULTIPOLYGON`
       using `polygons_to_multipolygon()`
     - If possible, transforms summary-facing tile hull coordinates and multipolygon WKT to **EPSG:4326**
     - If the collection CRS is not transformable to **EPSG:4326**, writes the source/local
       geometry and labels it with `multipolygon_crs`, `multipolygon_source`, and
       per-file `concave_hull_crs`

   - **Centroid**
     - Computes a WGS84 centroid from the transformed collection multipolygon
     - If optional `--approx-lon` and `--approx-lat` inputs are provided,
       uses them as the trusted centroid instead of the calculated one

   - **Global attribute statistics**
     - For each attribute that has **non‑NA and non‑constant** values across the collection:
       - Aggregates per‑tile statistics (`n`, sum, sum of squares)
       - Computes global mean, variance, and standard deviation  
         using `multi_tile_variance()`

4. **Writes one JSON summary** per collection:
   - `collection_summary.json` in `--output-dir`
   - Structure:
     - `collection`: collection‑level checks and stats
       - `n_tiles`, CRS homogeneity, example CRS, EPSG codes
       - Attribute name & type homogeneity
       - All / common / non‑overlapping attribute names
       - Lists of attributes that are only NA, only zeros, and suggested removable attributes
       - Tile overlap/disjoint flags
       - Global attribute statistics
       - Multipolygon WKT of the coverage, labelled with its CRS/source
       - WGS84 centroid with source (`geometry`, `approximate_input`, or
         `unavailable`)
     - `files`: per‑file entries
       - `crs` (as a simple list), attributes, attribute types
       - Per‑attribute stats, CRS-labelled convex hull coordinates, point counts, etc.

This mode does **not** modify data; it is purely for validation and summary.

---

## Python port (1.2.1, `pc_standard/`)

`pc_standard/` is a Python port of this tool **as released in 1.2.1** (f5c2f44).
It reproduces 1.2.1's behaviour, including its bugs, so that it can replace the R
implementation without changing any output.  Fixes belong to 1.3.0 and are not
part of this port.

```bash
# same options as src/run.R
python -m pc_standard --dataset-path ./input.laz --output-dir ./ --method single_file --min-density 10
python -m pc_standard --dataset-path ./tiles/ --output-dir ./ --method collection --approx-location "(7.85, 47.99)"
# Docker
docker build -f Dockerfile.python -t pc-standard-py .
```

Outputs are the same files as 1.2.1: `<name>.laz`, `<name>.json`, `<name>.log.jsonl`,
`<name>_convex_hull_wgs84.GeoJSON` (only when the CRS is usable) and `collection_summary.json`.

**How it stays identical**

| R / C behaviour | Port |
|---|---|
| `rlas::read.las` columns, R types and order | `lasio.column_layout` / `decode_points` (raw records decoded with numpy) |
| LASlib writer: copied header fields, kept VLRs (GeoKeys, GeoDoubles, GeoAscii, WKT, Extra Bytes, Text Area), LASzip 3.4r3 VLR, inventory bbox/counts | `lasio.LasWriter`, `rheader.RHeader.laslib_records`; LAZ bytes are identical in the corpus |
| quantisation `(I64)((x-offset)/scale ± 0.5)` stored in an I32 (wraps) | `lasio.quantize_coord` |
| extended scan angle `(I16)(ScanAngle / 0.006f)` (truncation) | `single.encode_points` |
| extra-bytes hot-fix (types 1/2 → 6, 7/8/scaled → 10), `NIRe` for PF > 7 | `single.run_single`, `rheader` |
| `sum()` of integers (exact, double above int32), of doubles (sequential x87 long double) | `stats.ColumnStats` |
| `median`/`uniqueN` only up to 1e7 points | `stats.EXACT_SUMMARY_LIMIT` |
| `jsonlite` number formatting (`digits = 4`, `modp_dtoa2`, `%.*g`) | `rjson.fmt_double` (20 000 random values identical) |
| `grDevices::chull` (Eddy's algorithm + angle re-ordering) | `rchull.r_chull`, exact hull streamed per chunk |
| CRS: GeoKey 3072 or WKT VLR/EVLR only; `sf::st_crs` input/WKT2 strings | `geo.las_crs`; PROJ data of the 1.2.1 image (PROJ 9.4.0, EPSG v11.004) |
| land check `length(st_within(...)) > 0` is always TRUE | reproduced (no-op) |

**Resources.** Cores come from `GALAXY_SLOTS` (default: the cgroup/affinity CPU count, never
`os.cpu_count()` of the node), memory from `GALAXY_MEMORY_MB`.  The file is streamed twice
(statistics + hull, then transform + write) in chunks sized from the memory grant;
LAZ is decoded and encoded with `lazrs` in parallel.  Memory does not grow with the file
except for the columns kept for the exact median/distinct counts up to 1e7 points.

**Known differences to 1.2.1** (details and evidence in `compare/REPORT.md`):

- Synthetic/Keypoint/Withheld/Overlap flags: rlas 1.9.5 fills the points before the
  first change of a flag from a dangling `std::vector<bool>` reference (undefined
  behaviour; two R runs on the same file disagree).  The port writes the true flags.
- Above 5e8 points R samples 5e8 points (unseeded) for the hull; the port uses all points.
- The EPSG:4978 transform test uses 100 points; R draws them at random (no effect on the result).
- `las_check()` diagnostics in the log are reproduced only in part (no duplicate-point,
  degenerated-ground, gpstime/return or normalisation checks).

**Result** (`compare/REPORT.md`): 57 cases (synthetic PF 0–10, every extra-bytes type, CRS edge
cases, SYSSIFOSS 39 M/62 M/350 M, collections up to 1.39 B points): metadata JSON and
`collection_summary.json` byte-identical everywhere, LAZ content identical (bytes identical except
for the rlas flag bug above and one LASzip-stream detail), no unexplained differences.
Speed at `--cpus 10`: 62.5 M points 204 s → 15 s, 350 M points 1 178 s → 119 s (85 GB → 8 GB peak),
1.06 B points: 1.2.1 out of memory at 120 GB, port 237 s (1.8 GB RSS with an 8 GB grant).

**Comparison.** `compare/compare.py` runs 1.2.1 (Docker) and the port on the same input
under the same `--cpus/--memory` and compares the LAZ (header, VLRs, every point record),
the metadata JSON / `collection_summary.json` key by key, the hull GeoJSON and the exit status.
`compare/make_synthetic.py` and `compare/make_tiles.py` build the synthetic corpus.

## Installation

### 1. Using Docker (recommended)

Build the image:

```bash
docker build -t 3dtrees-lidar .
