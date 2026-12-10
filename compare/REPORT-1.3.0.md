# Standardization 1.3.0 vs 1.2.1 — report

16 Nov 2026 · branch `std-1.3.0` (local, on top of the faithful port `port-python-1.2.1`).

## Result

- All 10 fixes are in, one commit each, each with pytest tests (77 tests in `tests/`, all pass) and a corpus rerun against the faithful 1.2.1 port.
- **Final corpus comparison:** 74 cases, 5 399 changed outputs, **0 unexplained**. Every change carries the fix that causes it (`compare/changes/final-1.3.0-vs-1.2.1.md`; per-fix lists in `compare/changes/fixNN-*.md`).
- **Real data:**
  - SYSSIFOSS LAS 1.2 PF1 ULS files (ULS-on 2019-09-12, ULS-off 2019-12-04) now come out with EPSG:25832 and unchanged coordinates. 1.2.1 shifted them to 0,0,0 with a fake EPSG:4978.
  - The SYSSIFOSS TLS file with TOWGS84 comes out with EPSG:25832 (repair recorded).
  - The 1.06 B-point ALS file that 1.2.1 cannot load in 120 GB runs in 10 min, also with an 8 GB grant.
- **Speed:** 5.3–7.4× faster than 1.2.1 at `--cpus 10`. It is slower than the faithful port because 1.3.0 reads the written file back for verification and keeps exact counting tables.
- **Package B originals:** not tested yet; the read-only download was refused by the permission layer on geos (see "Not tested").

## Commits (`port-python-1.2.1..std-1.3.0`)

```
7ddaff5 Collection: decode ahead and compute per-column statistics in parallel
189927b Metadata: list-valued 1.3.0 keys stay arrays with one element (crs.repairs, repairs, gate lists)
d1d7ea6 Write the LAZ under a temporary name, rename after the read-back check
6660609 1.3.0 docs: README rewrite, CHANGELOG, docs/decision-tree.md; Dockerfile builds 1.3.0 (R 1.2.1 in Dockerfile.r-1.2.1)
2c6c598 Fix 10: metadata blocks (crs, repairs, conversion, tool_version, steps)
9952e11 Fix 9 (3DT-2273, 3DT-1737): collection gate
03b184b Fix 8 (3DT-2438, 3DT-1962): exact statistics at any point count
1e6e6c3 Fix 7 (3DT-2840, 3DT-1972): LAS 1.4 writer with exact values and read-back check
3cb6121 Fix 6 (3DT-2288, 3DT-1563): convert geographic, Earth-centred and feet coordinates to UTM
e3252ee Fix 5 (3DT-663, 3DT-1293, 3DT-1262): no usable CRS -> keep coordinates, write LOCAL_CS
f1525d7 Fix 4 (3DT-2611): --source-crs and --source-crs-origin
387e401 Fix 3: plausibility test of a CRS, real land check
bf0b2b4 Fix 2 (3DT-2668, 3DT-1946, 3DT-1297, 3DT-2612): CRS reader
038fccb Examples of the 1.2.1 bugs for Linear issues
11d1298 Fix 1 (3DT-2048, 3DT-2585): reject unusable input with one sentence, read odd scale factors
```

## Corpus

- The faithful-port corpus: 32 synthetic files, 6 galaxytools micro files, `--removeable_attributes` cases, 6 synthetic collections, and the SYSSIFOSS BR01 files of 39 M, 52 M and 62 M points plus their collection.
- 19 synthetic replicas of real-world cases (`compare/make_synthetic_130.py`):
  - the WSL tile (LAS 1.4 PF7, WKT bit unset, COMPD_CS + DHHN2016);
  - 1368 (LAS 1.2, WKT + GeoKeys 32767);
  - empty WKT + GeoKeys 28356;
  - RIEGL user-defined GeoKeys (UTM 17N parameters + citation);
  - RIEGL "Meter" angle unit (32630);
  - ECEF with EPSG:4978 and ECEF without a CRS;
  - DJI WGS 84 degrees with scale 1e-8;
  - ETRS89 degrees;
  - US-feet CRS (2272);
  - the 1939 pattern (25832 over local coordinates);
  - odd scales;
  - 8 reject cases.
