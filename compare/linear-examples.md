# 1.2.1 bugs: examples for Linear issues

Reference: `ghcr.io/3dtrees-earth/3dtrees-pc-standard:1.2.1` (f5c2f44) with **lidR 4.3.2**,
**rlas 1.9.5** (commit 82cbba42 + `patches/rlas-read-all-extrabytes.patch`), sf 1.1.0,
data.table 1.18.2.1, R 4.5.3. Line numbers refer to `src/*.R` at f5c2f44 and to the rlas
sources at that commit.

Common setup (geos, as kg281):

```bash
W=/mnt/ssds/kg281/std130-port
python $W/repo/compare/make_synthetic.py /tmp/synth          # 50 000-point synthetic files
run121() {  # $1 = input file
  d=$(dirname "$1"); f=$(basename "$1"); mkdir -p /tmp/out121
  docker run --rm --cpus=2 --memory=8g --user $(id -u):$(id -g) -v "$d":/in:ro -v /tmp/out121:/out -w /out \
    ghcr.io/3dtrees-earth/3dtrees-pc-standard:1.2.1 \
    Rscript /src/run.R --dataset-path "/in/$f" --output-dir /out --method single_file --min-density 10
}
```

The R outputs quoted below are kept in `$W/cmp2/<case>/r/` (comparison run of 16 Nov).

## 1. The land check never fails

- **Cause:** `src/run_single.R:312` and `:318` use `length(sf::st_within(point, land))`, which is the number of query points (always 1), not the number of land polygons containing the point.
- **Reproduce:** `run121 /tmp/synth/ocean_32631.las` (EPSG:32631, centre E 520 015 / N 6 000 015 = 3.30° E, 54.14° N, North Sea).
- **Expected:** "Centroid is within land area: FALSE", then the minor-islands check, then the fallback.
- **Actual:** the log says `Centroid is within land area: TRUE`; the hull GeoJSON is written and no fallback runs (`cmp2/synth_ocean_32631/r/`).
- **Real data:** none known at sea; the check has passed every georeferenced file since 1.0 without testing anything.

## 2. Scan angles of PF 6–10 change by ±0.006° on write

- **Cause:** rlas reads `0.006f * raw` as float32 (LASzip `laspoint.hpp:603`), and the writer stores `(I16)(ESA[j]/0.006f)` (`rlas/src/writeLAS.cpp:334`). The division gives e.g. 1691.9999 and the cast truncates toward zero.
- **Reproduce:** `run121 /tmp/synth/pf6_utm.las`, then compare `scan_angle` in the input and in `/tmp/out121/pf6_utm.laz` (laspy).
- **Expected:** every raw scan angle unchanged.
- **Actual:** 25 052 of 50 000 points changed by ±1 raw unit (±0.006°), e.g. raw −10146 → −10145.
- **Real data:** SYSSIFOSS `BR01/ULS-off_BR01_2020-03-27.laz` (PANGAEA 942856, LAS 1.4 PF6): 35 338 134 of 62 548 947 points (56 %) change, e.g. raw −9500 → −9499. The 1.2.1 output and the port's output are byte-identical, so the count holds for 1.2.1.

## 3. Unsigned 32-bit extra bytes ≥ 2³¹ are written as 0

- **Cause:** the rlas reader casts type-5 (uint32) values to `I32` (`rlasextrabytesattributes.cpp`, `get_attribute_int` case 5), so values ≥ 2³¹ become negative. The writer applies `U32_CLAMP(U32_QUANTIZE(value))` (`rlasextrabytesattributes.cpp:147`), which maps every negative value to 0.
- **Reproduce:** `run121 /tmp/synth/eb_all_types.laz`, then compare the attribute `eb_t5`.
- **Expected:** 3876253354 → 3876253354.
- **Actual:** 3876253354 → 0. In total 25 037 of 50 000 points are set to 0 (every value ≥ 2³¹).
- **Real data:** none found on geos (no uint32 extra bytes ≥ 2³¹ in the corpus).

## 4. Crash on point formats 4, 5, 9 and 10 (waveform)

- **Cause:** rlas returns the waveform as a list column `FWF`. `attribute_stats()` calls `data.table::uniqueN()` on it (`src/helper_functions.R:13`, reached from `src/run_single.R:133`), which stops.
- **Reproduce:** `run121 /tmp/synth/pf9_utm.laz` (likewise `pf4_utm.las` and `pf10_utm.las`).
- **Actual:** `Error in data.table::uniqueN(vec, na.rm = TRUE) : x must be an atomic vector or a data.frame/data.table`, exit 1, only the log is written. Even without this error, `rlas/src/writeLAS.cpp:19` would stop with "Point format with full waveform are not supported yet" for PF 4/5.
- **Real data:** none on geos.

