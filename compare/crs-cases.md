# CRS record cases: 1.2.1 vs 1.3.0 vs SmartTile 2.4.3

19 Nov 2026, geos, for 3DT-3011. Table: `crs-cases.tsv`. Runs: `/mnt/ssds/kg281/runs/2026-11-19_std130_crs-cases` (scripts copied to `compare/crs_cases_run/`).

## Inputs

- A–I3 are Janusch's SmartTile CRS-check files, reused as they are (`runs/2026-11-17_smarttile_2.4.3/janusch/raw`, LAS 1.2 PF1, 300k points, UTM 32N).
- R0–R2 are new and built by `tests/crs_cases.py` with 300k points.
- The real-data patterns map to cases like this:
  - SYSSIFOSS 4630/4641/4646/4649/4652/4656/4665 (3-axis PROJCS WKT): **D** (with GeoKeys 25832) and **E** (WKT only).
  - 4697/4698 (LAS 1.2, GeoKeys 3072=25832 + 4096=7837, COMPD_CS WKT VLR, global encoding 1, scale 1e-4): **F1** (plain WKT), **G1** (TOWGS84), **G3** (geoid grid EXTENSION).
  - 3950 (3D WKT, UTM 32N + ellipsoidal height, plus 2D GeoKeys): **I2**.
  - 4597 Rio Tambor:
    - **R0** is the upload: LAS 1.2, WKT bit set, no WKT record, GeoKeys 32616, UTM 16N coordinates.
    - **R1** is what 1.2.1 wrote: points at 0,0,0, EPSG:4978 WKT plus the 32616 GeoKeys.
    - **R2** is the same 1.2.1 output with the 32616 GeoKeys only.
- The tests (`tests/test_crs_cases.py`) build the same cases with 2,000 points.

## Results

- **1.2.1** stops on none of the cases, but writes a wrong file in three:
  - R0 (the real 4597 upload) comes out shifted to 0,0,0 with an EPSG:4978 WKT next to the 32616 GeoKeys. This is the broken 4597 file.
  - I1 (3D WKT, no GeoKeys) also comes out shifted with GeoKey 4978.
  - B and E keep a WKT-only LAS 1.2. SmartTile 2.4.3 then writes a COPC without a CRS. Janusch's REPORT.md has the failures: "source CRS missing in output" for B and E. G1 and G3 raw (and therefore the 1.2.1 copies, which keep both records unchanged) fail with the compound false mismatch.
- **1.3.0** writes LAS 1.4 PF6 with exactly one WKT record and no GeoKeys for all 21 cases. No case is shifted:
  - The SYSSIFOSS 3-axis WKT (D, E) is identified as EPSG:25832.
  - 4697/4698 (F1, G1, G3) come out as ETRS89 / UTM 32N + DHHN2016. The unset WKT bit is recorded as a repair.
  - 3950 (I2) is identified as EPSG:32632.
  - The 4597 upload (R0) keeps EPSG:32616 at its real coordinates: "WKT bit set but the WKT record is empty; used the GeoKeys".
  - The 1.2.1 output of 4597 (R1) is rejected as Earth-centred and marked LOCAL_CS.
- **SmartTile 2.4.3 as released** (ghcr image, tile 1 cm COPC + 10 cm LAZ, full-resolution merged COPC with OriginalPointIndex) passes both steps on all 21 1.3.0 outputs.

## Gaps in 1.3.0 (xfail tests, not fixed)

1. **F5:** GeoKeys only, 3072=25832 + 4096=7837. The vertical key is dropped, so the output is 25832 without DHHN2016.
2. **H1, H2, I3:** the GeoKeys disagree with the WKT (another vertical datum or another UTM zone). 1.3.0 uses the WKT and drops the GeoKeys without a repair note. It should at least record the conflict.
3. **R2:** the 1.2.1 output with the 32616 GeoKeys only. 0–60 m in UTM 16N lies on Isabela (Galápagos), so the area-of-use check (+2°) and the land check pass, and the shifted points are kept as EPSG:32616. Points at a projection's false origin should count as not georeferenced.
4. Not a test, a note: G1, G3, H1 and H2 keep the input's TOWGS84 / geoid-grid parts in the output WKT. SmartTile 2.4.3 accepts this for LAS 1.4, but the output then has no plain EPSG identification (the table shows "None").

## Tests

`tests/test_crs_cases.py`: 22 pass, 5 xfail (the gaps above). Whole suite: 100 passed, 5 xfailed.
