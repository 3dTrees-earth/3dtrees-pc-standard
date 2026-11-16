# Standardization 1.2.1: Python port vs R — comparison report

Date: 16 Nov 2026 · branch `port-python-1.2.1` (local) · reference image
`ghcr.io/3dtrees-earth/3dtrees-pc-standard:1.2.1` (f5c2f44; R 4.5.3, lidR 4.3.2,
rlas 1.9.5 + extra-bytes patch, sf 1.1.0, GDAL 3.8.4, GEOS 3.12.1, PROJ 9.4.0,
jsonlite 2.0.0) · port image `pc-standard-py:dev` built from `Dockerfile.python`
(Python 3.12, numpy 2.1.3, lazrs 0.7.0, pyproj 3.7.0 with the PROJ data of the
1.2.1 image, shapely 2.0.6, pyshp 2.3.1).

## Verdict

* On every input both tools accept, the port writes the **same files with the same
  content**: the metadata JSON and `collection_summary.json` are **byte-identical** in
  every case, the LAZ files are byte-identical (header, VLRs, point records and the
  LASzip stream) whenever the input has no Synthetic/Keypoint/Withheld/Overlap flag
  that changes value after the first point (one exception: the 350 M TLS file, where
  lazrs encodes the extra-bytes layer 113 bytes differently from LASzip — the decoded
  header, VLRs and all 349.9 M records are identical), and the hull GeoJSON has the
  same vertices in the same order (≤ 1e-15° apart, only the number formatting differs).
* Where 1.2.1 stops with an error, the port stops at the same step (exit status 1,
  no LAZ/JSON).
* **No unexplained differences remain.** The explained ones are listed below; the
  only data difference is caused by undefined behaviour in rlas 1.9.5 (two R runs
  on the same file disagree with each other there).
* **Speed** (`--cpus 10`, same memory limit): 62.5 M points 204 s → 15 s, 350 M points
  1 178 s → 119 s, 406 collection (1.39 B points) 1 526 s → 280 s; 1.2.1 cannot process
  the 1.06 B-point file within 120 GB, the port needs 237 s. Peak memory 85 GB → 8 GB
  (350 M); with an 8 GB grant the port stays at ≤ 2 GB RSS on all sizes.

## How the comparison works

`compare/compare.py run` runs 1.2.1 and the port in Docker, as uid kg281, with
`--rm`, the same `--cpus` and `--memory`, `GALAXY_SLOTS`/`GALAXY_MEMORY_MB` set
from them, the input mounted read-only and the page cache warmed with one read
of the input before each tool. Run time is measured inside the container
(Docker start-up excluded), CPU time from the container cgroup, memory as the
tool process' maximum RSS. It then compares:

| output | how |
|---|---|
| LAZ | decoded with laspy (independent of both writers): version, point format, record length, scales, offsets, bounds, legacy and 1.4 point counts, counts by return, global encoding, file source ID, GUID, system identifier, generating software, creation date, offset to point data, extra-bytes dimensions; every VLR and EVLR (user ID, record ID, reserved, description, payload) except the LASzip VLR; **every point record byte for byte** (so every stored X/Y/Z integer, attribute and extra byte), decoded per dimension when records differ; whole-file byte identity reported on top |
| `<name>.json`, `collection_summary.json` | parsed and compared key by key and in key order; exact for every value, relative tolerance 1e-12 for sums, means, variances and standard deviations (largest deviation reported: **0**, all are equal) |
| `<name>_convex_hull_wgs84.GeoJSON` | same vertex set within 1e-9°, vertex order reported, `type`/`name`/`crs` members |
| log | messages compared in order, except `las_check()` diagnostics (see E3) |
| exit status | both succeed or both fail; first line of the R error vs the port's |

`compare/make_synthetic.py` and `compare/make_tiles.py` generate the synthetic
inputs; `compare/make_report.py` builds the tables below from the results.

## Corpus

Only files already on geos were used; nothing was downloaded from production.