- 5 `--source-crs` cases.
- 2 collections of standardized outputs, for the gate.

## Real-world patterns: what 1.3.0 does

| case | exit | crs source | EPSG | conversion | first recorded CRS note / stop message |
|---|---|---|---|---|---|
| s_wsl_pf7_bit_unset_compd | 0 | file_wkt | 25832 | – | The WKT record was used although the global-encoding WKT bit is not set. |
| s_p1368_las12_wkt_geokeys32767 | 0 | file_wkt | 31983 | – | The WKT record was used although the global-encoding WKT bit is not set. |
| s_wkt_bit_empty_wkt | 0 | file_geokeys | 28356 | – | The WKT bit is set but the WKT record is empty or missing; used the GeoKeys. |
| s_riegl_userdefined_utm17n | 0 | file_geokeys | 32617 | – | Rebuilt the user-defined GeoKeys projection from its parameters. |
| s_riegl_meter_angle_32630 | 0 | file_wkt | 32630 | – | The WKT gives the geographic angle unit as "Meter"; used the WKT's own AUTHORITY code EPSG:32630. |
| s_towgs84_wkt | 0 | file_wkt | 25832 | – | Dropped the datum shift (TOWGS84 / BoundCRS) and used its source CRS. |
| s_ecef_4978 | 0 | file_wkt | 32632 | EPSG:32632 | Converted Earth-centred coordinates from WGS 84 to WGS 84 / UTM zone 32N (EPSG:32632) with PROJ (Conversion from WGS 84 (geocentric) to WGS 84 (geog2D) + UTM zone 32N); s |
| s_ecef_nocrs | 1 | – | – | – | Error: The coordinates look Earth-centred (ECEF) but nothing names their CRS; give it with --source-crs, for example EPSG:4978. |
| s_srccrs_wsl_missing | 0 | source_crs_detected | 32632 | EPSG:32632 | Used the detected source CRS WGS 84; the file names no usable CRS. |
| s_dji_degrees_1e-8 | 0 | file_geokeys | 32632 | EPSG:32632 | Converted geographic degrees from WGS 84 to WGS 84 / UTM zone 32N (EPSG:32632) with PROJ (axis order change (2D) + UTM zone 32N); scale 0.001 m. |
| s_etrs89_degrees_4258 | 0 | file_wkt | 25832 | EPSG:25832 | Converted geographic degrees from ETRS89 to ETRS89 / UTM zone 32N (EPSG:25832) with PROJ (axis order change (2D) + UTM zone 32N); scale 0.001 m. |
| s_feet_2272 | 0 | file_geokeys | 26918 | EPSG:26918 | Converted projected coordinates in US survey foot from NAD83 / Pennsylvania South (ftUS) to NAD83 / UTM zone 18N (EPSG:26918) with PROJ (Inverse of SPCS83 Pennsylvania So |
| s_p1939_25832_on_local | 0 | local | – | – | File CRS not usable: The data (centre 4.5114, 0.0002) lie outside the area of use of ETRS89 / UTM zone 32N (Europe between 6°E and 12°E). |
| s_ocean_32631 | 0 | local | – | – | File CRS not usable: Neither the centre (3.3064, 54.1478) nor a corner of the data lies on land. |
| s_geokey_2048_only | 0 | local | – | – | File CRS not usable: The coordinates (413000.001 … 413030.000, 5318000.000 … 5318029.999) are not longitudes/latitudes, but WGS 84 is geographic. |
| s_epsg4326_utm_coords | 0 | local | – | – | File CRS not usable: The coordinates (413000.000 … 413029.999, 5318000.001 … 5318030.000) are not longitudes/latitudes, but WGS 84 is geographic. |
| s_local_nocrs | 0 | local | – | – | No usable CRS: coordinates kept unchanged and marked as local (LOCAL_CS, metres). |
| m_mikro_invalid_crs | 0 | local | – | – | File CRS not usable: The header bounds cannot be transformed from bad to WGS 84 (Error creating Transformer from CRS.). |
| s_scale_0002 | 0 | file_geokeys | 25832 | – |  |
| s_pf9_utm | 0 | file_wkt | 25832 | – |  |
| r_uls_on_39M_pf1 | 0 | file_wkt | 25832 | – | The WKT record was used although the global-encoding WKT bit is not set. |
| r_uls_off_52M_pf1 | 0 | file_wkt | 25832 | – | The WKT record was used although the global-encoding WKT bit is not set. |
| r_uls_off_62M_pf6 | 0 | file_wkt | 25832 | – |  |

`s_srccrs_wsl_missing` is the ECEF file without a CRS, run with `--source-crs 4978` (detected).

## Changes per fix (final comparison)

Columns: the fixes behind a change, and the cases with such a change. A change can carry several fixes. The full row-by-row list with old and new values is in `compare/changes/final-1.3.0-vs-1.2.1.md`.

| reason | cases |
|---|---|
| fix 1 | 10: s_reject_not_las, s_reject_offset_nan, s_reject_scale_nan, s_reject_scale_negative, s_reject_scale_zero, s_reject_truncated, s_reject_version_15, s_reject_zero_points, s_scale_0002, s_scale_0003_nondecimal |
| fix 1 + fix 2 | 1: s_dji_degrees_1e-8 |
| fix 1 + fix 2 + fix 7 | 1: s_dji_degrees_1e-8 |
| fix 1 + fix 7 | 2: s_scale_0002, s_scale_0003_nondecimal |
| fix 2 | 11: c_br01_uls, c_std_br01, r_uls_off_52M_pf1, r_uls_on_39M_pf1, s_epsg4326_utm_coords, s_p1368_las12_wkt_geokeys32767, s_riegl_meter_angle_32630, s_riegl_userdefined_utm17n, s_userdefined_32767_wrap, s_wkt_bit_empty_wkt, s_wsl_pf7_bit_unset_compd |
| fix 2 + fix 10 | 23: c_br01_uls, c_std_br01, c_tiles_disjoint, m_micro, m_mikro, m_mikro2, r_uls_off_52M_pf1, r_uls_off_62M_pf6, r_uls_on_39M_pf1, s_eb_all_types, s_lv95_2056, s_p1368_las12_wkt_geokeys32767, s_pf6_utm, s_pf7_utm, s_pf8_utm, s_riegl_meter_angle_32630, s_riegl_userdefined_utm17n, s_sydney_28356, s_towgs84_wkt, s_userdefined_32767_wrap, s_wkt_bit_empty_wkt, s_wkt_in_evlr, s_wsl_pf7_bit_unset_compd |
| fix 2 + fix 3 + fix 5 | 1: s_epsg4326_utm_coords |
| fix 2 + fix 3 + fix 5 + fix 10 | 7: m_mikro2_no_crs, m_mikro_invalid_crs, m_mikro_no_crs, s_geokey_2048_only, s_local_nocrs, s_ocean_32631, s_p1939_25832_on_local |
| fix 2 + fix 3 + fix 5 + fix 7 | 2: s_epsg4326_utm_coords, s_geokey_2048_only |
| fix 2 + fix 6 + fix 10 | 4: s_ecef_4978, s_etrs89_degrees_4258, s_feet_2272, s_geographic_4326 |
| fix 2 + fix 7 | 9: r_uls_off_52M_pf1, r_uls_on_39M_pf1, s_p1368_las12_wkt_geokeys32767, s_riegl_meter_angle_32630, s_riegl_userdefined_utm17n, s_towgs84_wkt, s_userdefined_32767_wrap, s_wkt_bit_empty_wkt, s_wsl_pf7_bit_unset_compd |
| fix 2 + fix 7 + fix 8 | 8: r_uls_off_52M_pf1, r_uls_on_39M_pf1, s_p1368_las12_wkt_geokeys32767, s_riegl_meter_angle_32630, s_riegl_userdefined_utm17n, s_userdefined_32767_wrap, s_wkt_bit_empty_wkt, s_wsl_pf7_bit_unset_compd |
| fix 2 + fix 7 + fix 8 + fix 9 | 1: c_br01_uls |
| fix 2 + fix 8 | 3: c_br01_uls, r_uls_off_52M_pf1, r_uls_on_39M_pf1 |
| fix 2 + fix 8 + fix 10 | 1: c_br01_uls |
| fix 2 + fix 9 | 3: c_br01_uls, c_micro, c_std_mixed |
| fix 2 + fix 9 + fix 10 | 2: c_micro, c_std_mixed |
| fix 3 + fix 5 | 2: s_ocean_32631, s_p1939_25832_on_local |
| fix 3 + fix 5 + fix 7 | 7: m_mikro2_no_crs, m_mikro_invalid_crs, m_mikro_no_crs, s_geokey_2048_only, s_local_nocrs, s_ocean_32631, s_p1939_25832_on_local |
| fix 3 + fix 5 + fix 7 + fix 8 | 7: m_mikro2_no_crs, m_mikro_invalid_crs, m_mikro_no_crs, s_geokey_2048_only, s_local_nocrs, s_ocean_32631, s_p1939_25832_on_local |
| fix 4 | 5: s_srccrs_detected_fills, s_srccrs_detected_ignored, s_srccrs_implausible, s_srccrs_uploader_override, s_srccrs_wsl_missing |
| fix 6 | 1: s_ecef_nocrs |
| fix 6 + fix 7 | 4: s_ecef_4978, s_etrs89_degrees_4258, s_feet_2272, s_geographic_4326 |
| fix 6 + fix 7 + fix 8 | 4: s_ecef_4978, s_etrs89_degrees_4258, s_feet_2272, s_geographic_4326 |
| fix 7 | 29: m_micro, m_mikro, m_mikro2, r_uls_off_62M_pf6, s_bbox_wrong, s_big_12M, s_dhdn_31467, s_eb_all_types, s_eb_pf3, s_grid_collinear, s_intensity_overflow, s_lv95_2056, s_pf0_utm, s_pf10_utm, s_pf1_utm, s_pf2_utm, s_pf3_remove_attrs, s_pf3_utm, s_pf3_v14, s_pf4_utm, s_pf5_utm, s_pf6_utm, s_pf7_utm, s_pf8_utm, s_pf9_utm, s_sydney_28356, s_towgs84_wkt, s_vlrs_misc, s_wkt_in_evlr |
| fix 7 + fix 8 | 25: m_micro, m_mikro, m_mikro2, r_uls_off_62M_pf6, s_bbox_wrong, s_big_12M, s_dhdn_31467, s_eb_all_types, s_eb_pf3, s_grid_collinear, s_intensity_overflow, s_lv95_2056, s_pf0_utm, s_pf1_utm, s_pf2_utm, s_pf3_remove_attrs, s_pf3_utm, s_pf3_v14, s_pf6_utm, s_pf7_utm, s_pf8_utm, s_sydney_28356, s_towgs84_wkt, s_vlrs_misc, s_wkt_in_evlr |
| fix 7 + fix 8 + fix 9 | 7: c_micro, c_std_br01, c_std_mixed, c_tiles_disjoint, c_tiles_local, c_tiles_overlap, c_tiles_overlap_approx |
| fix 8 | 3: c_std_br01, r_uls_off_62M_pf6, s_big_12M |
| fix 8 + fix 9 + fix 10 | 1: c_micro |
| fix 9 | 2: c_micro, c_std_mixed |

## Speed and memory

- **Setup:** Docker, `--cpus 10`, the same `--memory` for all tools, `GALAXY_SLOTS=10`, `GALAXY_MEMORY_MB` = the memory limit, page cache warmed.
- **Wall:** tool run time inside the container.
- **Busy cores:** cgroup CPU time / wall time.
- **Peak RSS:** maximum RSS of the tool process.
- **The 1.2.1 numbers** are the ones of the 1.2.1 comparison (`compare/REPORT.md`). The 62 M row is the solo re-run.

| input | --memory | 1.2.1 (R) wall / peak RSS | faithful port wall / peak RSS | 1.3.0 wall / busy cores / peak RSS | 1.3.0 at 8 GB: wall / peak RSS | 1.3.0 vs 1.2.1 |
|---|---|---|---|---|---|---|
| 62.5 M points, PF6 (SYSSIFOSS ULS-off BR01) | 48g | 204 s / 15.0 GB | 15 s / 5.4 GB | 35 s / 7.0 / 6.7 GB | – | 5.9× faster |
| 349.9 M points, PF6 TLS (SYSSIFOSS TLS-on BR01) | 110g | 1178 s / 84.7 GB | 119 s / 7.9 GB | 224 s / 6.4 / 7.7 GB | 246 s / 5.1 GB | 5.3× faster |
| 1 060.9 M points, PF7 ALS (JAR_2025_p02) | 120g | out of memory after 1399 s | 237 s / 6.6 GB | 542 s / 7.0 / 7.1 GB | 648 s / 5.4 GB | 1.2.1 fails |
| collection 406, 5 files, 1.39 B points | 110g | 1526 s / 57.9 GB | 280 s / 2.0 GB | 207 s / 6.9 / 8.1 GB | – | 7.4× faster |

- **Where the time goes** (350 M points, 110 GB grant, before 6141338; `steps` in the metadata):

  | step | time |
  |---|---|
  | read, statistics and hull | 73 s |
  | write LAS 1.4 | 61 s |
  | read-back check with statistics of the written file | 72 s |

- **Memory** (numbers after commit 6141338): chunks take about one eighth of the grant, at most 4 M points. The read-back pass uses half-size chunks with one chunk of read-ahead per stream. The counting tables for exact medians add to that, up to about 5·10⁷ distinct values per attribute. Peak RSS is 6.7–8.1 GB with large grants, and 5.1–5.4 GB with an 8 GB grant for 350 M and 1.06 B points.
- **Exact statistics limit:** on the 1.06 B-point file `gpstime` has more distinct values than that cap, so its median/q05/q95/distinct are `null` and `statistics_method` says so. X, Y, Z and all other attributes are exact.

## Additional fix found on the way

The Galaxy wrapper writes the output under the input's name (`./input.laz`), and the input may be a symlink to a read-only dataset. A streaming tool that writes in place destroys its own input; 1.2.1 escaped this only because R loads the whole file first.

- Both branches now write to a temporary name and rename at the end: `std-1.3.0` after the read-back check, `port-python-1.2.1` as commit f51e39f.
- `tests/test_galaxy_naming.py` covers it.

## Galaxy wrapper draft (local)

- Location: `/mnt/ssds/kg281/std130-port/galaxytools`, branch `standardization-1.3.0`, commit 4d7e3d2, `tools/3dtrees_standardization/standard.xml` version 1.3.0.
- What changed:
  - `python -m pc_standard`;
  - a "Source CRS" section (`--source-crs`, `--source-crs-origin`);
  - an empty FeatureCollection when no hull is written;
  - tests for an EPSG kept, LOCAL_CS, an uploader override, an implausible source CRS failing, and the gate passing and failing.
- Checking: planemo was not run (no Galaxy on this machine). The six test scenarios were run as Galaxy would run the command, in the 1.3.0 image, and gave the expected outputs, exit codes and messages.

## Not tested / open

- **Package B originals** (51 datasets): the read-only S3 download was refused by the permission layer. Prepared: `packageB_plan.tsv` (58 files, 86.8 GB) and `download_packageB.sh` in the work folder.
- **Deleting the old `cmp/` folder** (4 empty root-owned dirs) with a root container was refused the same way.
- **planemo / Galaxy** test run of the wrapper.
- **Multi-tile lon/lat collections:** the s2 buffer/centroid approximations are inherited from the port. The gate measures lon/lat distances in UTM.
- **Readable real waveform files** (PF 4/5/9/10 with real waveforms): only synthetic files were tested; waveform packets are dropped.
- **Distinct-value cap:** attributes with more than 5·10⁷ distinct values have no exact median/quantiles/distinct.