## 5. Crash on scale factors 0.002 and 1e-8 (DJI)

- **Cause:** `rlas::write.las()` → `check_las_validity()` → `is_valid_scalefactors(header, "stop")` accepts only {1, 0.5, 0.25}·10⁻ᵏ for k = 0…7. It is reached from `src/run_single.R:352` (`writeLAS`), after all checks have run.
- **Reproduce:** `run121 /tmp/synth/scale_0002.las`, and for DJI: `python compare/make_synthetic_130.py /tmp/s130 && run121 /tmp/s130/dji_degrees_1e-8.las`.
- **Actual:** `Error: Invalid header: X scale factors should be factor ten of 0.1 or 0.5 or 0.25 not 0.002`. The same message with `not 1e-08` comes from the faithful port; R prints the same check.
- **Real data:** DJI uploads 3643 (4 files), 3650 and 3684 have a scale of 1e-8 (approx-location audit, 13 Nov), so 1.2.1 cannot standardize them.

## 6. Crash on a geographic CRS with projected coordinates

- **Cause:** `lidR::st_area(las)` (`src/run_single.R:200`) builds an s2 geometry from the hull. With EPSG:4326 declared on UTM coordinates, s2 rejects the loop.
- **Reproduce:** `run121 /tmp/synth/epsg4326_utm_coords.las` (GeoKey 3072 = 4326, coordinates ~413 000 / 5 318 000).
- **Actual:** `Error in wk_handle.wk_wkb(wkb, s2_geography_writer(oriented = oriented, : Loop 0 is not valid: Edge 1 crosses edge 3`, exit 1.
- **Expected:** the CRS is treated as implausible and the file is processed without it.
- **Real data:** none known.

## 7. Synthetic/Keypoint/Withheld/Overlap flags are random before their first change

- **Cause:** rlas `RLASstreamer`, macro `SMART_POPULATOR_BOOL` (`rlas/src/rlasstreamer.cpp:507-512`, used at `:551-554`): `auto fill_val = name[0];` takes a `std::vector<bool>` proxy reference. `name.reserve()` then reallocates, the proxy reads freed memory, and that value is copied into points 1 … k−1 (k = first point whose flag differs from point 0). This is undefined behaviour.
- **Reproduce:** run `run121 /tmp/synth/eb_pf3.las` twice into two folders and compare the flags of the two output files.
- **Evidence:** the two runs disagree on 21 keypoint and 28 withheld flags, all among the first 30 points. Against the input, R sets points 1…30 to synthetic = 1 where the input has 0.
- **Effect:** when a flag first changes late (e.g. the first withheld point after 10 M points), all points before it can come out flagged.
- **Real data:** not triggered in the real corpus files (their flags do not change near the start). In the synthetic corpus, 15 files are affected, 1–131 points each.

## 8. The fallback shift keeps the offsets, so coordinates wrap by 2³² × scale

- **Cause:** `src/run_single.R:331-334` subtracts the minimum from X/Y/Z, but `las_reoffset()` is called without new offsets. The writer quantises `(x − old_offset)/scale` into an int32, which wraps.
- **Reproduce:** `run121 /tmp/synth/userdefined_32767_wrap.las` (no readable CRS; offsets 509000 / 2783000; scale 0.00025; Y from 2 782 974.7).
- **Expected:** output Y min = 0.
- **Actual:** output header Y min = 3 221 225.472 and Y max = 3 221 255.47 (wrapped by 2³² × 0.00025 = 1 073 741.824 m, three times), plus the fake CRS EPSG:4978.
- **Real data:** package-B e2e runs (13 Nov): 1214 min Y 3 221 225 m instead of 0; 1920 Y and 3248 X shifted by +4 294 967.296 m (scale 0.001).

## 9. `crs_epsg_values` turns into strings when one file has no CRS

- **Cause:** `src/run_collection.R:54-55`: `sapply(crs_list, function(x) x$epsg)` gets `NA_character_` for a missing CRS. That coerces the whole vector to character before `unique()`.
- **Reproduce:**

  ```bash
  docker run --rm --user $(id -u):$(id -g) \
    -v <galaxytools test-data>:/in:ro -v /tmp/o:/out -w /out \
    ghcr.io/3dtrees-earth/3dtrees-pc-standard:1.2.1 \
    Rscript /src/run.R --dataset-path /in --output-dir /out --method collection
  ```

  The galaxytools test-data folder is mikro, mikro2, mikro_no_crs, mikro2_no_crs, mikro_invalid_crs and micro.las.
- **Actual:** `"crs_epsg_values": ["32632", null]` (`cmp2/coll_micro/r/collection_summary.json`). When every file has an EPSG code, the same key is the integer `25832` (`coll_tiles_overlap`).
- **Expected:** integers, with `null` for "none".