| group | cases | what they exercise |
|---|---|---|
| galaxytools test data (`tools/3dtrees_standardization/test-data`) | `micro_*`: micro.las, mikro.laz, mikro2.laz, mikro_no_crs.laz, mikro2_no_crs.laz, mikro_invalid_crs.laz | the Galaxy wrapper tests: WKT1 VLR, no CRS (fallback), an engineering CRS ("bad") |
| synthetic, `compare/make_synthetic.py` (50 000 points unless stated) | `synth_pf0_utm` … `synth_pf10_utm`, `synth_pf3_v14` | every point format 0–10 (LAS 1.2/1.3/1.4), all attributes random, legacy flags and extended flags/classes/channels/scan angles |
| | `synth_eb_all_types`, `synth_eb_pf3` | extra bytes of types 1–10, scaled/offset type 4, no_data on int32 and double, uint32 ≥ 2³¹, uint64 near 2⁶³; extra bytes on a legacy PF3 |
| | `synth_local_nocrs`, `synth_userdefined_32767_wrap`, `synth_geokey_2048_only`, `synth_wkt_bit_empty_wkt`, `synth_ocean_32631` | fallback path (no CRS, user-defined GeoKeys with GeoDoubles/GeoAscii, GeographicTypeGeoKey only, WKT bit with an empty WKT VLR next to valid GeoKeys — the CRS patterns of package B 1214/1368/1920), int32 wrap after the shift, a cloud at sea |
| | `synth_geographic_4326`, `synth_epsg4326_utm_coords` | degrees with scale 1e-7; EPSG:4326 declared on UTM coordinates |
| | `synth_dhdn_31467`, `synth_lv95_2056`, `synth_sydney_28356`, `synth_towgs84_wkt`, `synth_wkt_in_evlr` | grid-based datum shift (BETA2007), Swiss LV95, southern hemisphere, WKT1 with TOWGS84, WKT only in an EVLR |
| | `synth_bbox_wrong`, `synth_vlrs_misc`, `synth_scale_0002`, `synth_grid_collinear`, `synth_intensity_overflow` | header bbox not matching the points, Text Area + vendor + classification-lookup VLRs, a scale factor rlas rejects, collinear hull points and duplicates, integer sums beyond int32 |
| | `synth_pf3_remove_attrs`, `synth_eb_remove_eb` | `--removeable_attributes` on core attributes and on an extra-bytes attribute (R stops) |
| | `synth_big_12M` (12 M points) | above the 1e7 exact-summary limit (median/distinct `null`) |
| SYSSIFOSS, PANGAEA.942856 (`/mnt/data/3dtrees/PANGAEA.942856/extracted`) | `real_syssifoss_uls_on_39M_pf1` | ULS-on_BR01_2019-09-12: LAS 1.2 PF1, 39.4 M points, GeoKey 3072 = 32767 → fallback |
| | `real_syssifoss_uls_off_62M_pf6` | ULS-off_BR01_2020-03-27: LAS 1.4 PF6 with WKT, 62.5 M points |
| | `real_syssifoss_tls_350M_towgs84` | TLS-on_BR01_2019-07-03: LAS 1.4 PF6, 349.9 M points, WKT with TOWGS84, 3 extra bytes |
| large ALS | `real_jar_1060M_pf7` | JAR_2025_p02_80m_cross_32750 (Shaun Levick): LAS 1.4 PF7, 1.06 B points, HeightAboveGround extra byte |
| collections | `coll_micro`, `coll_tiles_overlap`, `coll_tiles_overlap_approx`, `coll_tiles_disjoint`, `coll_tiles_local`, `coll_tiles_local_lonlat` | `compare/make_tiles.py`: overlapping tiles with mixed-case `.las/.LAZ` names and one extra attribute, disjoint tiles with mixed point formats, CRS-less tiles, `--approx-location` and `--approx-lon/--approx-lat`; the micro folder with mixed CRS |
| | `coll_syssifoss_br01_uls` | the 3 SYSSIFOSS BR01 ULS files (154 M points; PF1 and PF6, user-defined GeoKeys and WKT) |
| | `coll_406_mathisle_5files` | dataset 406 inputs of the weekend run (Mathisle_12/15/16/17/20.laz, 1.39 B points) |

**Not available on geos:** the package-B originals named in the brief (223, 1214,
1920, 3248) were deleted after the 13 Nov audit; only header-only stand-ins remain,
which the brief excluded. Their CRS patterns are reproduced synthetically (rows above).

## Results per case

`R exit` / `port exit`: exit status. `LAZ bytes identical`: whole output file. `point records
differing`: records whose bytes differ (decoded per dimension in the difference list). `JSON
identical`: metadata JSON or `collection_summary.json`, byte for byte. `differences`: explained /
unexplained (see next section). Raw results: `result.json` per case in the work directory.

| case | method | R exit | port exit | LAZ bytes identical | point records differing | JSON identical | hull | differences (explained / unexplained) |
|---|---|---|---|---|---|---|---|---|
| coll_406_mathisle_5files | collection | 0 | 0 | – | – | yes | – | 0 / 0 |
| coll_micro | collection | 0 | 0 | – | – | yes | – | 0 / 0 |
| coll_syssifoss_br01_uls | collection | 0 | 0 | – | – | yes | – | 0 / 0 |
| coll_tiles_disjoint | collection | 0 | 0 | – | – | yes | – | 0 / 0 |
| coll_tiles_local | collection | 0 | 0 | – | – | yes | – | 0 / 0 |
| coll_tiles_local_lonlat | collection | 0 | 0 | – | – | yes | – | 0 / 0 |
| coll_tiles_overlap | collection | 0 | 0 | – | – | yes | – | 0 / 0 |
| coll_tiles_overlap_approx | collection | 0 | 0 | – | – | yes | – | 0 / 0 |
| micro_micro | single_file | 0 | 0 | yes | 0 / 397 | yes | 13 vertices, Δ ≤ 9e-16°, order same | 0 / 0 |
| micro_mikro | single_file | 0 | 0 | yes | 0 / 12917 | yes | 22 vertices, Δ ≤ 9e-16°, order same | 0 / 0 |
| micro_mikro2 | single_file | 0 | 0 | yes | 0 / 3261 | yes | 23 vertices, Δ ≤ 9e-16°, order same | 0 / 0 |
| micro_mikro2_no_crs | single_file | 0 | 0 | yes | 0 / 20 | yes | – | 0 / 0 |
| micro_mikro_invalid_crs | single_file | 0 | 0 | yes | 0 / 12917 | yes | – | 0 / 0 |
| micro_mikro_no_crs | single_file | 0 | 0 | yes | 0 / 20 | yes | – | 0 / 0 |
| real_jar_1060M_pf7 | single_file | 137 | 0 | – | – | – | – | 3 / 0 |
| real_syssifoss_tls_350M_towgs84 | single_file | 0 | 0 | no | 0 / 349902555 | yes | 16 vertices, Δ ≤ 0e+00°, order same | 0 / 0 |
| real_syssifoss_uls_off_62M_pf6 | single_file | 0 | 0 | yes | 0 / 62548947 | yes | 44 vertices, Δ ≤ 0e+00°, order same | 0 / 0 |
| real_syssifoss_uls_on_39M_pf1 | single_file | 0 | 0 | yes | 0 / 39420629 | yes | – | 0 / 0 |
| speed8g_1060M | single_file | 137 | 0 | – | – | – | – | 3 / 0 |
| speed8g_350M | single_file | 0 | 0 | no | 0 / 349902555 | yes | 16 vertices, Δ ≤ 0e+00°, order same | 0 / 0 |
| speed8g_62M | single_file | 0 | 0 | yes | 0 / 62548947 | yes | 44 vertices, Δ ≤ 0e+00°, order same | 0 / 0 |
| speed_62M_solo | single_file | 0 | 0 | yes | 0 / 62548947 | yes | 44 vertices, Δ ≤ 0e+00°, order same | 0 / 0 |
| synth_bbox_wrong | single_file | 0 | 0 | no | 126 / 50000 | yes | 29 vertices, Δ ≤ 9e-16°, order same | 1 / 0 |
| synth_big_12M | single_file | 0 | 0 | no | 84 / 12000000 | yes | 30 vertices, Δ ≤ 9e-16°, order same | 1 / 0 |
| synth_dhdn_31467 | single_file | 0 | 0 | yes | 0 / 50000 | yes | 28 vertices, Δ ≤ 9e-16°, order same | 0 / 0 |
| synth_eb_all_types | single_file | 0 | 0 | yes | 0 / 50000 | yes | 29 vertices, Δ ≤ 9e-16°, order same | 0 / 0 |
| synth_eb_pf3 | single_file | 0 | 0 | no | 28 / 50000 | yes | 24 vertices, Δ ≤ 9e-16°, order same | 1 / 0 |
| synth_eb_remove_eb | single_file | 1 | 1 | – | – | – | – | 0 / 0 |
| synth_epsg4326_utm_coords | single_file | 1 | 1 | – | – | – | – | 1 / 0 |
| synth_geographic_4326 | single_file | 0 | 0 | yes | 0 / 50000 | yes | 19 vertices, Δ ≤ 9e-16°, order same | 0 / 0 |
| synth_geokey_2048_only | single_file | 0 | 0 | no | 16 / 50000 | yes | – | 1 / 0 |
| synth_grid_collinear | single_file | 0 | 0 | no | 11 / 900 | yes | 4 vertices, Δ ≤ 9e-16°, order same | 1 / 0 |
| synth_intensity_overflow | single_file | 0 | 0 | yes | 0 / 50000 | yes | 30 vertices, Δ ≤ 9e-16°, order same | 0 / 0 |
| synth_local_nocrs | single_file | 0 | 0 | no | 87 / 50000 | yes | – | 1 / 0 |
| synth_lv95_2056 | single_file | 0 | 0 | yes | 0 / 50000 | yes | 32 vertices, Δ ≤ 0e+00°, order same | 0 / 0 |
| synth_ocean_32631 | single_file | 0 | 0 | no | 23 / 50000 | yes | 32 vertices, Δ ≤ 4e-16°, order same | 1 / 0 |
| synth_pf0_utm | single_file | 0 | 0 | no | 46 / 50000 | yes | 24 vertices, Δ ≤ 9e-16°, order same | 1 / 0 |
| synth_pf10_utm | single_file | 1 | 1 | – | – | – | – | 1 / 0 |
| synth_pf1_utm | single_file | 0 | 0 | yes | 0 / 50000 | yes | 25 vertices, Δ ≤ 9e-16°, order same | 0 / 0 |
| synth_pf2_utm | single_file | 0 | 0 | no | 106 / 50000 | yes | 26 vertices, Δ ≤ 9e-16°, order same | 1 / 0 |
| synth_pf3_remove_attrs | single_file | 0 | 0 | no | 2 / 50000 | yes | 32 vertices, Δ ≤ 9e-16°, order same | 1 / 0 |
| synth_pf3_utm | single_file | 0 | 0 | yes | 0 / 50000 | yes | 32 vertices, Δ ≤ 9e-16°, order same | 0 / 0 |
| synth_pf3_v14 | single_file | 0 | 0 | yes | 0 / 50000 | yes | 24 vertices, Δ ≤ 9e-16°, order same | 0 / 0 |
| synth_pf4_utm | single_file | 1 | 1 | – | – | – | – | 1 / 0 |
| synth_pf5_utm | single_file | 1 | 1 | – | – | – | – | 1 / 0 |
| synth_pf6_utm | single_file | 0 | 0 | yes | 0 / 50000 | yes | 28 vertices, Δ ≤ 9e-16°, order same | 0 / 0 |
| synth_pf7_utm | single_file | 0 | 0 | yes | 0 / 50000 | yes | 31 vertices, Δ ≤ 9e-16°, order same | 0 / 0 |
| synth_pf8_utm | single_file | 0 | 0 | no | 78 / 50000 | yes | 30 vertices, Δ ≤ 9e-16°, order same | 1 / 0 |
| synth_pf9_utm | single_file | 1 | 1 | – | – | – | – | 1 / 0 |
| synth_scale_0002 | single_file | 1 | 1 | – | – | – | – | 0 / 0 |
| synth_sydney_28356 | single_file | 0 | 0 | yes | 0 / 50000 | yes | 29 vertices, Δ ≤ 0e+00°, order same | 0 / 0 |
| synth_towgs84_wkt | single_file | 0 | 0 | yes | 0 / 50000 | yes | 31 vertices, Δ ≤ 9e-16°, order same | 0 / 0 |
| synth_userdefined_32767_wrap | single_file | 0 | 0 | no | 1 / 50000 | yes | – | 1 / 0 |
| synth_vlrs_misc | single_file | 0 | 0 | no | 131 / 50000 | yes | 30 vertices, Δ ≤ 9e-16°, order same | 1 / 0 |
| synth_wkt_bit_empty_wkt | single_file | 0 | 0 | no | 76 / 50000 | yes | – | 1 / 0 |
| synth_wkt_in_evlr | single_file | 0 | 0 | yes | 0 / 50000 | yes | 28 vertices, Δ ≤ 9e-16°, order same | 0 / 0 |

Notes: `synth_pf3_remove_attrs` runs with `--removeable_attributes Intensity UserData`;
`synth_eb_remove_eb` removes an extra-bytes attribute (both tools stop: "the header describes extra
bytes attributes that are not in the data"). `real_syssifoss_tls_350M_towgs84`: LAZ bytes differ only
inside the LASzip stream (113 bytes over 5.4 GB; the extra-bytes layer is encoded differently by
lazrs and LASzip 3.4r3) — every decoded record, the header and all VLRs are identical.
`real_jar_1060M_pf7`: 1.2.1 was killed by the 120 GB memory limit, so there is nothing to compare
against; the port's outputs at 8 GB and at 120 GB are byte-identical.

## Differences and their causes

### Expected (explained) differences

| id | where | what differs | cause | evidence |
|---|---|---|---|---|
| E1 | LAZ point records, only the Synthetic / Keypoint / Withheld / Overlap flags of points 1 … k−1, where k is the first point whose flag differs from point 0 | R writes one arbitrary value (often 1) for these points; the port writes the input flags | **Bug in rlas 1.9.5** (`RLASstreamer`, macro `SMART_POPULATOR_BOOL`): `auto fill_val = name[0]` on a `std::vector<bool>` is a proxy *reference*; `name.reserve()` reallocates and the proxy then reads freed memory. Undefined behaviour: the value depends on the allocator state | two R runs on `eb_pf3.las` disagree with each other on 21 Keypoint and 28 Withheld flags; `compare.py` checks that every difference lies in 1 … k−1 and that R holds one constant value there (`flag_ub_prefix_only`). All other bytes of these files are identical. |
| E2 | exit status, error text | both stop with exit 1 at the same step; the text after the R call differs | (a) s2's message names the crossing edges (`Loop 0 is not valid: Edge 1 crosses edge 3`), the port only knows that a latitude exceeds 90°; (b) the synthetic PF 5 LAZ (written by laspy) has a WAVEPACKET13 version LASlib refuses, so R already fails while reading; the port fails where R fails for readable waveform files (PF 4/9/10, `attribute_stats` on the waveform list column) | `synth_epsg4326_utm_coords`, `synth_pf5_utm` |
| E3 | `<name>.log.jsonl` | `las_check()` diagnostics are only partly reproduced (NA columns, unknown EPSG / unparsable WKT, points below 0, unpopulated attributes, flag counts, non-zero UserData, ground classification). Not reproduced: duplicated points, degenerated ground points, gpstime/ReturnNumber pulses, ReturnNumber/NumberOfReturns compliance, height normalisation. Time stamps, host name and PID differ by nature | these checks need sorting or rasterising the whole cloud and have no influence on any output except the log; `compare.py` excludes "… found in the LAS object" lines and compares every other message in order — **all identical** | all cases |
| E4 | GeoJSON number text | GDAL prints coordinates with up to 17 significant digits, the port with the shortest round-trip repr | formatting only; vertices and order are identical, Δ ≤ 1e-15° | all GeoJSON outputs |
| E5 | hull above 5e8 points | R computes the hull of an unseeded random sample of 5e8 points (in single-file and collection mode), the port the exact hull of all points | sampling is not reproducible; the exact hull contains R's sampled hull | not exercised: R could not load the 1.06 B file (see speed table) |
| E6 | EPSG:4978 transform test | R transforms 100 randomly drawn points, the port the first 100 points | the test only fails when the CRS cannot be transformed at all, so the sample does not change the result | — |
| E7 | 1.2.1 killed by the memory limit | no R outputs for the 1.06 B file; the port's outputs are listed as extra files | lidR loads the whole cloud (≈ 250 B/point incl. copies); 120 GB was the most this thread could use on geos | `real_jar_1060M_pf7`, `speed8g_1060M` |

### Unexplained differences

**None.** Every difference found during the work was traced to a cause and either
reproduced in the port or listed above.

## 1.2.1 behaviour the port reproduces (input for 1.3.0)

The port copies these on purpose. Several of them change or lose data and are
worth fixing in 1.3.0.

| # | behaviour in 1.2.1 | effect | case |
|---|---|---|---|
| B1 | **The land check never fails**: `length(sf::st_within(centroid, land))` is the number of query points (always 1), not the number of matches | every transformable CRS counts as "on land"; a cloud at sea is not shifted | `synth_ocean_32631` |
| B2 | Flags of the first points are random (rlas bug E1) | Withheld/Synthetic/Keypoint/Overlap can be set on up to k−1 points (k can be millions when flagged points appear late) | 15 synthetic + real cases |
| B3 | **Extended scan angle is truncated**: written as `(I16)(ScanAngle / 0.006f)` after the reader returned `0.006f × raw` | half of the raw scan angles change by ±1 (±0.006°) in PF 6–10 | `synth_pf6_utm`: 25 052 of 50 000 |
| B4 | **Unsigned 32-bit extra bytes ≥ 2³¹ become 0**: rlas reads them as signed int32, the writer clamps negatives to 0 | data loss | `synth_eb_all_types`: 25 037 of 50 000 |
| B5 | Extra bytes of type 1/2 are rewritten as int32, type 7/8 and scaled integer types as double (`types` table and the hot-fix) | larger files, 64-bit integers above 2⁵³ lose precision | `synth_eb_all_types` |
| B6 | CRS only from GeoKey 3072 (WKT bit unset) or the WKT VLR/EVLR (bit set); GeographicTypeGeoKey 2048, user-defined 32767 + GeoDoubles, citations and a WKT next to an unset bit are ignored | such files are treated as "no CRS" | `synth_geokey_2048_only`, `synth_userdefined_32767_wrap`, `synth_wkt_bit_empty_wkt`, SYSSIFOSS ULS-on (PF1) |
| B7 | "No CRS" → X/Y/Z shifted to start at 0 while the **offsets stay unchanged**, so `(x − offset)/scale` leaves the int32 range and **wraps by 2³² × scale** (4 294 967.296 m at 0.001); a fake EPSG:4978 is written (WKT if the WKT bit is set, otherwise GeoKey 3072 appended next to the old keys) | coordinates no longer start at 0 and old and new CRS records coexist | `synth_userdefined_32767_wrap`, SYSSIFOSS ULS-on |
| B8 | PF 4/5/9/10 stop with `data.table::uniqueN` on the waveform column; LAS 1.3 waveform files cannot be standardized | job failure | `synth_pf4/5/9/10_utm` |
| B9 | A geographic CRS with projected coordinates stops in `lidR::st_area` (s2) | job failure | `synth_epsg4326_utm_coords` |
| B10 | Scale factors outside {1, 0.5, 0.25}·10⁻ᵏ (k = 0…7) stop the writer (e.g. 0.002, and 1e-8 of DJI files) | job failure | `synth_scale_0002` |
| B11 | PF 8/10 → 7; NIR moves to an int32 extra byte `NIRe` with description "the NIR channel changed to an e" (truncated to 31 characters) | | `synth_pf8_utm` |
| B12 | Only GeoKeys, GeoDoubles, GeoAscii, WKT, Extra Bytes and Text Area VLRs survive (descriptions replaced by "by LAStools of rapidlasso GmbH"); other VLRs and EVLRs (vendor records, classification lookup, WKT math transform) are dropped; system identifier blanked, generating software "rlas R package"; global-encoding bits above 5 dropped | metadata loss | `synth_vlrs_misc` |
| B13 | median and distinct are `null` above 1e7 points; sums of integer columns above 2³¹ become doubles | | `synth_big_12M`, `synth_intensity_overflow` |
| B14 | `crs_epsg_values` in `collection_summary.json` turns into strings (`["32632", null]`) as soon as one file has no CRS | type changes with the input | `coll_micro` |
| B15 | sf sets `crs$input` to the CRS name when the WKT in the file equals PROJ's own WKT2 export | `before_standardization.crs.input` is `"bad"` for `mikro_invalid_crs.laz` | `micro_mikro_invalid_crs` |
| B16 | Collection centroid falls back to the bbox centre when tiles overlap (s2 rejects the MULTIPOLYGON) | | `coll_tiles_overlap` |

### Full difference list (generated)

| case | file | key | R | port | class |
|---|---|---|---|---|---|
| real_jar_1060M_pf7 | exit status | rc | 137 | 0 | expected:R-killed-out-of-memory |
| real_jar_1060M_pf7 | output files | names | ['JAR_2025_p02_80m_cross_32750.log.jsonl'] | ['JAR_2025_p02_80m_cross_32750.json', 'JAR_2025_p02_80m_cross_32750.laz', 'JAR_2025_p02_80m_cross_32750.log.jsonl', 'JAR_2025_p02_80m_cross_32750_convex_hull_wg | expected:R-killed-out-of-memory |
| real_jar_1060M_pf7 | JAR_2025_p02_80m_cross_32750.log.jsonl | log messages (excluding las_check diagnostics) | [] | [('INFO', 'Extend in X: 268.780000000028'), ('INFO', 'Extend in Y: 290.950000000186'), ('INFO', 'Extend in Z: 38.8'), ('INFO', 'Point density: 13566.8538971721  | expected:R-killed-out-of-memory |
| speed8g_1060M | exit status | rc | 137 | 0 | expected:R-killed-out-of-memory |
| speed8g_1060M | output files | names | ['JAR_2025_p02_80m_cross_32750.log.jsonl'] | ['JAR_2025_p02_80m_cross_32750.json', 'JAR_2025_p02_80m_cross_32750.laz', 'JAR_2025_p02_80m_cross_32750.log.jsonl', 'JAR_2025_p02_80m_cross_32750_convex_hull_wg | expected:R-killed-out-of-memory |
| speed8g_1060M | JAR_2025_p02_80m_cross_32750.log.jsonl | log messages (excluding las_check diagnostics) | [] | [('INFO', 'Extend in X: 268.780000000028'), ('INFO', 'Extend in Y: 290.950000000186'), ('INFO', 'Extend in Z: 38.8'), ('INFO', 'Point density: 13566.8538971721  | expected:R-killed-out-of-memory |
| synth_bbox_wrong | bbox_wrong.laz | point records |  | 126 records differ; by dimension: {'withheld': 126} | expected:rlas-vector-bool-UB |
| synth_big_12M | big_12M.laz | point records |  | 84 records differ; by dimension: {'synthetic': 4, 'withheld': 84} | expected:rlas-vector-bool-UB |
| synth_eb_pf3 | eb_pf3.laz | point records |  | 28 records differ; by dimension: {'key_point': 21, 'withheld': 28} | expected:rlas-vector-bool-UB |
| synth_epsg4326_utm_coords | exit status | error message | Error in wk_handle.wk_wkb(wkb, s2_geography_writer(oriented = oriented,  :    Loop 0 is not valid: Edge 1 crosses edge 3 | Error in wk_handle.wk_wkb(wkb, s2_geography_writer(oriented = oriented, : Loop 0 is not valid (latitude beyond 90 degrees) | expected:same-failure-detail-differs |
| synth_geokey_2048_only | geokey_2048_only.laz | point records |  | 16 records differ; by dimension: {'synthetic': 8, 'key_point': 16, 'withheld': 9} | expected:rlas-vector-bool-UB |
| synth_grid_collinear | grid_collinear.laz | point records |  | 11 records differ; by dimension: {'synthetic': 6, 'withheld': 11} | expected:rlas-vector-bool-UB |
| synth_local_nocrs | local_nocrs.laz | point records |  | 87 records differ; by dimension: {'synthetic': 1, 'key_point': 5, 'withheld': 87} | expected:rlas-vector-bool-UB |
| synth_ocean_32631 | ocean_32631.laz | point records |  | 23 records differ; by dimension: {'synthetic': 15, 'key_point': 23} | expected:rlas-vector-bool-UB |
| synth_pf0_utm | pf0_utm.laz | point records |  | 46 records differ; by dimension: {'key_point': 34, 'withheld': 46} | expected:rlas-vector-bool-UB |
| synth_pf10_utm | exit status | error message | Error in data.table::uniqueN(vec, na.rm = TRUE) :    x must be an atomic vector or a data.frame/data.table | Error in data.table::uniqueN(vec, na.rm = TRUE) : x must be an atomic vector or a data.frame/data.table | expected:same-failure-detail-differs |
| synth_pf2_utm | pf2_utm.laz | point records |  | 106 records differ; by dimension: {'synthetic': 1, 'key_point': 71, 'withheld': 106} | expected:rlas-vector-bool-UB |
| synth_pf3_remove_attrs | pf3_utm.laz | point records |  | 2 records differ; by dimension: {'withheld': 2} | expected:rlas-vector-bool-UB |
| synth_pf4_utm | exit status | error message | Error in data.table::uniqueN(vec, na.rm = TRUE) :    x must be an atomic vector or a data.frame/data.table | Error in data.table::uniqueN(vec, na.rm = TRUE) : x must be an atomic vector or a data.frame/data.table | expected:same-failure-detail-differs |
| synth_pf5_utm | exit status | error message | Error: LASlib internal error. See message above. ERROR: WAVEPACKET13 has version > 1 (LASzip v3.4r3) | Error in data.table::uniqueN(vec, na.rm = TRUE) : x must be an atomic vector or a data.frame/data.table | expected:same-failure-detail-differs |
| synth_pf8_utm | pf8_utm.laz | point records |  | 78 records differ; by dimension: {'withheld': 78} | expected:rlas-vector-bool-UB |
| synth_pf9_utm | exit status | error message | Error in data.table::uniqueN(vec, na.rm = TRUE) :    x must be an atomic vector or a data.frame/data.table | Error in data.table::uniqueN(vec, na.rm = TRUE) : x must be an atomic vector or a data.frame/data.table | expected:same-failure-detail-differs |
| synth_userdefined_32767_wrap | userdefined_32767_wrap.laz | point records |  | 1 records differ; by dimension: {'synthetic': 1} | expected:rlas-vector-bool-UB |
| synth_vlrs_misc | vlrs_misc.laz | point records |  | 131 records differ; by dimension: {'synthetic': 5, 'key_point': 17, 'withheld': 131} | expected:rlas-vector-bool-UB |
| synth_wkt_bit_empty_wkt | wkt_bit_empty_wkt.laz | point records |  | 76 records differ; by dimension: {'withheld': 76} | expected:rlas-vector-bool-UB |

## Speed

![speed](speed.png)

Both tools in Docker with `--cpus 10` and the same `--memory` (column 2), `GALAXY_SLOTS=10`,
`GALAXY_MEMORY_MB` = the memory limit, input in the page cache, nothing else of this thread
running. Wall time inside the container; busy cores = cgroup CPU time / wall time; peak RSS of the
tool process. Last column: the port alone with an 8 GB grant (`--memory 8g`, `GALAXY_MEMORY_MB=8192`);
its outputs are identical to the larger-grant run.

| input | --memory | 1.2.1 wall | 1.2.1 busy cores | 1.2.1 peak RSS | port wall | port busy cores | port peak RSS | speed-up | port at 8 GB: wall / peak RSS |
|---|---|---|---|---|---|---|---|---|---|
| 62.5 M, PF6 (SYSSIFOSS ULS-off BR01) | 48g | 204 s | 1.78 | 15.0 GB | 15 s | 7.24 | 5.4 GB | 13.6× | 17 s / 1.6 GB |
| 349.9 M, PF6 TLS (SYSSIFOSS TLS-on BR01) | 110g | 1178 s | 1.87 | 84.7 GB | 119 s | 6.01 | 7.9 GB | 9.9× | 145 s / 2.0 GB |
| 1 060.9 M, PF7 ALS (JAR_2025_p02) | 120g | killed (OOM) after 1399 s | 1.01 | 119.8 GB (limit) | 237 s | 7.68 | 6.6 GB | – | 312 s / 1.8 GB |
| collection 406, 5 files, 1.39 B | 110g | 1526 s | 1.00 | 57.9 GB | 280 s | 2.81 | 2.0 GB | 5.4× | – |
| collection BR01 ULS, 3 files, 154 M | 64g | 215 s | 0.85 | 13.3 GB | 50 s | 1.93 | 2.2 GB | 4.3× | – |
| 39.4 M, PF1 fallback (SYSSIFOSS ULS-on BR01) | 48g | 123 s | 1.56 | 10.0 GB | 53 s | 1.28 | 6.3 GB | 2.3× | – |

The last two rows ran while other comparisons were running in parallel on the same disk (cold page
cache, Docker start-up included for the 39 M row, memory as cgroup peak including page cache); they
are correctness runs, not clean timings.

Why the port is faster and smaller: it streams the file twice in chunks (statistics + hull, then
transform + write) instead of loading it as an R data.table, decodes and encodes LAZ with `lazrs` on
all granted cores, and keeps only the per-chunk hull candidates and running sums. Memory grows with
the file only below 1e7 points, where 1.2.1's median/distinct need the full columns.

### All run times (generated)
 (same --cpus/--memory for both)

| case | R wall s | R CPU s | R peak MB | port wall s | port CPU s | port peak MB |
|---|---|---|---|---|---|---|
| coll_406_mathisle_5files | 1526 | 1525 | 59278 | 280 | 788 | 2091 |
| coll_micro | 66.6 | 4.3 | 199 | 23.5 | 0.3 | 39.8 |
| coll_syssifoss_br01_uls | 215 | 182 | 13652 | 49.7 | 96.1 | 2273 |
| coll_tiles_disjoint | 37.2 | 18.6 | 242 | 21.9 | 0.6 | 59.6 |
| coll_tiles_local | 25.2 | 9.0 | 231 | 27.3 | 0.3 | 27.7 |
| coll_tiles_local_lonlat | 25.2 | 9.6 | 231 | 24.1 | 0.3 | 28.3 |
| coll_tiles_overlap | 66.6 | 47.7 | 256 | 56.3 | 1.1 | 88.8 |
| coll_tiles_overlap_approx | 16.9 | 31.9 | 258 | 0.9 | 1.1 | 114 |
| micro_micro | 22.5 | 4.5 | 287 | 55.4 | 0.2 | 34.6 |
| micro_mikro | 38.9 | 5.0 | 290 | 64.2 | 0.3 | 46.0 |
| micro_mikro2 | 35.0 | 4.6 | 288 | 45.3 | 0.3 | 39.6 |
| micro_mikro2_no_crs | 46.1 | 3.6 | 184 | 44.7 | 0.2 | 39.5 |
| micro_mikro_invalid_crs | 37.2 | 4.2 | 202 | 0.2 | 0.3 | 64.0 |
| micro_mikro_no_crs | 28.2 | 3.7 | 184 | 45.3 | 0.2 | 39.0 |
| real_jar_1060M_pf7 | 1399 | 1418 | 122632 | 237 | 1821 | 6764 |
| real_syssifoss_tls_350M_towgs84 | 1178 | 2202 | 86700 | 119 | 712 | 8114 |
| real_syssifoss_uls_off_62M_pf6 | 243 | 362 | 15788 | 66.2 | 111 | 5785 |
| real_syssifoss_uls_on_39M_pf1 | 123 | 193 | 10244 | 52.9 | 67.5 | 6431 |
| speed8g_1060M | 1399 | 1418 | 122632 | 312 | 1982 | 1820 |
| speed8g_350M | 1178 | 2202 | 86700 | 145 | 761 | 2011 |
| speed8g_62M | 243 | 362 | 15788 | 17.5 | 115 | 1681 |
| speed_62M_solo | 204 | 364 | 15354 | 15.0 | 108 | 5492 |
| synth_bbox_wrong | 27.5 | 11.9 | 307 | 45.5 | 0.3 | 51.4 |
| synth_big_12M | 48.0 | 70.8 | 3041 | 46.8 | 21.8 | 2218 |
| synth_dhdn_31467 | 37.0 | 10.6 | 304 | 27.8 | 0.4 | 53.0 |
| synth_eb_all_types | 43.5 | 23.8 | 317 | 29.2 | 0.8 | 102 |
| synth_eb_pf3 | 45.3 | 13.1 | 308 | 28.1 | 0.4 | 56.2 |
| synth_eb_remove_eb | 26.3 | 15.2 | 306 | 25.2 | 0.3 | 43.7 |
| synth_epsg4326_utm_coords | 36.0 | 8.2 | 230 | 35.1 | 0.3 | 42.0 |
| synth_geographic_4326 | 41.6 | 13.7 | 315 | 49.7 | 0.5 | 58.5 |
| synth_geokey_2048_only | 51.5 | 12.3 | 236 | 34.2 | 0.3 | 51.1 |
| synth_grid_collinear | 56.9 | 4.7 | 287 | 30.5 | 0.3 | 36.0 |
| synth_intensity_overflow | 44.4 | 11.3 | 295 | 44.4 | 0.3 | 49.9 |
| synth_local_nocrs | 46.9 | 12.7 | 235 | 54.3 | 0.3 | 52.2 |
| synth_lv95_2056 | 43.8 | 12.4 | 307 | 40.3 | 0.4 | 60.9 |
| synth_ocean_32631 | 29.9 | 12.6 | 302 | 44.1 | 0.3 | 72.2 |
| synth_pf0_utm | 35.7 | 10.9 | 299 | 53.5 | 0.3 | 71.7 |
| synth_pf10_utm | 24.7 | 8.8 | 238 | 43.0 | 0.2 | 31.0 |
| synth_pf1_utm | 41.5 | 10.9 | 313 | 55.6 | 0.4 | 74.3 |
| synth_pf2_utm | 49.5 | 13.2 | 303 | 39.1 | 0.4 | 76.0 |
| synth_pf3_remove_attrs | 25.4 | 13.7 | 304 | 57.2 | 0.5 | 83.1 |
| synth_pf3_utm | 40.0 | 13.6 | 304 | 34.4 | 0.5 | 83.1 |
| synth_pf3_v14 | 33.7 | 13.4 | 304 | 34.2 | 0.5 | 82.0 |
| synth_pf4_utm | 29.4 | 9.2 | 236 | 26.3 | 0.2 | 31.0 |
| synth_pf5_utm | 25.9 | 3.5 | 184 | 32.8 | 0.2 | 31.0 |
| synth_pf6_utm | 33.1 | 13.2 | 308 | 32.8 | 0.4 | 76.7 |
| synth_pf7_utm | 40.3 | 15.4 | 310 | 30.5 | 0.5 | 90.3 |
| synth_pf8_utm | 37.2 | 15.5 | 316 | 0.3 | 0.4 | 84.4 |
| synth_pf9_utm | 41.9 | 9.6 | 238 | 0.1 | 0.2 | 30.0 |
| synth_scale_0002 | 35.0 | 11.7 | 312 | 0.2 | 0.3 | 65.4 |
| synth_sydney_28356 | 38.3 | 16.9 | 310 | 0.5 | 0.6 | 90.5 |
| synth_towgs84_wkt | 50.5 | 12.9 | 303 | 0.4 | 0.4 | 80.4 |
| synth_userdefined_32767_wrap | 82.9 | 13.9 | 236 | 0.3 | 0.4 | 76.9 |
| synth_vlrs_misc | 49.8 | 10.8 | 304 | 0.3 | 0.4 | 77.0 |
| synth_wkt_bit_empty_wkt | 65.1 | 13.9 | 234 | 0.4 | 0.5 | 82.1 |
| synth_wkt_in_evlr | 23.2 | 12.5 | 308 | 0.3 | 0.4 | 79.2 |
## Not tested / limits

* Package-B originals (223, 1214, 1920, 3248): deleted from geos after the 13 Nov audit; covered by
  synthetic files with the same CRS patterns.
* Inputs above 5e8 points: R samples 5e8 points for the hull (unseeded), so an exact comparison is
  impossible by design; R could not even load the 1.06 B file within 120 GB.
* Readable waveform files (PF 4/5 LAS 1.3 with internal waveform, PF 9/10 with an external `.wdp`):
  only synthetic ones; both tools stop. The synthetic PF 5 LAZ is unreadable for LASlib.
* Inputs that only exist on the platform (production S3) were not used.
* `las_check()` log diagnostics are partly reproduced (E3); no output depends on them.
* lon/lat collections: the port approximates s2's buffer (±1 m/100 m overlap test) in a local
  azimuthal projection and s2's polygon centroid with a small-triangle sum; the corpus has no
  multi-tile lon/lat collection, so these two paths are untested against R.
