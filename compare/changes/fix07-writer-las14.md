2516 changed outputs in 72 cases, 0 unexplained.

Reasons:

- fix 6: Earth-centred coordinates without any CRS stop the run and ask for --source-crs (1.2.1 shifted them to 0,0,0)
- fix 5 (3DT-663/1293/1262): no usable CRS (none in the file, or it failed the plausibility test of fix 3) -> coordinates kept, LOCAL_CS written; no 0,0,0 shift and no EPSG:4978
- fix 1 (3DT-2048/2585): unusable input rejected, nothing written
- fix 1: odd but valid scale factors are read (1.2.1 stopped)
- fix 2: CRS found where 1.2.1 found none (WKT with bit unset, empty WKT + GeoKeys, user-defined GeoKeys); no 0,0,0 shift, coordinates unchanged, hull written, CRS written to the header
- fix 2: CRS read by the 1.3.0 reader; crs fields name the identified EPSG code
- fix 2: repaired/found CRS written into the header and logged
- fix 2: CRS repairs logged
- fix 2: no s2 crash for a geographic CRS over projected coordinates; the hull check marks the CRS implausible and the file is processed (fallback)
- fix 2: "Meter" angle unit repaired to EPSG:32630; the hull is now in the right place and the CRS is written to the header
- fix 3: CRS fails the plausibility test (at sea / local coordinates outside the area of use) and is treated as no usable CRS (no hull; 1.2.1 fallback until fix 5)
- fix 3: the engineering CRS "bad" is reported as not usable by the plausibility test
- fix 4 (3DT-2611): new --source-crs/--source-crs-origin options (1.2.1 rejects them)
- fix 6 (3DT-2288/1563): converted to UTM (ECEF/WGS 84 -> 32632, ETRS89 -> 25832, US feet -> NAD83 UTM 18N 26918), 1 mm scale; JSON statistics of X/Y/Z describe the converted coordinates
- fix 7 (3DT-2840/1972): written as LAS 1.4 (PF 6/7/8), one WKT record with the WKT bit, GeoKeys/other VLRs dropped, exact scan angles/flags/uint32 extra bytes, legacy scan angle ranks in 0.006 degree units, GPS bit by content
- fix 7: after_standardization statistics now describe the written LAS 1.4 file (PF 6/7/8 columns: ScanAngle instead of ScanAngleRank, Overlap_flag, ScannerChannel, gpstime; no NIRe)
- fix 7: writer notes logged (format change, dropped VLRs, clamped returns)
- fix 7: waveform formats are written (packets dropped, recorded); removing an extra-bytes attribute works (1.2.1 stopped)

| reason | cases |
|---|---|
| fix 1 | 2: s_scale_0002, s_scale_0003_nondecimal |
| fix 1 (3DT-2048/2585) | 8: s_reject_not_las, s_reject_offset_nan, s_reject_scale_nan, s_reject_scale_negative, s_reject_scale_zero, s_reject_truncated, s_reject_version_15, s_reject_zero_points |
| fix 1 + fix 2 | 1: s_dji_degrees_1e-8 |
| fix 1 + fix 2 + fix 7 | 1: s_dji_degrees_1e-8 |
| fix 1 + fix 7 | 2: s_scale_0002, s_scale_0003_nondecimal |
| fix 2 | 24: c_br01_uls, c_micro, c_tiles_disjoint, m_micro, m_mikro, m_mikro2, r_uls_off_52M_pf1, r_uls_off_62M_pf6, r_uls_on_39M_pf1, s_eb_all_types, s_epsg4326_utm_coords, s_lv95_2056, s_p1368_las12_wkt_geokeys32767, s_pf6_utm, s_pf7_utm, s_pf8_utm, s_riegl_meter_angle_32630, s_riegl_userdefined_utm17n, s_sydney_28356, s_towgs84_wkt, s_userdefined_32767_wrap, s_wkt_bit_empty_wkt, s_wkt_in_evlr, s_wsl_pf7_bi |
| fix 2 + fix 2 | 9: c_br01_uls, r_uls_off_52M_pf1, r_uls_on_39M_pf1, s_p1368_las12_wkt_geokeys32767, s_riegl_meter_angle_32630, s_riegl_userdefined_utm17n, s_userdefined_32767_wrap, s_wkt_bit_empty_wkt, s_wsl_pf7_bit_unset_compd |
| fix 2 + fix 2 + fix 2 + fix 7 | 1: s_riegl_meter_angle_32630 |
| fix 2 + fix 2 + fix 7 | 2: s_towgs84_wkt, s_wsl_pf7_bit_unset_compd |
| fix 2 + fix 2 + fix 7 (3DT-2840/1972) | 1: s_riegl_meter_angle_32630 |
| fix 2 + fix 6 (3DT-2288/1563) | 4: s_ecef_4978, s_etrs89_degrees_4258, s_feet_2272, s_geographic_4326 |
| fix 2 + fix 7 | 8: r_uls_off_52M_pf1, r_uls_on_39M_pf1, s_p1368_las12_wkt_geokeys32767, s_riegl_meter_angle_32630, s_riegl_userdefined_utm17n, s_userdefined_32767_wrap, s_wkt_bit_empty_wkt, s_wsl_pf7_bit_unset_compd |
| fix 2 + fix 7 (3DT-2840/1972) | 9: r_uls_off_52M_pf1, r_uls_on_39M_pf1, s_p1368_las12_wkt_geokeys32767, s_riegl_meter_angle_32630, s_riegl_userdefined_utm17n, s_towgs84_wkt, s_userdefined_32767_wrap, s_wkt_bit_empty_wkt, s_wsl_pf7_bit_unset_compd |
| fix 4 (3DT-2611) | 5: s_srccrs_detected_fills, s_srccrs_detected_ignored, s_srccrs_implausible, s_srccrs_uploader_override, s_srccrs_wsl_missing |
| fix 5 (3DT-663/1293/1262) + fix 2 | 6: m_mikro2_no_crs, m_mikro_invalid_crs, m_mikro_no_crs, s_epsg4326_utm_coords, s_geokey_2048_only, s_local_nocrs |
| fix 5 (3DT-663/1293/1262) + fix 2 + fix 2 + fix 7 | 1: s_geokey_2048_only |
| fix 5 (3DT-663/1293/1262) + fix 2 + fix 3 | 2: s_ocean_32631, s_p1939_25832_on_local |
| fix 5 (3DT-663/1293/1262) + fix 2 + fix 7 | 1: s_epsg4326_utm_coords |
| fix 5 (3DT-663/1293/1262) + fix 2 + fix 7 (3DT-2840/1972) | 1: s_geokey_2048_only |
| fix 5 (3DT-663/1293/1262) + fix 3 | 2: s_ocean_32631, s_p1939_25832_on_local |
| fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 | 3: m_mikro_invalid_crs, s_ocean_32631, s_p1939_25832_on_local |
| fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 (3DT-2840/1972) | 2: s_ocean_32631, s_p1939_25832_on_local |
| fix 5 (3DT-663/1293/1262) + fix 7 | 5: m_mikro2_no_crs, m_mikro_invalid_crs, m_mikro_no_crs, s_geokey_2048_only, s_local_nocrs |
| fix 5 (3DT-663/1293/1262) + fix 7 (3DT-2840/1972) | 5: m_mikro2_no_crs, m_mikro_invalid_crs, m_mikro_no_crs, s_geokey_2048_only, s_local_nocrs |
| fix 6 | 1: s_ecef_nocrs |
| fix 6 (3DT-2288/1563) + fix 7 | 4: s_ecef_4978, s_etrs89_degrees_4258, s_feet_2272, s_geographic_4326 |
| fix 6 (3DT-2288/1563) + fix 7 (3DT-2840/1972) | 4: s_ecef_4978, s_etrs89_degrees_4258, s_feet_2272, s_geographic_4326 |
| fix 7 | 29: m_micro, m_mikro, m_mikro2, r_uls_off_62M_pf6, s_bbox_wrong, s_big_12M, s_dhdn_31467, s_eb_all_types, s_eb_pf3, s_grid_collinear, s_intensity_overflow, s_lv95_2056, s_pf0_utm, s_pf10_utm, s_pf1_utm, s_pf2_utm, s_pf3_remove_attrs, s_pf3_utm, s_pf3_v14, s_pf4_utm, s_pf5_utm, s_pf6_utm, s_pf7_utm, s_pf8_utm, s_pf9_utm, s_sydney_28356, s_towgs84_wkt, s_vlrs_misc, s_wkt_in_evlr |
| fix 7 (3DT-2840/1972) | 25: m_micro, m_mikro, m_mikro2, r_uls_off_62M_pf6, s_bbox_wrong, s_big_12M, s_dhdn_31467, s_eb_all_types, s_eb_pf3, s_grid_collinear, s_intensity_overflow, s_lv95_2056, s_pf0_utm, s_pf1_utm, s_pf2_utm, s_pf3_remove_attrs, s_pf3_utm, s_pf3_v14, s_pf6_utm, s_pf7_utm, s_pf8_utm, s_sydney_28356, s_towgs84_wkt, s_vlrs_misc, s_wkt_in_evlr |
| fix 7 + fix 7 | 4: s_pf10_utm, s_pf4_utm, s_pf5_utm, s_pf9_utm |

| case | output | key | 1.2.1 port | 1.3.0 | reason |
|---|---|---|---|---|---|
| c_br01_uls | collection_summary.json | /collection/homogeneous_crs | False | True | fix 2 |
| c_br01_uls | collection_summary.json | /collection/first_crs/input | None | EPSG:25832 | fix 2 + fix 2 |
| c_br01_uls | collection_summary.json | /collection/first_crs/wkt | None | PROJCRS["ETRS89 / UTM zone 32N",     BASEGEOGCRS["ETRS89",         ENSEMBLE["European Terrestrial Reference System 1989  | fix 2 + fix 2 |
| c_br01_uls | collection_summary.json | /collection/crs_epsg_values | [None, '25832'] | 25832 | fix 2 + fix 2 |
| c_br01_uls | collection_summary.json | /collection/tiles_any_overlap | None | True | fix 2 |
| c_br01_uls | collection_summary.json | /collection/tiles_all_disjoint | None | False | fix 2 |
| c_br01_uls | collection_summary.json | /collection/multipolygon_wkt | None | MULTIPOLYGON (((8.684909 49.01449, 8.684936 49.01428, 8.684938 49.01418, 8.684918 49.0141, 8.684882 49.01397, 8.684851 4 | fix 2 |
| c_br01_uls | collection_summary.json | /collection/multipolygon_crs | MIXED_OR_UNKNOWN | EPSG:4326 | fix 2 |
| c_br01_uls | collection_summary.json | /collection/multipolygon_source | source | wgs84_transform | fix 2 |
| c_br01_uls | collection_summary.json | /collection/multipolygon_available | False | True | fix 2 |
| c_br01_uls | collection_summary.json | /collection/multipolygon_wgs84_available | False | True | fix 2 |
| c_br01_uls | collection_summary.json | /collection/centroid/longitude | None | 8.6823 | fix 2 |
| c_br01_uls | collection_summary.json | /collection/centroid/latitude | None | 49.0141 | fix 2 |
| c_br01_uls | collection_summary.json | /collection/centroid/source | unavailable | geometry_bbox | fix 2 |
| c_br01_uls | collection_summary.json | /collection/centroid/available | False | True | fix 2 |
| c_br01_uls | collection_summary.json | /files/ULS-off_BR01_2019-12-04.laz/crs/input | None | EPSG:25832 | fix 2 + fix 2 |
| c_br01_uls | collection_summary.json | /files/ULS-off_BR01_2019-12-04.laz/crs/wkt | None | PROJCRS["ETRS89 / UTM zone 32N",     BASEGEOGCRS["ETRS89",         ENSEMBLE["European Terrestrial Reference System 1989  | fix 2 + fix 2 |
| c_br01_uls | collection_summary.json | /files/ULS-off_BR01_2019-12-04.laz/concave_hull | 57 R vertices without a port vertex within 0.0 | max distance 5.43e+06 | fix 2 |
| c_br01_uls | collection_summary.json | /files/ULS-off_BR01_2019-12-04.laz/concave_hull_crs | MIXED_OR_UNKNOWN | EPSG:4326 | fix 2 |
| c_br01_uls | collection_summary.json | /files/ULS-off_BR01_2019-12-04.laz/concave_hull_source | source | wgs84_transform | fix 2 |
| c_br01_uls | collection_summary.json | /files/ULS-off_BR01_2020-03-27.laz/crs/input | PROJCS["ETRS89 / UTM zone 32N",GEOGCS["ETRS89 / UTM zone 32N",DATUM["ETRS89",SPHEROID["GRS 1980",6378137.000,298.2572221 | EPSG:25832 | fix 2 + fix 2 |
| c_br01_uls | collection_summary.json | /files/ULS-off_BR01_2020-03-27.laz/crs/wkt | PROJCRS["ETRS89 / UTM zone 32N",     BASEGEOGCRS["ETRS89 / UTM zone 32N",         DATUM["ETRS89",             ELLIPSOID[ | PROJCRS["ETRS89 / UTM zone 32N",     BASEGEOGCRS["ETRS89",         ENSEMBLE["European Terrestrial Reference System 1989  | fix 2 + fix 2 |
| c_br01_uls | collection_summary.json | /files/ULS-off_BR01_2020-03-27.laz/concave_hull | 44 R vertices without a port vertex within 0.0 | max distance 5.43e+06 | fix 2 |
| c_br01_uls | collection_summary.json | /files/ULS-off_BR01_2020-03-27.laz/concave_hull_crs | MIXED_OR_UNKNOWN | EPSG:4326 | fix 2 |
| c_br01_uls | collection_summary.json | /files/ULS-off_BR01_2020-03-27.laz/concave_hull_source | source | wgs84_transform | fix 2 |
| c_br01_uls | collection_summary.json | /files/ULS-on_BR01_2019-09-12.laz/crs/input | None | EPSG:25832 | fix 2 + fix 2 |
| c_br01_uls | collection_summary.json | /files/ULS-on_BR01_2019-09-12.laz/crs/wkt | None | PROJCRS["ETRS89 / UTM zone 32N",     BASEGEOGCRS["ETRS89",         ENSEMBLE["European Terrestrial Reference System 1989  | fix 2 + fix 2 |
| c_br01_uls | collection_summary.json | /files/ULS-on_BR01_2019-09-12.laz/concave_hull | 62 R vertices without a port vertex within 0.0 | max distance 5.43e+06 | fix 2 |
| c_br01_uls | collection_summary.json | /files/ULS-on_BR01_2019-09-12.laz/concave_hull_crs | MIXED_OR_UNKNOWN | EPSG:4326 | fix 2 |
| c_br01_uls | collection_summary.json | /files/ULS-on_BR01_2019-09-12.laz/concave_hull_source | source | wgs84_transform | fix 2 |
| c_micro | collection_summary.json | /collection/first_crs/input | PROJCS["WGS 84 / UTM zone 32N",GEOGCS["WGS 84",DATUM["WGS_1984",SPHEROID["WGS 84",6378137,298.257223563,AUTHORITY["EPSG" | EPSG:32632 | fix 2 |
| c_micro | collection_summary.json | /collection/first_crs/wkt | PROJCRS["WGS 84 / UTM zone 32N",     BASEGEOGCRS["WGS 84",         DATUM["World Geodetic System 1984",             ELLIP | PROJCRS["WGS 84 / UTM zone 32N",     BASEGEOGCRS["WGS 84",         ENSEMBLE["World Geodetic System 1984 ensemble",       | fix 2 |
| c_micro | collection_summary.json | /files/micro.las/crs/input | PROJCS["WGS 84 / UTM zone 32N",GEOGCS["WGS 84",DATUM["WGS_1984",SPHEROID["WGS 84",6378137,298.257223563,AUTHORITY["EPSG" | EPSG:32632 | fix 2 |
| c_micro | collection_summary.json | /files/micro.las/crs/wkt | PROJCRS["WGS 84 / UTM zone 32N",     BASEGEOGCRS["WGS 84",         DATUM["World Geodetic System 1984",             ELLIP | PROJCRS["WGS 84 / UTM zone 32N",     BASEGEOGCRS["WGS 84",         ENSEMBLE["World Geodetic System 1984 ensemble",       | fix 2 |
| c_micro | collection_summary.json | /files/mikro_invalid_crs.laz/crs/input | bad | None | fix 2 |
| c_micro | collection_summary.json | /files/mikro_invalid_crs.laz/crs/wkt | ENGCRS["bad",     EDATUM["Unknown engineering datum"],     CS[Cartesian,2],         AXIS["(E)",east,             ORDER[1 | None | fix 2 |
| c_micro | collection_summary.json | /files/mikro.laz/crs/input | PROJCS["WGS 84 / UTM zone 32N",GEOGCS["WGS 84",DATUM["WGS_1984",SPHEROID["WGS 84",6378137,298.257223563,AUTHORITY["EPSG" | EPSG:32632 | fix 2 |
| c_micro | collection_summary.json | /files/mikro.laz/crs/wkt | PROJCRS["WGS 84 / UTM zone 32N",     BASEGEOGCRS["WGS 84",         DATUM["World Geodetic System 1984",             ELLIP | PROJCRS["WGS 84 / UTM zone 32N",     BASEGEOGCRS["WGS 84",         ENSEMBLE["World Geodetic System 1984 ensemble",       | fix 2 |
| c_micro | collection_summary.json | /files/mikro2.laz/crs/input | PROJCS["WGS 84 / UTM zone 32N",GEOGCS["WGS 84",DATUM["WGS_1984",SPHEROID["WGS 84",6378137,298.257223563,AUTHORITY["EPSG" | EPSG:32632 | fix 2 |
| c_micro | collection_summary.json | /files/mikro2.laz/crs/wkt | PROJCRS["WGS 84 / UTM zone 32N",     BASEGEOGCRS["WGS 84",         DATUM["World Geodetic System 1984",             ELLIP | PROJCRS["WGS 84 / UTM zone 32N",     BASEGEOGCRS["WGS 84",         ENSEMBLE["World Geodetic System 1984 ensemble",       | fix 2 |
| c_tiles_disjoint | collection_summary.json | /files/d1.laz/crs/input | PROJCS["WGS 84 / UTM zone 32N",GEOGCS["WGS 84",DATUM["WGS_1984",SPHEROID["WGS 84",6378137,298.257223563,AUTHORITY["EPSG" | EPSG:32632 | fix 2 |
| c_tiles_disjoint | collection_summary.json | /files/d1.laz/crs/wkt | PROJCRS["WGS 84 / UTM zone 32N",     BASEGEOGCRS["WGS 84",         DATUM["World Geodetic System 1984",             ELLIP | PROJCRS["WGS 84 / UTM zone 32N",     BASEGEOGCRS["WGS 84",         ENSEMBLE["World Geodetic System 1984 ensemble",       | fix 2 |
| m_micro | micro.json | /before_standardization/crs | {"input":[["PROJCS[\"WGS 84 / UTM zone 32N\",GEOGCS[\"WGS 84\",DATUM[\"WGS_1984\",SPHEROID[\"WGS 84\",6378137,298.257223 | {"input":[["EPSG:32632"]],"wkt":[["PROJCRS[\"WGS 84 / UTM zone 32N\",\n    BASEGEOGCRS[\"WGS 84\",\n        ENSEMBLE[\"W | fix 2 |
| m_micro | micro.json | /after_standardization/crs | {"input":[["PROJCS[\"WGS 84 / UTM zone 32N\",GEOGCS[\"WGS 84\",DATUM[\"WGS_1984\",SPHEROID[\"WGS 84\",6378137,298.257223 | {"input":[["EPSG:32632"]],"wkt":[["PROJCRS[\"WGS 84 / UTM zone 32N\",\n    BASEGEOGCRS[\"WGS 84\",\n        ENSEMBLE[\"W | fix 2 |
| m_micro | micro.laz | header.global_encoding | 16 | 17 | fix 7 (3DT-2840/1972) |
| m_micro | micro.laz | header.generating_software | rlas R package | 3Dtrees pc-standard 1.3.0 | fix 7 (3DT-2840/1972) |
| m_micro | micro.laz | vlr LASF_Projection/2112 | (0, 'by LAStools of rapidlasso GmbH', b'PROJCS["WGS 84 / UTM zone 32N",GEOGCS["WGS 84",DATUM["WGS_1984",SPHEROID["WGS 84 | (0, 'OGC WKT coordinate system', b'PROJCS["WGS 84 / UTM zone 32N",GEOGCS["WGS 84",DATUM["WGS_1984",SPHEROID["WGS 84",637 | fix 7 (3DT-2840/1972) |
| m_micro | micro.laz | point records |  | 104 records differ; by dimension: {'scan_angle': 104} | fix 7 (3DT-2840/1972) |
| m_micro | micro.log.jsonl | log messages (excluding las_check diagnostics) | [] | [('WARN', 'Dropped the VLR LASF_Projection/2112 ("OGC Transformation Record").'), ('WARN', 'Dropped the VLR liblas/2112  | fix 7 |
| m_mikro | mikro.json | /before_standardization/crs | {"input":[["PROJCS[\"WGS 84 / UTM zone 32N\",GEOGCS[\"WGS 84\",DATUM[\"WGS_1984\",SPHEROID[\"WGS 84\",6378137,298.257223 | {"input":[["EPSG:32632"]],"wkt":[["PROJCRS[\"WGS 84 / UTM zone 32N\",\n    BASEGEOGCRS[\"WGS 84\",\n        ENSEMBLE[\"W | fix 2 |
| m_mikro | mikro.json | /after_standardization/crs | {"input":[["PROJCS[\"WGS 84 / UTM zone 32N\",GEOGCS[\"WGS 84\",DATUM[\"WGS_1984\",SPHEROID[\"WGS 84\",6378137,298.257223 | {"input":[["EPSG:32632"]],"wkt":[["PROJCRS[\"WGS 84 / UTM zone 32N\",\n    BASEGEOGCRS[\"WGS 84\",\n        ENSEMBLE[\"W | fix 2 |
| m_mikro | mikro.laz | header.global_encoding | 16 | 17 | fix 7 (3DT-2840/1972) |
| m_mikro | mikro.laz | header.generating_software | rlas R package | 3Dtrees pc-standard 1.3.0 | fix 7 (3DT-2840/1972) |
| m_mikro | mikro.laz | vlr LASF_Projection/2112 | (0, 'by LAStools of rapidlasso GmbH', b'PROJCS["WGS 84 / UTM zone 32N",GEOGCS["WGS 84",DATUM["WGS_1984",SPHEROID["WGS 84 | (0, 'OGC WKT coordinate system', b'PROJCS["WGS 84 / UTM zone 32N",GEOGCS["WGS 84",DATUM["WGS_1984",SPHEROID["WGS 84",637 | fix 7 (3DT-2840/1972) |
| m_mikro | mikro.laz | point records |  | 4217 records differ; by dimension: {'scan_angle': 4217} | fix 7 (3DT-2840/1972) |
| m_mikro | mikro.log.jsonl | log messages (excluding las_check diagnostics) | [] | [('WARN', 'Dropped the VLR LASF_Projection/2112 ("OGC Transformation Record").'), ('WARN', 'Dropped the VLR liblas/2112  | fix 7 |
| m_mikro2 | mikro2.json | /before_standardization/crs | {"input":[["PROJCS[\"WGS 84 / UTM zone 32N\",GEOGCS[\"WGS 84\",DATUM[\"WGS_1984\",SPHEROID[\"WGS 84\",6378137,298.257223 | {"input":[["EPSG:32632"]],"wkt":[["PROJCRS[\"WGS 84 / UTM zone 32N\",\n    BASEGEOGCRS[\"WGS 84\",\n        ENSEMBLE[\"W | fix 2 |
| m_mikro2 | mikro2.json | /after_standardization/crs | {"input":[["PROJCS[\"WGS 84 / UTM zone 32N\",GEOGCS[\"WGS 84\",DATUM[\"WGS_1984\",SPHEROID[\"WGS 84\",6378137,298.257223 | {"input":[["EPSG:32632"]],"wkt":[["PROJCRS[\"WGS 84 / UTM zone 32N\",\n    BASEGEOGCRS[\"WGS 84\",\n        ENSEMBLE[\"W | fix 2 |
| m_mikro2 | mikro2.laz | header.global_encoding | 16 | 17 | fix 7 (3DT-2840/1972) |
| m_mikro2 | mikro2.laz | header.generating_software | rlas R package | 3Dtrees pc-standard 1.3.0 | fix 7 (3DT-2840/1972) |
| m_mikro2 | mikro2.laz | vlr LASF_Projection/2112 | (0, 'by LAStools of rapidlasso GmbH', b'PROJCS["WGS 84 / UTM zone 32N",GEOGCS["WGS 84",DATUM["WGS_1984",SPHEROID["WGS 84 | (0, 'OGC WKT coordinate system', b'PROJCS["WGS 84 / UTM zone 32N",GEOGCS["WGS 84",DATUM["WGS_1984",SPHEROID["WGS 84",637 | fix 7 (3DT-2840/1972) |
| m_mikro2 | mikro2.laz | point records |  | 813 records differ; by dimension: {'scan_angle': 813} | fix 7 (3DT-2840/1972) |
| m_mikro2 | mikro2.log.jsonl | log messages (excluding las_check diagnostics) | [] | [('WARN', 'Dropped the VLR LASF_Projection/2112 ("OGC Transformation Record").'), ('WARN', 'Dropped the VLR liblas/2112  | fix 7 |
| m_mikro2_no_crs | mikro2_no_crs.json | /after_standardization/bbox/xmin | 0 | 416959.56 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro2_no_crs | mikro2_no_crs.json | /after_standardization/bbox/ymin | 0 | 5347397.73 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro2_no_crs | mikro2_no_crs.json | /after_standardization/bbox/xmax | 5.55 | 416965.11 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro2_no_crs | mikro2_no_crs.json | /after_standardization/bbox/ymax | 9.6 | 5347407.33 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro2_no_crs | mikro2_no_crs.json | /after_standardization/crs | {"input":[["EPSG:4978"]],"wkt":[["GEODCRS[\"WGS 84\",\n    ENSEMBLE[\"World Geodetic System 1984 ensemble\",\n        ME | {"input":[["local"]],"wkt":[["ENGCRS[\"Local coordinates (metres)\",\n    EDATUM[\"Unknown local datum\"],\n    CS[Carte | fix 5 (3DT-663/1293/1262) + fix 2 |
| m_mikro2_no_crs | mikro2_no_crs.json | /after_standardization/dimensions[0]/minimum | 0 | 416959.56 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro2_no_crs | mikro2_no_crs.json | /after_standardization/dimensions[0]/maximum | 5.55 | 416965.11 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro2_no_crs | mikro2_no_crs.json | /after_standardization/dimensions[0]/average | 3.019 | 416962.579 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro2_no_crs | mikro2_no_crs.json | /after_standardization/dimensions[0]/median | 3.365 | 416962.925 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro2_no_crs | mikro2_no_crs.json | /after_standardization/dimensions[0]/sumofvals | 60.38 | 8339251.58 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro2_no_crs | mikro2_no_crs.json | /after_standardization/dimensions[0]/sumofsqvals | 259.7478 | 3477155845804.0854 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro2_no_crs | mikro2_no_crs.json | /after_standardization/dimensions[1]/minimum | 0 | 5347397.73 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro2_no_crs | mikro2_no_crs.json | /after_standardization/dimensions[1]/maximum | 9.6 | 5347407.33 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro2_no_crs | mikro2_no_crs.json | /after_standardization/dimensions[1]/average | 3.1185 | 5347400.8485 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro2_no_crs | mikro2_no_crs.json | /after_standardization/dimensions[1]/median | 1.695 | 5347399.425 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro2_no_crs | mikro2_no_crs.json | /after_standardization/dimensions[1]/stddev | 3.0744 | 3.0747 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro2_no_crs | mikro2_no_crs.json | /after_standardization/dimensions[1]/sumofvals | 62.37 | 106948016.97 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro2_no_crs | mikro2_no_crs.json | /after_standardization/dimensions[1]/sumofsqvals | 374.0849 | 571893916690950 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro2_no_crs | mikro2_no_crs.json | /after_standardization/dimensions[2]/minimum | 0 | 451.39 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro2_no_crs | mikro2_no_crs.json | /after_standardization/dimensions[2]/maximum | 10.54 | 461.93 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro2_no_crs | mikro2_no_crs.json | /after_standardization/dimensions[2]/average | 5.804 | 457.194 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro2_no_crs | mikro2_no_crs.json | /after_standardization/dimensions[2]/median | 5.045 | 456.435 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro2_no_crs | mikro2_no_crs.json | /after_standardization/dimensions[2]/sumofvals | 116.08 | 9143.88 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro2_no_crs | mikro2_no_crs.json | /after_standardization/dimensions[2]/sumofsqvals | 892.6552 | 4180745.9996 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro2_no_crs | mikro2_no_crs.laz | header.mins | [np.float64(0.0), np.float64(0.0), np.float64(0.0)] | [np.float64(416959.56), np.float64(5347397.73), np.float64(451.39)] | fix 5 (3DT-663/1293/1262) + fix 7 (3DT-2840/1972) |
| m_mikro2_no_crs | mikro2_no_crs.laz | header.maxs | [np.float64(5.5499999999883585), np.float64(9.599999999627471), np.float64(10.539999999999964)] | [np.float64(416965.11), np.float64(5347407.33), np.float64(461.93)] | fix 5 (3DT-663/1293/1262) + fix 7 (3DT-2840/1972) |
| m_mikro2_no_crs | mikro2_no_crs.laz | header.global_encoding | 1 | 17 | fix 5 (3DT-663/1293/1262) + fix 7 (3DT-2840/1972) |
| m_mikro2_no_crs | mikro2_no_crs.laz | header.generating_software | rlas R package | 3Dtrees pc-standard 1.3.0 | fix 5 (3DT-663/1293/1262) + fix 7 (3DT-2840/1972) |
| m_mikro2_no_crs | mikro2_no_crs.laz | header.offset_to_point_data | 545 | 694 | fix 5 (3DT-663/1293/1262) + fix 7 (3DT-2840/1972) |
| m_mikro2_no_crs | mikro2_no_crs.laz | vlrs (user_id, record_id) | [('LASF_Projection', 34735)] | [('LASF_Projection', 2112)] | fix 5 (3DT-663/1293/1262) + fix 7 (3DT-2840/1972) |
| m_mikro2_no_crs | mikro2_no_crs.laz | vlr LASF_Projection/34735 | (0, 'by LAStools of rapidlasso GmbH', b'\x01\x00\x01\x00\x00\x00\x01\x00\x00\x0c\x00\x00\x01\x00r\x13') | (0, 'OGC WKT coordinate system', b'LOCAL_CS["Local coordinates (metres)",LOCAL_DATUM["Unknown local datum",32767],UNIT[" | fix 5 (3DT-663/1293/1262) + fix 7 (3DT-2840/1972) |
| m_mikro2_no_crs | mikro2_no_crs.laz | point records |  | 20 records differ; by dimension: {'X': 20, 'Y': 20, 'Z': 20, 'scan_angle': 7} | fix 5 (3DT-663/1293/1262) + fix 7 (3DT-2840/1972) |
| m_mikro2_no_crs | mikro2_no_crs.log.jsonl | log messages (excluding las_check diagnostics) | [('ERROR', 'CRS is not transformable to epsg:4978'), ('WARN', 'Reoffset dataset to 0,0,0, fake-CRS will be set to EPSG:4 | [('WARN', 'No usable CRS: the coordinates are kept unchanged and marked as local (LOCAL_CS, metres).')] | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro_invalid_crs | mikro_invalid_crs.json | /before_standardization/crs | {"input":[["bad"]],"wkt":[["ENGCRS[\"bad\",\n    EDATUM[\"Unknown engineering datum\"],\n    CS[Cartesian,2],\n        A | {"input":[[null]],"wkt":[[null]]} | fix 5 (3DT-663/1293/1262) + fix 2 |
| m_mikro_invalid_crs | mikro_invalid_crs.json | /after_standardization/bbox/xmin | 0 | 416948.12 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro_invalid_crs | mikro_invalid_crs.json | /after_standardization/bbox/ymin | 0 | 5347395.89 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro_invalid_crs | mikro_invalid_crs.json | /after_standardization/bbox/xmax | 17.02 | 416965.14 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro_invalid_crs | mikro_invalid_crs.json | /after_standardization/bbox/ymax | 14.78 | 5347410.67 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro_invalid_crs | mikro_invalid_crs.json | /after_standardization/crs | {"input":[["EPSG:4978"]],"wkt":[["GEODCRS[\"WGS 84\",\n    ENSEMBLE[\"World Geodetic System 1984 ensemble\",\n        ME | {"input":[["local"]],"wkt":[["ENGCRS[\"Local coordinates (metres)\",\n    EDATUM[\"Unknown local datum\"],\n    CS[Carte | fix 5 (3DT-663/1293/1262) + fix 2 |
| m_mikro_invalid_crs | mikro_invalid_crs.json | /after_standardization/dimensions[0]/minimum | 0 | 416948.12 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro_invalid_crs | mikro_invalid_crs.json | /after_standardization/dimensions[0]/maximum | 17.02 | 416965.14 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro_invalid_crs | mikro_invalid_crs.json | /after_standardization/dimensions[0]/average | 6.2393 | 416954.3593 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro_invalid_crs | mikro_invalid_crs.json | /after_standardization/dimensions[0]/median | 4.41 | 416952.53 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro_invalid_crs | mikro_invalid_crs.json | /after_standardization/dimensions[0]/sumofvals | 80592.62 | 5385799458.66 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro_invalid_crs | mikro_invalid_crs.json | /after_standardization/dimensions[0]/sumofsqvals | 843346.3194 | 2245632562770046 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro_invalid_crs | mikro_invalid_crs.json | /after_standardization/dimensions[1]/minimum | 0 | 5347395.89 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro_invalid_crs | mikro_invalid_crs.json | /after_standardization/dimensions[1]/maximum | 14.78 | 5347410.67 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro_invalid_crs | mikro_invalid_crs.json | /after_standardization/dimensions[1]/average | 2.7532 | 5347398.6432 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro_invalid_crs | mikro_invalid_crs.json | /after_standardization/dimensions[1]/median | 1.59 | 5347397.48 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro_invalid_crs | mikro_invalid_crs.json | /after_standardization/dimensions[1]/stddev | 3.1734 | 3.1747 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro_invalid_crs | mikro_invalid_crs.json | /after_standardization/dimensions[1]/sumofvals | 35563.66 | 69072348274.79 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro_invalid_crs | mikro_invalid_crs.json | /after_standardization/dimensions[1]/sumofsqvals | 227982.7618 | 3.693573814504579e+17 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro_invalid_crs | mikro_invalid_crs.json | /after_standardization/dimensions[2]/minimum | 0 | 446 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro_invalid_crs | mikro_invalid_crs.json | /after_standardization/dimensions[2]/maximum | 38.24 | 484.24 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro_invalid_crs | mikro_invalid_crs.json | /after_standardization/dimensions[2]/average | 24.2488 | 470.2488 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro_invalid_crs | mikro_invalid_crs.json | /after_standardization/dimensions[2]/median | 22.8 | 468.8 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro_invalid_crs | mikro_invalid_crs.json | /after_standardization/dimensions[2]/sumofvals | 313221.81 | 6074203.81 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro_invalid_crs | mikro_invalid_crs.json | /after_standardization/dimensions[2]/sumofsqvals | 8626615.7121 | 2857418442.2321 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro_invalid_crs | mikro_invalid_crs.laz | header.mins | [np.float64(0.0), np.float64(0.0), np.float64(0.0)] | [np.float64(416948.12), np.float64(5347395.89), np.float64(446.0)] | fix 5 (3DT-663/1293/1262) + fix 7 (3DT-2840/1972) |
| m_mikro_invalid_crs | mikro_invalid_crs.laz | header.maxs | [np.float64(17.020000000018626), np.float64(14.78000000026077), np.float64(38.24)] | [np.float64(416965.14), np.float64(5347410.67), np.float64(484.24)] | fix 5 (3DT-663/1293/1262) + fix 7 (3DT-2840/1972) |
| m_mikro_invalid_crs | mikro_invalid_crs.laz | header.global_encoding | 16 | 17 | fix 5 (3DT-663/1293/1262) + fix 7 (3DT-2840/1972) |
| m_mikro_invalid_crs | mikro_invalid_crs.laz | header.generating_software | rlas R package | 3Dtrees pc-standard 1.3.0 | fix 5 (3DT-663/1293/1262) + fix 7 (3DT-2840/1972) |
| m_mikro_invalid_crs | mikro_invalid_crs.laz | header.offset_to_point_data | 1631 | 694 | fix 5 (3DT-663/1293/1262) + fix 7 (3DT-2840/1972) |
| m_mikro_invalid_crs | mikro_invalid_crs.laz | vlr LASF_Projection/2112 | (0, 'by LAStools of rapidlasso GmbH', b'GEODCRS["WGS 84",\n    ENSEMBLE["World Geodetic System 1984 ensemble",\n         | (0, 'OGC WKT coordinate system', b'LOCAL_CS["Local coordinates (metres)",LOCAL_DATUM["Unknown local datum",32767],UNIT[" | fix 5 (3DT-663/1293/1262) + fix 7 (3DT-2840/1972) |
| m_mikro_invalid_crs | mikro_invalid_crs.laz | point records |  | 12917 records differ; by dimension: {'X': 12917, 'Y': 12917, 'Z': 12917, 'scan_angle': 4217} | fix 5 (3DT-663/1293/1262) + fix 7 (3DT-2840/1972) |
| m_mikro_invalid_crs | mikro_invalid_crs.log.jsonl | log messages (excluding las_check diagnostics) | [('INFO', 'CRS is not NA: FALSE'), ('ERROR', 'Error in transforming CRS: OGRCreateCoordinateTransformation(): transforma | [('WARN', 'CRS bad not usable: The header bounds cannot be transformed from bad to WGS 84 (Error creating Transformer fr | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 |
| m_mikro_no_crs | mikro_no_crs.json | /after_standardization/bbox/xmin | 0 | 416948.67 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro_no_crs | mikro_no_crs.json | /after_standardization/bbox/ymin | 0 | 5347396.16 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro_no_crs | mikro_no_crs.json | /after_standardization/bbox/xmax | 4.56 | 416953.23 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro_no_crs | mikro_no_crs.json | /after_standardization/bbox/ymax | 3.14 | 5347399.3 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro_no_crs | mikro_no_crs.json | /after_standardization/crs | {"input":[["EPSG:4978"]],"wkt":[["GEODCRS[\"WGS 84\",\n    ENSEMBLE[\"World Geodetic System 1984 ensemble\",\n        ME | {"input":[["local"]],"wkt":[["ENGCRS[\"Local coordinates (metres)\",\n    EDATUM[\"Unknown local datum\"],\n    CS[Carte | fix 5 (3DT-663/1293/1262) + fix 2 |
| m_mikro_no_crs | mikro_no_crs.json | /after_standardization/dimensions[0]/minimum | 0 | 416948.67 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro_no_crs | mikro_no_crs.json | /after_standardization/dimensions[0]/maximum | 4.56 | 416953.23 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro_no_crs | mikro_no_crs.json | /after_standardization/dimensions[0]/average | 2.5335 | 416951.2035 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro_no_crs | mikro_no_crs.json | /after_standardization/dimensions[0]/median | 2.97 | 416951.64 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro_no_crs | mikro_no_crs.json | /after_standardization/dimensions[0]/sumofvals | 50.67 | 8339024.07 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro_no_crs | mikro_no_crs.json | /after_standardization/dimensions[0]/sumofsqvals | 164.2987 | 3476966122037.8945 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro_no_crs | mikro_no_crs.json | /after_standardization/dimensions[1]/minimum | 0 | 5347396.16 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro_no_crs | mikro_no_crs.json | /after_standardization/dimensions[1]/maximum | 3.14 | 5347399.3 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro_no_crs | mikro_no_crs.json | /after_standardization/dimensions[1]/average | 1.8885 | 5347398.0485 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro_no_crs | mikro_no_crs.json | /after_standardization/dimensions[1]/median | 2.075 | 5347398.235 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro_no_crs | mikro_no_crs.json | /after_standardization/dimensions[1]/stddev | 0.9336 | 0.9319 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro_no_crs | mikro_no_crs.json | /after_standardization/dimensions[1]/sumofvals | 37.77 | 106947960.97 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro_no_crs | mikro_no_crs.json | /after_standardization/dimensions[1]/sumofsqvals | 87.8903 | 571893317782048.8 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro_no_crs | mikro_no_crs.json | /after_standardization/dimensions[2]/minimum | 0 | 450.02 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro_no_crs | mikro_no_crs.json | /after_standardization/dimensions[2]/maximum | 6.63 | 456.65 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro_no_crs | mikro_no_crs.json | /after_standardization/dimensions[2]/average | 1.704 | 451.724 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro_no_crs | mikro_no_crs.json | /after_standardization/dimensions[2]/median | 0.315 | 450.335 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro_no_crs | mikro_no_crs.json | /after_standardization/dimensions[2]/sumofvals | 34.08 | 9034.48 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro_no_crs | mikro_no_crs.json | /after_standardization/dimensions[2]/sumofsqvals | 189.9842 | 4081223.3554 | fix 5 (3DT-663/1293/1262) + fix 7 |
| m_mikro_no_crs | mikro_no_crs.laz | header.mins | [np.float64(0.0), np.float64(0.0), np.float64(0.0)] | [np.float64(416948.67), np.float64(5347396.16), np.float64(450.02)] | fix 5 (3DT-663/1293/1262) + fix 7 (3DT-2840/1972) |
| m_mikro_no_crs | mikro_no_crs.laz | header.maxs | [np.float64(4.559999999997672), np.float64(3.139999999664724), np.float64(6.6299999999999955)] | [np.float64(416953.23), np.float64(5347399.3), np.float64(456.65)] | fix 5 (3DT-663/1293/1262) + fix 7 (3DT-2840/1972) |
| m_mikro_no_crs | mikro_no_crs.laz | header.global_encoding | 1 | 17 | fix 5 (3DT-663/1293/1262) + fix 7 (3DT-2840/1972) |
| m_mikro_no_crs | mikro_no_crs.laz | header.generating_software | rlas R package | 3Dtrees pc-standard 1.3.0 | fix 5 (3DT-663/1293/1262) + fix 7 (3DT-2840/1972) |
| m_mikro_no_crs | mikro_no_crs.laz | header.offset_to_point_data | 545 | 694 | fix 5 (3DT-663/1293/1262) + fix 7 (3DT-2840/1972) |
| m_mikro_no_crs | mikro_no_crs.laz | vlrs (user_id, record_id) | [('LASF_Projection', 34735)] | [('LASF_Projection', 2112)] | fix 5 (3DT-663/1293/1262) + fix 7 (3DT-2840/1972) |
| m_mikro_no_crs | mikro_no_crs.laz | vlr LASF_Projection/34735 | (0, 'by LAStools of rapidlasso GmbH', b'\x01\x00\x01\x00\x00\x00\x01\x00\x00\x0c\x00\x00\x01\x00r\x13') | (0, 'OGC WKT coordinate system', b'LOCAL_CS["Local coordinates (metres)",LOCAL_DATUM["Unknown local datum",32767],UNIT[" | fix 5 (3DT-663/1293/1262) + fix 7 (3DT-2840/1972) |
| m_mikro_no_crs | mikro_no_crs.laz | point records |  | 20 records differ; by dimension: {'X': 20, 'Y': 20, 'Z': 20, 'scan_angle': 8} | fix 5 (3DT-663/1293/1262) + fix 7 (3DT-2840/1972) |
| m_mikro_no_crs | mikro_no_crs.log.jsonl | log messages (excluding las_check diagnostics) | [('ERROR', 'CRS is not transformable to epsg:4978'), ('WARN', 'Reoffset dataset to 0,0,0, fake-CRS will be set to EPSG:4 | [('WARN', 'No usable CRS: the coordinates are kept unchanged and marked as local (LOCAL_CS, metres).')] | fix 5 (3DT-663/1293/1262) + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04_convex_hull_wgs84.GeoJSON | (file) | absent | present | fix 2 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /before_standardization/crs | {"input":[[null]],"wkt":[[null]]} | {"input":[["EPSG:25832"]],"wkt":[["PROJCRS[\"ETRS89 / UTM zone 32N\",\n    BASEGEOGCRS[\"ETRS89\",\n        ENSEMBLE[\"E | fix 2 + fix 2 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/bbox/xmin | 0 | 476589.6292 | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/bbox/ymin | 0 | 5428873.524 | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/bbox/xmax | 372.4992 | 476962.1285 | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/bbox/ymax | 426.3127 | 5429299.8367 | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/crs | {"input":[["EPSG:4978"]],"wkt":[["GEODCRS[\"WGS 84\",\n    ENSEMBLE[\"World Geodetic System 1984 ensemble\",\n        ME | {"input":[["EPSG:25832"]],"wkt":[["PROJCRS[\"ETRS89 / UTM zone 32N\",\n    BASEGEOGCRS[\"ETRS89\",\n        ENSEMBLE[\"E | fix 2 + fix 2 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions (length) | 19 | 21 | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[0]/minimum | 0 | 476589.6292 | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[0]/maximum | 372.4992 | 476962.1285 | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[0]/average | 191.3142 | 476780.9435 | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[0]/sumofvals | 9982686612.2418 | 24878206973520.383 | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[0]/sumofsqvals | 2052210588734.0361 | 1.1861455135036885e+19 | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[1]/minimum | 0 | 5428873.524 | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[1]/maximum | 426.3127 | 5429299.8367 | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[1]/average | 186.324 | 5429059.848 | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[1]/sumofvals | 9722300315.2004 | 283285807498699.5 | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[1]/sumofsqvals | 2008633701020.5908 | 1.5379756032020573e+21 | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[2]/minimum | 0 | 235.5145 | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[2]/maximum | 105.3642 | 340.8787 | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[2]/average | 42.5273 | 278.0418 | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[2]/sumofvals | 2219053932.3905 | 14508090557.119 | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[2]/sumofsqvals | 114420992255.6777 | 4053906063130.2637 | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[10]/name | Synthetic_flag | ScannerChannel | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[10]/minimum | None | 0 | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[10]/maximum | None | 0 | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[10]/average | None | 0 | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[10]/stddev | None | 0 | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[10]/sumofvals | None | 0 | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[10]/sumofsqvals | None | 0 | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[10]/n | None | 52179533 | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[11]/name | Keypoint_flag | Synthetic_flag | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[12]/name | Withheld_flag | Keypoint_flag | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[13]/name | ScanAngleRank | Withheld_flag | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[13]/minimum | -93 | None | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[13]/maximum | 93 | None | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[13]/average | 0.5083 | None | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[13]/stddev | 38.1706 | None | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[13]/sumofvals | 26523014 | None | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[13]/sumofsqvals | 76038616642 | None | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[13]/n | 52179533 | None | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[14]/name | UserData | Overlap_flag | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[14]/minimum | 0 | None | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[14]/maximum | 0 | None | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[14]/average | 0 | None | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[14]/stddev | 0 | None | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[14]/sumofvals | 0 | None | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[14]/sumofsqvals | 0 | None | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[14]/n | 52179533 | None | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[15]/name | PointSourceID | ScanAngle | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[15]/minimum | 1 | -93 | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[15]/maximum | 25 | 93 | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[15]/average | 12.0015 | 0.5083 | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[15]/stddev | 6.6129 | 38.1706 | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[15]/sumofvals | 626231074 | 26523004.4297 | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[15]/sumofsqvals | 9797523856 | 76038617348.542 | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[16]/name | Amplitude | UserData | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[16]/minimum | 2.42 | 0 | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[16]/maximum | 31.58 | 0 | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[16]/average | 12.5757 | 0 | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[16]/stddev | 4.0718 | 0 | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[16]/sumofvals | 656195262.13 | 0 | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[16]/sumofsqvals | 9117226044.2749 | 0 | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[17]/name | Reflectance | PointSourceID | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[17]/minimum | -19.6 | 1 | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[17]/maximum | 9.22 | 25 | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[17]/average | -9.9406 | 12.0015 | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[17]/stddev | 3.6861 | 6.6129 | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[17]/sumofvals | -518695847.84 | 626231074 | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[17]/sumofsqvals | 5865126857.2442 | 9797523856 | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[18]/name | Deviation | Amplitude | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[18]/nulls | 2920 | 0 | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[18]/minimum | 0 | 2.42 | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[18]/maximum | 216 | 31.58 | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[18]/average | 11.8492 | 12.5757 | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[18]/stddev | 15.2373 | 4.0718 | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[18]/sumofvals | 618248966 | 656195262.13 | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[18]/sumofsqvals | 19439838310 | 9117226044.2749 | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.json | /after_standardization/dimensions[18]/n | 52176613 | 52179533 | fix 2 + fix 7 |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.laz | header.version | 1.2 | 1.4 | fix 2 + fix 7 (3DT-2840/1972) |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.laz | header.point_format | 1 | 6 | fix 2 + fix 7 (3DT-2840/1972) |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.laz | header.point_record_length | 46 | 36 | fix 2 + fix 7 (3DT-2840/1972) |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.laz | header.mins | [np.float64(0.0), np.float64(5368709.12), np.float64(0.0)] | [np.float64(476589.62925), np.float64(5428873.524), np.float64(235.5145)] | fix 2 + fix 7 (3DT-2840/1972) |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.laz | header.maxs | [np.float64(372.4992499999935), np.float64(5369135.43275), np.float64(105.36425)] | [np.float64(476962.1285), np.float64(5429299.83675), np.float64(340.87874999999997)] | fix 2 + fix 7 (3DT-2840/1972) |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.laz | header.number_of_points_by_return | [np.uint64(26077323), np.uint64(16247996), np.uint64(7515425), np.uint64(2018730), np.uint64(297767), np.uint64(0), np.u | [np.uint64(26077323), np.uint64(16247996), np.uint64(7515425), np.uint64(2018730), np.uint64(297767), np.uint64(22292),  | fix 2 + fix 7 (3DT-2840/1972) |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.laz | header.global_encoding | 0 | 16 | fix 2 + fix 7 (3DT-2840/1972) |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.laz | header.generating_software | rlas R package | 3Dtrees pc-standard 1.3.0 | fix 2 + fix 7 (3DT-2840/1972) |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.laz | header.offset_to_point_data | 2233 | 1792 | fix 2 + fix 7 (3DT-2840/1972) |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.laz | header.extra_dims | [('Amplitude', 'float64'), ('Reflectance', 'float64'), ('Deviation', 'uint16')] | [('Amplitude', 'uint16'), ('Reflectance', 'int16'), ('Deviation', 'uint16')] | fix 2 + fix 7 (3DT-2840/1972) |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.laz | header.legacy_point_count | 52179533 | 0 | fix 2 + fix 7 (3DT-2840/1972) |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.laz | header.legacy_by_return | [26077323, 16247996, 7515425, 2018730, 297767] | [0, 0, 0, 0, 0] | fix 2 + fix 7 (3DT-2840/1972) |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.laz | vlrs (user_id, record_id) | [('LASF_Projection', 34735), ('LASF_Projection', 34736), ('LASF_Projection', 34737), ('LASF_Projection', 2112), ('LASF_S | [('LASF_Spec', 4), ('LASF_Projection', 2112)] | fix 2 + fix 7 (3DT-2840/1972) |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.laz | vlr LASF_Projection/34735 | (0, 'by LAStools of rapidlasso GmbH', b'\x01\x00\x01\x00\x00\x00\x19\x00\x00\x04\x00\x00\x01\x00\x01\x00\x01\x04\x00\x00 | (0, 'Extra bytes', b"\x00\x00\x03\x0fAmplitude\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x | fix 2 + fix 7 (3DT-2840/1972) |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.laz | vlr LASF_Projection/34736 | (0, 'by LAStools of rapidlasso GmbH', b'\x00\x00\x00@\xa6TXA\xa8\xf9\xeb\x94\x1d\xa4r@\x00\x00\x00\x00\x00\x00\x00\x00\x | (0, 'OGC WKT coordinate system', b'PROJCS["ETRS89 / UTM zone 32N",GEOGCS["ETRS89",DATUM["European_Terrestrial_Reference_ | fix 2 + fix 7 (3DT-2840/1972) |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.laz | points | 2000000 x 46 B | 2000000 x 36 B | fix 2 + fix 7 (3DT-2840/1972) |
| r_uls_off_52M_pf1 | ULS-off_BR01_2019-12-04.log.jsonl | log messages (excluding las_check diagnostics) | [('INFO', 'CRS is not NA: TRUE'), ('WARN', 'CRS is NA'), ('ERROR', 'CRS is not transformable to epsg:4978'), ('WARN', 'R | [('INFO', 'CRS is not NA: FALSE'), ('INFO', 'CRS is transformable to 4978: TRUE'), ('INFO', 'Centroid is within land are | fix 2 + fix 7 |
| r_uls_off_62M_pf6 | ULS-off_BR01_2020-03-27.json | /before_standardization/crs | {"input":[["PROJCS[\"ETRS89 / UTM zone 32N\",GEOGCS[\"ETRS89 / UTM zone 32N\",DATUM[\"ETRS89\",SPHEROID[\"GRS 1980\",637 | {"input":[["EPSG:25832"]],"wkt":[["PROJCRS[\"ETRS89 / UTM zone 32N\",\n    BASEGEOGCRS[\"ETRS89\",\n        ENSEMBLE[\"E | fix 2 |
| r_uls_off_62M_pf6 | ULS-off_BR01_2020-03-27.json | /after_standardization/crs | {"input":[["PROJCS[\"ETRS89 / UTM zone 32N\",GEOGCS[\"ETRS89 / UTM zone 32N\",DATUM[\"ETRS89\",SPHEROID[\"GRS 1980\",637 | {"input":[["EPSG:25832"]],"wkt":[["PROJCRS[\"ETRS89 / UTM zone 32N\",\n    BASEGEOGCRS[\"ETRS89\",\n        ENSEMBLE[\"E | fix 2 |
| r_uls_off_62M_pf6 | ULS-off_BR01_2020-03-27.laz | header.point_record_length | 48 | 36 | fix 7 (3DT-2840/1972) |
| r_uls_off_62M_pf6 | ULS-off_BR01_2020-03-27.laz | header.generating_software | rlas R package | 3Dtrees pc-standard 1.3.0 | fix 7 (3DT-2840/1972) |
| r_uls_off_62M_pf6 | ULS-off_BR01_2020-03-27.laz | header.offset_to_point_data | 2375 | 1792 | fix 7 (3DT-2840/1972) |
| r_uls_off_62M_pf6 | ULS-off_BR01_2020-03-27.laz | header.extra_dims | [('Amplitude', 'float64'), ('Reflectance', 'float64'), ('Deviation', 'uint16')] | [('Amplitude', 'uint16'), ('Reflectance', 'int16'), ('Deviation', 'uint16')] | fix 7 (3DT-2840/1972) |
| r_uls_off_62M_pf6 | ULS-off_BR01_2020-03-27.laz | vlrs (user_id, record_id) | [('LASF_Projection', 34735), ('LASF_Projection', 34736), ('LASF_Projection', 34737), ('LASF_Projection', 2112), ('LASF_S | [('LASF_Spec', 4), ('LASF_Projection', 2112)] | fix 7 (3DT-2840/1972) |
| r_uls_off_62M_pf6 | ULS-off_BR01_2020-03-27.laz | vlr LASF_Projection/34735 | (0, 'by LAStools of rapidlasso GmbH', b'\x01\x00\x01\x00\x00\x00\x19\x00\x00\x04\x00\x00\x01\x00\x01\x00\x01\x04\x00\x00 | (0, 'Extra bytes', b"\x00\x00\x03\x0fAmplitude\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x | fix 7 (3DT-2840/1972) |
| r_uls_off_62M_pf6 | ULS-off_BR01_2020-03-27.laz | vlr LASF_Projection/34736 | (0, 'by LAStools of rapidlasso GmbH', b'\x00\x00\x00@\xa6TXA\xa8\xf9\xeb\x94\x1d\xa4r@\x00\x00\x00\x00\x00\x00\x00\x00\x | (0, 'OGC WKT coordinate system', b'PROJCS["ETRS89 / UTM zone 32N",GEOGCS["ETRS89",DATUM["European_Terrestrial_Reference_ | fix 7 (3DT-2840/1972) |
| r_uls_off_62M_pf6 | ULS-off_BR01_2020-03-27.laz | points | 2000000 x 48 B | 2000000 x 36 B | fix 7 (3DT-2840/1972) |
| r_uls_off_62M_pf6 | ULS-off_BR01_2020-03-27.log.jsonl | log messages (excluding las_check diagnostics) | [] | [('WARN', 'Dropped the VLR LASF_Projection/34735 ("GeoKeyDirectoryTag (mandatory)").'), ('WARN', 'Dropped the VLR LASF_P | fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12_convex_hull_wgs84.GeoJSON | (file) | absent | present | fix 2 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /before_standardization/crs | {"input":[[null]],"wkt":[[null]]} | {"input":[["EPSG:25832"]],"wkt":[["PROJCRS[\"ETRS89 / UTM zone 32N\",\n    BASEGEOGCRS[\"ETRS89\",\n        ENSEMBLE[\"E | fix 2 + fix 2 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/bbox/xmin | 0 | 476530.6042 | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/bbox/ymin | 0 | 5428816.1288 | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/bbox/xmax | 476.6738 | 477007.278 | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/bbox/ymax | 522.5082 | 5429338.637 | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/crs | {"input":[["EPSG:4978"]],"wkt":[["GEODCRS[\"WGS 84\",\n    ENSEMBLE[\"World Geodetic System 1984 ensemble\",\n        ME | {"input":[["EPSG:25832"]],"wkt":[["PROJCRS[\"ETRS89 / UTM zone 32N\",\n    BASEGEOGCRS[\"ETRS89\",\n        ENSEMBLE[\"E | fix 2 + fix 2 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions (length) | 19 | 21 | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[0]/minimum | 0 | 476530.6042 | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[0]/maximum | 476.6738 | 477007.278 | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[0]/average | 250.2219 | 476780.8261 | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[0]/sumofvals | 9863904577.7357 | 18795000061862.81 | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[0]/sumofsqvals | 2601324454525.157 | 8.961095790091423e+18 | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[1]/minimum | 0 | 5428816.1288 | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[1]/maximum | 522.5082 | 5429338.637 | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[1]/average | 246.3587 | 5429062.4875 | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[1]/stddev | 68.4752 | 68.4751 | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[1]/sumofvals | 9711616349.2961 | 214017058137019.28 | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[1]/sumofsqvals | 2577378797364.1177 | 1.1619119821987288e+21 | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[2]/minimum | 0 | 204.5118 | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[2]/maximum | 207.1363 | 411.648 | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[2]/average | 77.8868 | 282.3985 | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[2]/sumofvals | 3070345241.356 | 11132327064.2467 | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[2]/sumofsqvals | 257527608484.271 | 3162140976379.626 | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[10]/name | Synthetic_flag | ScannerChannel | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[10]/minimum | None | 0 | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[10]/maximum | None | 0 | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[10]/average | None | 0 | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[10]/stddev | None | 0 | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[10]/sumofvals | None | 0 | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[10]/sumofsqvals | None | 0 | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[10]/n | None | 39420629 | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[11]/name | Keypoint_flag | Synthetic_flag | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[12]/name | Withheld_flag | Keypoint_flag | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[13]/name | ScanAngleRank | Withheld_flag | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[13]/minimum | -93 | None | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[13]/maximum | 99 | None | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[13]/average | 0.0799 | None | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[13]/stddev | 41.9104 | None | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[13]/sumofvals | 3148863 | None | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[13]/sumofsqvals | 69241792783 | None | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[13]/n | 39420629 | None | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[14]/name | UserData | Overlap_flag | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[14]/minimum | 0 | None | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[14]/maximum | 0 | None | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[14]/average | 0 | None | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[14]/stddev | 0 | None | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[14]/sumofvals | 0 | None | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[14]/sumofsqvals | 0 | None | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[14]/n | 39420629 | None | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[15]/name | PointSourceID | ScanAngle | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[15]/minimum | 1 | -93 | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[15]/maximum | 43 | 99 | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[15]/average | 24.618 | 0.0799 | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[15]/stddev | 13.4996 | 41.9104 | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[15]/sumofvals | 970455389 | 3148857.7555 | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[15]/sumofsqvals | 31074613423 | 69241790669.691 | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[16]/name | Amplitude | UserData | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[16]/minimum | 2.22 | 0 | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[16]/maximum | 30.16 | 0 | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[16]/average | 14.2565 | 0 | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[16]/stddev | 4.0039 | 0 | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[16]/sumofvals | 562000258.74 | 0 | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[16]/sumofsqvals | 8644127710.3478 | 0 | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[17]/name | Reflectance | PointSourceID | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[17]/minimum | -18.86 | 1 | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[17]/maximum | 9.92 | 43 | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[17]/average | -6.3761 | 24.618 | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[17]/stddev | 3.1515 | 13.4996 | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[17]/sumofvals | -251351438.91 | 970455389 | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[17]/sumofsqvals | 1994178490.6305 | 31074613423 | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[18]/name | Deviation | Amplitude | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[18]/nulls | 1576 | 0 | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[18]/minimum | 0 | 2.22 | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[18]/maximum | 199 | 30.16 | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[18]/average | 10.8569 | 14.2565 | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[18]/stddev | 13.8371 | 4.0039 | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[18]/sumofvals | 427967135 | 562000258.74 | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[18]/sumofsqvals | 12193768675 | 8644127710.3478 | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.json | /after_standardization/dimensions[18]/n | 39419053 | 39420629 | fix 2 + fix 7 |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.laz | header.version | 1.2 | 1.4 | fix 2 + fix 7 (3DT-2840/1972) |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.laz | header.point_format | 1 | 6 | fix 2 + fix 7 (3DT-2840/1972) |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.laz | header.point_record_length | 46 | 36 | fix 2 + fix 7 (3DT-2840/1972) |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.laz | header.mins | [np.float64(0.0), np.float64(5368709.12), np.float64(0.0)] | [np.float64(476530.60425), np.float64(5428816.12875), np.float64(204.51175)] | fix 2 + fix 7 (3DT-2840/1972) |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.laz | header.maxs | [np.float64(476.6737500000163), np.float64(5369231.62825), np.float64(207.13625)] | [np.float64(477007.278), np.float64(5429338.637), np.float64(411.648)] | fix 2 + fix 7 (3DT-2840/1972) |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.laz | header.number_of_points_by_return | [np.uint64(29571883), np.uint64(8216115), np.uint64(1475697), np.uint64(148557), np.uint64(8172), np.uint64(0), np.uint6 | [np.uint64(29571883), np.uint64(8216115), np.uint64(1475697), np.uint64(148557), np.uint64(8172), np.uint64(205), np.uin | fix 2 + fix 7 (3DT-2840/1972) |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.laz | header.global_encoding | 0 | 16 | fix 2 + fix 7 (3DT-2840/1972) |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.laz | header.generating_software | rlas R package | 3Dtrees pc-standard 1.3.0 | fix 2 + fix 7 (3DT-2840/1972) |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.laz | header.offset_to_point_data | 2233 | 1792 | fix 2 + fix 7 (3DT-2840/1972) |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.laz | header.extra_dims | [('Amplitude', 'float64'), ('Reflectance', 'float64'), ('Deviation', 'uint16')] | [('Amplitude', 'uint16'), ('Reflectance', 'int16'), ('Deviation', 'uint16')] | fix 2 + fix 7 (3DT-2840/1972) |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.laz | header.legacy_point_count | 39420629 | 0 | fix 2 + fix 7 (3DT-2840/1972) |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.laz | header.legacy_by_return | [29571883, 8216115, 1475697, 148557, 8172] | [0, 0, 0, 0, 0] | fix 2 + fix 7 (3DT-2840/1972) |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.laz | vlrs (user_id, record_id) | [('LASF_Projection', 34735), ('LASF_Projection', 34736), ('LASF_Projection', 34737), ('LASF_Projection', 2112), ('LASF_S | [('LASF_Spec', 4), ('LASF_Projection', 2112)] | fix 2 + fix 7 (3DT-2840/1972) |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.laz | vlr LASF_Projection/34735 | (0, 'by LAStools of rapidlasso GmbH', b'\x01\x00\x01\x00\x00\x00\x19\x00\x00\x04\x00\x00\x01\x00\x01\x00\x01\x04\x00\x00 | (0, 'Extra bytes', b"\x00\x00\x03\x0fAmplitude\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x | fix 2 + fix 7 (3DT-2840/1972) |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.laz | vlr LASF_Projection/34736 | (0, 'by LAStools of rapidlasso GmbH', b'\x00\x00\x00@\xa6TXA\xa8\xf9\xeb\x94\x1d\xa4r@\x00\x00\x00\x00\x00\x00\x00\x00\x | (0, 'OGC WKT coordinate system', b'PROJCS["ETRS89 / UTM zone 32N",GEOGCS["ETRS89",DATUM["European_Terrestrial_Reference_ | fix 2 + fix 7 (3DT-2840/1972) |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.laz | points | 2000000 x 46 B | 2000000 x 36 B | fix 2 + fix 7 (3DT-2840/1972) |
| r_uls_on_39M_pf1 | ULS-on_BR01_2019-09-12.log.jsonl | log messages (excluding las_check diagnostics) | [('INFO', 'CRS is not NA: TRUE'), ('WARN', 'CRS is NA'), ('ERROR', 'CRS is not transformable to epsg:4978'), ('WARN', 'R | [('INFO', 'CRS is not NA: FALSE'), ('INFO', 'CRS is transformable to 4978: TRUE'), ('INFO', 'Centroid is within land are | fix 2 + fix 7 |
| s_bbox_wrong | bbox_wrong.json | /after_standardization/dimensions (length) | 16 | 18 | fix 7 |
| s_bbox_wrong | bbox_wrong.json | /after_standardization/dimensions[10]/name | Synthetic_flag | ScannerChannel | fix 7 |
| s_bbox_wrong | bbox_wrong.json | /after_standardization/dimensions[10]/distinct | 2 | 1 | fix 7 |
| s_bbox_wrong | bbox_wrong.json | /after_standardization/dimensions[10]/minimum | None | 0 | fix 7 |
| s_bbox_wrong | bbox_wrong.json | /after_standardization/dimensions[10]/maximum | None | 0 | fix 7 |
| s_bbox_wrong | bbox_wrong.json | /after_standardization/dimensions[10]/average | None | 0 | fix 7 |
| s_bbox_wrong | bbox_wrong.json | /after_standardization/dimensions[10]/median | None | 0 | fix 7 |
| s_bbox_wrong | bbox_wrong.json | /after_standardization/dimensions[10]/stddev | None | 0 | fix 7 |
| s_bbox_wrong | bbox_wrong.json | /after_standardization/dimensions[10]/sumofvals | None | 0 | fix 7 |
| s_bbox_wrong | bbox_wrong.json | /after_standardization/dimensions[10]/sumofsqvals | None | 0 | fix 7 |
| s_bbox_wrong | bbox_wrong.json | /after_standardization/dimensions[10]/n | None | 50000 | fix 7 |
| s_bbox_wrong | bbox_wrong.json | /after_standardization/dimensions[11]/name | Keypoint_flag | Synthetic_flag | fix 7 |
| s_bbox_wrong | bbox_wrong.json | /after_standardization/dimensions[12]/name | Withheld_flag | Keypoint_flag | fix 7 |
| s_bbox_wrong | bbox_wrong.json | /after_standardization/dimensions[13]/name | ScanAngleRank | Withheld_flag | fix 7 |
| s_bbox_wrong | bbox_wrong.json | /after_standardization/dimensions[13]/distinct | 181 | 2 | fix 7 |
| s_bbox_wrong | bbox_wrong.json | /after_standardization/dimensions[13]/minimum | -90 | None | fix 7 |
| s_bbox_wrong | bbox_wrong.json | /after_standardization/dimensions[13]/maximum | 90 | None | fix 7 |
| s_bbox_wrong | bbox_wrong.json | /after_standardization/dimensions[13]/average | 0.3319 | None | fix 7 |
| s_bbox_wrong | bbox_wrong.json | /after_standardization/dimensions[13]/median | 0 | None | fix 7 |
| s_bbox_wrong | bbox_wrong.json | /after_standardization/dimensions[13]/stddev | 52.1982 | None | fix 7 |
| s_bbox_wrong | bbox_wrong.json | /after_standardization/dimensions[13]/sumofvals | 16594 | None | fix 7 |
| s_bbox_wrong | bbox_wrong.json | /after_standardization/dimensions[13]/sumofsqvals | 136235254 | None | fix 7 |
| s_bbox_wrong | bbox_wrong.json | /after_standardization/dimensions[13]/n | 50000 | None | fix 7 |
| s_bbox_wrong | bbox_wrong.json | /after_standardization/dimensions[14]/name | UserData | Overlap_flag | fix 7 |
| s_bbox_wrong | bbox_wrong.json | /after_standardization/dimensions[14]/distinct | 256 | 1 | fix 7 |
| s_bbox_wrong | bbox_wrong.json | /after_standardization/dimensions[14]/minimum | 0 | None | fix 7 |
| s_bbox_wrong | bbox_wrong.json | /after_standardization/dimensions[14]/maximum | 255 | None | fix 7 |
| s_bbox_wrong | bbox_wrong.json | /after_standardization/dimensions[14]/average | 128.3915 | None | fix 7 |
| s_bbox_wrong | bbox_wrong.json | /after_standardization/dimensions[14]/median | 129 | None | fix 7 |
| s_bbox_wrong | bbox_wrong.json | /after_standardization/dimensions[14]/stddev | 73.8363 | None | fix 7 |
| s_bbox_wrong | bbox_wrong.json | /after_standardization/dimensions[14]/sumofvals | 6419577 | None | fix 7 |
| s_bbox_wrong | bbox_wrong.json | /after_standardization/dimensions[14]/sumofsqvals | 1096803685 | None | fix 7 |
| s_bbox_wrong | bbox_wrong.json | /after_standardization/dimensions[14]/n | 50000 | None | fix 7 |
| s_bbox_wrong | bbox_wrong.json | /after_standardization/dimensions[15]/name | PointSourceID | ScanAngle | fix 7 |
| s_bbox_wrong | bbox_wrong.json | /after_standardization/dimensions[15]/distinct | 34950 | 181 | fix 7 |
| s_bbox_wrong | bbox_wrong.json | /after_standardization/dimensions[15]/minimum | 0 | -90 | fix 7 |
| s_bbox_wrong | bbox_wrong.json | /after_standardization/dimensions[15]/maximum | 65534 | 90 | fix 7 |
| s_bbox_wrong | bbox_wrong.json | /after_standardization/dimensions[15]/average | 32814.4219 | 0.3319 | fix 7 |
| s_bbox_wrong | bbox_wrong.json | /after_standardization/dimensions[15]/median | 32927.5 | 0 | fix 7 |
| s_bbox_wrong | bbox_wrong.json | /after_standardization/dimensions[15]/stddev | 18920.0605 | 52.1982 | fix 7 |
| s_bbox_wrong | bbox_wrong.json | /after_standardization/dimensions[15]/sumofvals | 1640721095 | 16594.1159 | fix 7 |
| s_bbox_wrong | bbox_wrong.json | /after_standardization/dimensions[15]/sumofsqvals | 71737390658231 | 136235203.0054 | fix 7 |
| s_bbox_wrong | bbox_wrong.laz | header.version | 1.2 | 1.4 | fix 7 (3DT-2840/1972) |
| s_bbox_wrong | bbox_wrong.laz | header.point_format | 1 | 6 | fix 7 (3DT-2840/1972) |
| s_bbox_wrong | bbox_wrong.laz | header.point_record_length | 28 | 30 | fix 7 (3DT-2840/1972) |
| s_bbox_wrong | bbox_wrong.laz | header.number_of_points_by_return | [np.uint64(13427), np.uint64(11174), np.uint64(9202), np.uint64(7148), np.uint64(5051), np.uint64(0), np.uint64(0), np.u | [np.uint64(13427), np.uint64(11174), np.uint64(9202), np.uint64(7148), np.uint64(5051), np.uint64(2991), np.uint64(1007) | fix 7 (3DT-2840/1972) |
| s_bbox_wrong | bbox_wrong.laz | header.global_encoding | 0 | 16 | fix 7 (3DT-2840/1972) |
| s_bbox_wrong | bbox_wrong.laz | header.generating_software | rlas R package | 3Dtrees pc-standard 1.3.0 | fix 7 (3DT-2840/1972) |
| s_bbox_wrong | bbox_wrong.laz | header.offset_to_point_data | 421 | 1156 | fix 7 (3DT-2840/1972) |
| s_bbox_wrong | bbox_wrong.laz | header.legacy_point_count | 50000 | 0 | fix 7 (3DT-2840/1972) |
| s_bbox_wrong | bbox_wrong.laz | header.legacy_by_return | [13427, 11174, 9202, 7148, 5051] | [0, 0, 0, 0, 0] | fix 7 (3DT-2840/1972) |
| s_bbox_wrong | bbox_wrong.laz | vlrs (user_id, record_id) | [('LASF_Projection', 34735)] | [('LASF_Projection', 2112)] | fix 7 (3DT-2840/1972) |
| s_bbox_wrong | bbox_wrong.laz | vlr LASF_Projection/34735 | (0, 'by LAStools of rapidlasso GmbH', b'\x01\x00\x01\x00\x00\x00\x04\x00\x00\x04\x00\x00\x01\x00\x01\x00\x01\x04\x00\x00 | (0, 'OGC WKT coordinate system', b'PROJCS["ETRS89 / UTM zone 32N",GEOGCS["ETRS89",DATUM["European_Terrestrial_Reference_ | fix 7 (3DT-2840/1972) |
| s_bbox_wrong | bbox_wrong.laz | points | 50000 x 28 B | 50000 x 30 B | fix 7 (3DT-2840/1972) |
| s_bbox_wrong | bbox_wrong.log.jsonl | log messages (excluding las_check diagnostics) | [] | [('WARN', 'Point data format 1 written as 6 (LAS 1.4).'), ('WARN', 'Legacy scan angle ranks (whole degrees) were convert | fix 7 |
| s_big_12M | big_12M.json | /after_standardization/dimensions (length) | 16 | 18 | fix 7 |
| s_big_12M | big_12M.json | /after_standardization/dimensions[10]/name | Synthetic_flag | ScannerChannel | fix 7 |
| s_big_12M | big_12M.json | /after_standardization/dimensions[10]/minimum | None | 0 | fix 7 |
| s_big_12M | big_12M.json | /after_standardization/dimensions[10]/maximum | None | 0 | fix 7 |
| s_big_12M | big_12M.json | /after_standardization/dimensions[10]/average | None | 0 | fix 7 |
| s_big_12M | big_12M.json | /after_standardization/dimensions[10]/stddev | None | 0 | fix 7 |
| s_big_12M | big_12M.json | /after_standardization/dimensions[10]/sumofvals | None | 0 | fix 7 |
| s_big_12M | big_12M.json | /after_standardization/dimensions[10]/sumofsqvals | None | 0 | fix 7 |
| s_big_12M | big_12M.json | /after_standardization/dimensions[10]/n | None | 12000000 | fix 7 |
| s_big_12M | big_12M.json | /after_standardization/dimensions[11]/name | Keypoint_flag | Synthetic_flag | fix 7 |
| s_big_12M | big_12M.json | /after_standardization/dimensions[12]/name | Withheld_flag | Keypoint_flag | fix 7 |
| s_big_12M | big_12M.json | /after_standardization/dimensions[13]/name | ScanAngleRank | Withheld_flag | fix 7 |
| s_big_12M | big_12M.json | /after_standardization/dimensions[13]/minimum | -90 | None | fix 7 |
| s_big_12M | big_12M.json | /after_standardization/dimensions[13]/maximum | 90 | None | fix 7 |
| s_big_12M | big_12M.json | /after_standardization/dimensions[13]/average | -0.0016 | None | fix 7 |
| s_big_12M | big_12M.json | /after_standardization/dimensions[13]/stddev | 52.2595 | None | fix 7 |
| s_big_12M | big_12M.json | /after_standardization/dimensions[13]/sumofvals | -19640 | None | fix 7 |
| s_big_12M | big_12M.json | /after_standardization/dimensions[13]/sumofsqvals | 32772676752 | None | fix 7 |
| s_big_12M | big_12M.json | /after_standardization/dimensions[13]/n | 12000000 | None | fix 7 |
| s_big_12M | big_12M.json | /after_standardization/dimensions[14]/name | UserData | Overlap_flag | fix 7 |
| s_big_12M | big_12M.json | /after_standardization/dimensions[14]/minimum | 0 | None | fix 7 |
| s_big_12M | big_12M.json | /after_standardization/dimensions[14]/maximum | 255 | None | fix 7 |
| s_big_12M | big_12M.json | /after_standardization/dimensions[14]/average | 127.5387 | None | fix 7 |
| s_big_12M | big_12M.json | /after_standardization/dimensions[14]/stddev | 73.8978 | None | fix 7 |
| s_big_12M | big_12M.json | /after_standardization/dimensions[14]/sumofvals | 1530464649 | None | fix 7 |
| s_big_12M | big_12M.json | /after_standardization/dimensions[14]/sumofsqvals | 260724029161 | None | fix 7 |
| s_big_12M | big_12M.json | /after_standardization/dimensions[14]/n | 12000000 | None | fix 7 |
| s_big_12M | big_12M.json | /after_standardization/dimensions[15]/name | PointSourceID | ScanAngle | fix 7 |
| s_big_12M | big_12M.json | /after_standardization/dimensions[15]/minimum | 0 | -90 | fix 7 |
| s_big_12M | big_12M.json | /after_standardization/dimensions[15]/maximum | 65535 | 90 | fix 7 |
| s_big_12M | big_12M.json | /after_standardization/dimensions[15]/average | 32768.3123 | -0.0016 | fix 7 |
| s_big_12M | big_12M.json | /after_standardization/dimensions[15]/stddev | 18920.421 | 52.2595 | fix 7 |
| s_big_12M | big_12M.json | /after_standardization/dimensions[15]/sumofvals | 393219747211 | -19641.9876 | fix 7 |
| s_big_12M | big_12M.json | /after_standardization/dimensions[15]/sumofsqvals | 17180935079587624 | 32772660201.3975 | fix 7 |
| s_big_12M | big_12M.laz | header.version | 1.2 | 1.4 | fix 7 (3DT-2840/1972) |
| s_big_12M | big_12M.laz | header.point_format | 1 | 6 | fix 7 (3DT-2840/1972) |
| s_big_12M | big_12M.laz | header.point_record_length | 28 | 30 | fix 7 (3DT-2840/1972) |
| s_big_12M | big_12M.laz | header.number_of_points_by_return | [np.uint64(3183664), np.uint64(2692629), np.uint64(2204186), np.uint64(1712941), np.uint64(1225554), np.uint64(0), np.ui | [np.uint64(3183664), np.uint64(2692629), np.uint64(2204186), np.uint64(1712941), np.uint64(1225554), np.uint64(735176),  | fix 7 (3DT-2840/1972) |
| s_big_12M | big_12M.laz | header.global_encoding | 0 | 16 | fix 7 (3DT-2840/1972) |
| s_big_12M | big_12M.laz | header.generating_software | rlas R package | 3Dtrees pc-standard 1.3.0 | fix 7 (3DT-2840/1972) |
| s_big_12M | big_12M.laz | header.offset_to_point_data | 421 | 1156 | fix 7 (3DT-2840/1972) |
| s_big_12M | big_12M.laz | header.legacy_point_count | 12000000 | 0 | fix 7 (3DT-2840/1972) |
| s_big_12M | big_12M.laz | header.legacy_by_return | [3183664, 2692629, 2204186, 1712941, 1225554] | [0, 0, 0, 0, 0] | fix 7 (3DT-2840/1972) |
| s_big_12M | big_12M.laz | vlrs (user_id, record_id) | [('LASF_Projection', 34735)] | [('LASF_Projection', 2112)] | fix 7 (3DT-2840/1972) |
| s_big_12M | big_12M.laz | vlr LASF_Projection/34735 | (0, 'by LAStools of rapidlasso GmbH', b'\x01\x00\x01\x00\x00\x00\x04\x00\x00\x04\x00\x00\x01\x00\x01\x00\x01\x04\x00\x00 | (0, 'OGC WKT coordinate system', b'PROJCS["ETRS89 / UTM zone 32N",GEOGCS["ETRS89",DATUM["European_Terrestrial_Reference_ | fix 7 (3DT-2840/1972) |
| s_big_12M | big_12M.laz | points | 2000000 x 28 B | 2000000 x 30 B | fix 7 (3DT-2840/1972) |
| s_big_12M | big_12M.log.jsonl | log messages (excluding las_check diagnostics) | [] | [('WARN', 'Point data format 1 written as 6 (LAS 1.4).'), ('WARN', 'Legacy scan angle ranks (whole degrees) were convert | fix 7 |
| s_dhdn_31467 | dhdn_31467.json | /after_standardization/dimensions (length) | 16 | 18 | fix 7 |
| s_dhdn_31467 | dhdn_31467.json | /after_standardization/dimensions[10]/name | Synthetic_flag | ScannerChannel | fix 7 |
| s_dhdn_31467 | dhdn_31467.json | /after_standardization/dimensions[10]/distinct | 2 | 1 | fix 7 |
| s_dhdn_31467 | dhdn_31467.json | /after_standardization/dimensions[10]/minimum | None | 0 | fix 7 |
| s_dhdn_31467 | dhdn_31467.json | /after_standardization/dimensions[10]/maximum | None | 0 | fix 7 |
| s_dhdn_31467 | dhdn_31467.json | /after_standardization/dimensions[10]/average | None | 0 | fix 7 |
| s_dhdn_31467 | dhdn_31467.json | /after_standardization/dimensions[10]/median | None | 0 | fix 7 |
| s_dhdn_31467 | dhdn_31467.json | /after_standardization/dimensions[10]/stddev | None | 0 | fix 7 |
| s_dhdn_31467 | dhdn_31467.json | /after_standardization/dimensions[10]/sumofvals | None | 0 | fix 7 |
| s_dhdn_31467 | dhdn_31467.json | /after_standardization/dimensions[10]/sumofsqvals | None | 0 | fix 7 |
| s_dhdn_31467 | dhdn_31467.json | /after_standardization/dimensions[10]/n | None | 50000 | fix 7 |
| s_dhdn_31467 | dhdn_31467.json | /after_standardization/dimensions[11]/name | Keypoint_flag | Synthetic_flag | fix 7 |
| s_dhdn_31467 | dhdn_31467.json | /after_standardization/dimensions[12]/name | Withheld_flag | Keypoint_flag | fix 7 |
| s_dhdn_31467 | dhdn_31467.json | /after_standardization/dimensions[13]/name | ScanAngleRank | Withheld_flag | fix 7 |
| s_dhdn_31467 | dhdn_31467.json | /after_standardization/dimensions[13]/distinct | 181 | 2 | fix 7 |
| s_dhdn_31467 | dhdn_31467.json | /after_standardization/dimensions[13]/minimum | -90 | None | fix 7 |
| s_dhdn_31467 | dhdn_31467.json | /after_standardization/dimensions[13]/maximum | 90 | None | fix 7 |
| s_dhdn_31467 | dhdn_31467.json | /after_standardization/dimensions[13]/average | -0.1614 | None | fix 7 |
| s_dhdn_31467 | dhdn_31467.json | /after_standardization/dimensions[13]/median | 0 | None | fix 7 |
| s_dhdn_31467 | dhdn_31467.json | /after_standardization/dimensions[13]/stddev | 52.3865 | None | fix 7 |
| s_dhdn_31467 | dhdn_31467.json | /after_standardization/dimensions[13]/sumofvals | -8072 | None | fix 7 |
| s_dhdn_31467 | dhdn_31467.json | /after_standardization/dimensions[13]/sumofsqvals | 137215896 | None | fix 7 |
| s_dhdn_31467 | dhdn_31467.json | /after_standardization/dimensions[13]/n | 50000 | None | fix 7 |
| s_dhdn_31467 | dhdn_31467.json | /after_standardization/dimensions[14]/name | UserData | Overlap_flag | fix 7 |
| s_dhdn_31467 | dhdn_31467.json | /after_standardization/dimensions[14]/distinct | 256 | 1 | fix 7 |
| s_dhdn_31467 | dhdn_31467.json | /after_standardization/dimensions[14]/minimum | 0 | None | fix 7 |
| s_dhdn_31467 | dhdn_31467.json | /after_standardization/dimensions[14]/maximum | 255 | None | fix 7 |
| s_dhdn_31467 | dhdn_31467.json | /after_standardization/dimensions[14]/average | 127.5147 | None | fix 7 |
| s_dhdn_31467 | dhdn_31467.json | /after_standardization/dimensions[14]/median | 127.5 | None | fix 7 |
| s_dhdn_31467 | dhdn_31467.json | /after_standardization/dimensions[14]/stddev | 73.7939 | None | fix 7 |
| s_dhdn_31467 | dhdn_31467.json | /after_standardization/dimensions[14]/sumofvals | 6375734 | None | fix 7 |
| s_dhdn_31467 | dhdn_31467.json | /after_standardization/dimensions[14]/sumofsqvals | 1085270988 | None | fix 7 |
| s_dhdn_31467 | dhdn_31467.json | /after_standardization/dimensions[14]/n | 50000 | None | fix 7 |
| s_dhdn_31467 | dhdn_31467.json | /after_standardization/dimensions[15]/name | PointSourceID | ScanAngle | fix 7 |
| s_dhdn_31467 | dhdn_31467.json | /after_standardization/dimensions[15]/distinct | 35125 | 181 | fix 7 |
| s_dhdn_31467 | dhdn_31467.json | /after_standardization/dimensions[15]/minimum | 0 | -90 | fix 7 |
| s_dhdn_31467 | dhdn_31467.json | /after_standardization/dimensions[15]/maximum | 65535 | 90 | fix 7 |
| s_dhdn_31467 | dhdn_31467.json | /after_standardization/dimensions[15]/average | 32737.7866 | -0.1614 | fix 7 |
| s_dhdn_31467 | dhdn_31467.json | /after_standardization/dimensions[15]/median | 32688.5 | 0 | fix 7 |
| s_dhdn_31467 | dhdn_31467.json | /after_standardization/dimensions[15]/stddev | 18940.1671 | 52.3865 | fix 7 |
| s_dhdn_31467 | dhdn_31467.json | /after_standardization/dimensions[15]/sumofvals | 1636889330 | -8071.3743 | fix 7 |
| s_dhdn_31467 | dhdn_31467.json | /after_standardization/dimensions[15]/sumofsqvals | 71524271350498 | 137215806.5442 | fix 7 |
| s_dhdn_31467 | dhdn_31467.laz | header.version | 1.2 | 1.4 | fix 7 (3DT-2840/1972) |
| s_dhdn_31467 | dhdn_31467.laz | header.point_format | 1 | 6 | fix 7 (3DT-2840/1972) |
| s_dhdn_31467 | dhdn_31467.laz | header.point_record_length | 28 | 30 | fix 7 (3DT-2840/1972) |
| s_dhdn_31467 | dhdn_31467.laz | header.number_of_points_by_return | [np.uint64(13198), np.uint64(11314), np.uint64(9288), np.uint64(7134), np.uint64(5049), np.uint64(0), np.uint64(0), np.u | [np.uint64(13198), np.uint64(11314), np.uint64(9288), np.uint64(7134), np.uint64(5049), np.uint64(2970), np.uint64(1047) | fix 7 (3DT-2840/1972) |
| s_dhdn_31467 | dhdn_31467.laz | header.global_encoding | 0 | 16 | fix 7 (3DT-2840/1972) |
| s_dhdn_31467 | dhdn_31467.laz | header.generating_software | rlas R package | 3Dtrees pc-standard 1.3.0 | fix 7 (3DT-2840/1972) |
| s_dhdn_31467 | dhdn_31467.laz | header.offset_to_point_data | 421 | 1110 | fix 7 (3DT-2840/1972) |
| s_dhdn_31467 | dhdn_31467.laz | header.legacy_point_count | 50000 | 0 | fix 7 (3DT-2840/1972) |
| s_dhdn_31467 | dhdn_31467.laz | header.legacy_by_return | [13198, 11314, 9288, 7134, 5049] | [0, 0, 0, 0, 0] | fix 7 (3DT-2840/1972) |
| s_dhdn_31467 | dhdn_31467.laz | vlrs (user_id, record_id) | [('LASF_Projection', 34735)] | [('LASF_Projection', 2112)] | fix 7 (3DT-2840/1972) |
| s_dhdn_31467 | dhdn_31467.laz | vlr LASF_Projection/34735 | (0, 'by LAStools of rapidlasso GmbH', b'\x01\x00\x01\x00\x00\x00\x04\x00\x00\x04\x00\x00\x01\x00\x01\x00\x01\x04\x00\x00 | (0, 'OGC WKT coordinate system', b'PROJCS["DHDN / 3-degree Gauss-Kruger zone 3",GEOGCS["DHDN",DATUM["Deutsches_Hauptdrei | fix 7 (3DT-2840/1972) |
| s_dhdn_31467 | dhdn_31467.laz | points | 50000 x 28 B | 50000 x 30 B | fix 7 (3DT-2840/1972) |
| s_dhdn_31467 | dhdn_31467.log.jsonl | log messages (excluding las_check diagnostics) | [] | [('WARN', 'Point data format 1 written as 6 (LAS 1.4).'), ('WARN', 'Legacy scan angle ranks (whole degrees) were convert | fix 7 |
| s_dji_degrees_1e-8 | exit status | rc | 1 | 0 | fix 1 + fix 2 |
| s_dji_degrees_1e-8 | exit status | error | Error: Invalid header: X scale factors should be factor ten of 0.1 or 0.5 or 0.25 not 1e-08 | None | fix 1 + fix 2 |
| s_dji_degrees_1e-8 | dji_degrees_1e-8.json | (file) | absent | present | fix 1 + fix 2 |
| s_dji_degrees_1e-8 | dji_degrees_1e-8.laz | (file) | absent | present | fix 1 + fix 2 |
| s_dji_degrees_1e-8 | dji_degrees_1e-8_convex_hull_wgs84.GeoJSON | (file) | absent | present | fix 1 + fix 2 |
| s_dji_degrees_1e-8 | dji_degrees_1e-8.log.jsonl | log messages (excluding las_check diagnostics) | [('INFO', 'CRS is not NA: TRUE'), ('WARN', 'CRS is NA'), ('ERROR', 'CRS is not transformable to epsg:4978'), ('WARN', 'R | [('INFO', 'CRS is not NA: FALSE'), ('INFO', 'CRS is transformable to 4978: TRUE'), ('INFO', 'Centroid is within land are | fix 1 + fix 2 + fix 7 |
| s_eb_all_types | eb_all_types.json | /before_standardization/crs | {"input":[["PROJCS[\"ETRS89 / UTM zone 32N\",GEOGCS[\"ETRS89\",DATUM[\"European_Terrestrial_Reference_System_1989\",SPHE | {"input":[["EPSG:25832"]],"wkt":[["PROJCRS[\"ETRS89 / UTM zone 32N\",\n    BASEGEOGCRS[\"ETRS89\",\n        DATUM[\"Euro | fix 2 |
| s_eb_all_types | eb_all_types.json | /after_standardization/crs | {"input":[["PROJCS[\"ETRS89 / UTM zone 32N\",GEOGCS[\"ETRS89\",DATUM[\"European_Terrestrial_Reference_System_1989\",SPHE | {"input":[["EPSG:25832"]],"wkt":[["PROJCRS[\"ETRS89 / UTM zone 32N\",\n    BASEGEOGCRS[\"ETRS89\",\n        DATUM[\"Euro | fix 2 |
| s_eb_all_types | eb_all_types.laz | header.point_record_length | 98 | 86 | fix 7 (3DT-2840/1972) |
| s_eb_all_types | eb_all_types.laz | header.generating_software | rlas R package | 3Dtrees pc-standard 1.3.0 | fix 7 (3DT-2840/1972) |
| s_eb_all_types | eb_all_types.laz | header.extra_dims | [('eb_t1', 'int32'), ('eb_t2', 'int32'), ('eb_t3', 'uint16'), ('eb_t4', 'int16'), ('eb_t5', 'uint32'), ('eb_t6', 'int32' | [('eb_t1', 'uint8'), ('eb_t2', 'int8'), ('eb_t3', 'uint16'), ('eb_t4', 'int16'), ('eb_t5', 'uint32'), ('eb_t6', 'int32') | fix 7 (3DT-2840/1972) |
| s_eb_all_types | eb_all_types.laz | vlr LASF_Spec/4 | (0, 'by LAStools of rapidlasso GmbH', b'\x00\x00\x06\x06eb_t1\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x0 | (0, 'Extra bytes', b'\x00\x00\x01\x06eb_t1\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x | fix 7 (3DT-2840/1972) |
| s_eb_all_types | eb_all_types.laz | vlr LASF_Projection/2112 | (0, 'by LAStools of rapidlasso GmbH', b'PROJCS["ETRS89 / UTM zone 32N",GEOGCS["ETRS89",DATUM["European_Terrestrial_Refer | (0, 'OGC WKT coordinate system', b'PROJCS["ETRS89 / UTM zone 32N",GEOGCS["ETRS89",DATUM["European_Terrestrial_Reference_ | fix 7 (3DT-2840/1972) |
| s_eb_all_types | eb_all_types.laz | points | 50000 x 98 B | 50000 x 86 B | fix 7 (3DT-2840/1972) |
| s_eb_all_types | eb_all_types.log.jsonl | log messages (excluding las_check diagnostics) | [] | [('WARN', 'Dropped the VLR LASF_Projection/2112 ("OGC WKT").')] | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions (length) | 21 | 23 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[10]/name | Synthetic_flag | ScannerChannel | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[10]/distinct | 2 | 1 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[10]/minimum | None | 0 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[10]/maximum | None | 0 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[10]/average | None | 0 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[10]/median | None | 0 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[10]/stddev | None | 0 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[10]/sumofvals | None | 0 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[10]/sumofsqvals | None | 0 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[10]/n | None | 50000 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[11]/name | Keypoint_flag | Synthetic_flag | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[12]/name | Withheld_flag | Keypoint_flag | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[13]/name | ScanAngleRank | Withheld_flag | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[13]/distinct | 181 | 2 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[13]/minimum | -90 | None | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[13]/maximum | 90 | None | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[13]/average | -0.4434 | None | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[13]/median | -1 | None | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[13]/stddev | 52.3375 | None | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[13]/sumofvals | -22170 | None | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[13]/sumofsqvals | 136967678 | None | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[13]/n | 50000 | None | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[14]/name | UserData | Overlap_flag | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[14]/distinct | 256 | 1 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[14]/minimum | 0 | None | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[14]/maximum | 255 | None | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[14]/average | 127.3789 | None | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[14]/median | 127 | None | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[14]/stddev | 73.8036 | None | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[14]/sumofvals | 6368944 | None | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[14]/sumofsqvals | 1083611980 | None | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[14]/n | 50000 | None | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[15]/name | PointSourceID | ScanAngle | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[15]/distinct | 35101 | 181 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[15]/minimum | 1 | -90 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[15]/maximum | 65531 | 90 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[15]/average | 32719.4486 | -0.4434 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[15]/median | 32678 | -1.002 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[15]/stddev | 18876.7882 | 52.3375 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[15]/sumofvals | 1635972429 | -22169.7842 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[15]/sumofsqvals | 71344416084507 | 136967607.8386 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[16]/name | R | UserData | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[16]/distinct | 34846 | 256 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[16]/maximum | 65534 | 255 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[16]/average | 32633.5201 | 127.3789 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[16]/median | 32531 | 127 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[16]/stddev | 18924.7404 | 73.8036 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[16]/sumofvals | 1631676007 | 6368944 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[16]/sumofsqvals | 71154263713957 | 1083611980 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[17]/name | G | PointSourceID | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[17]/distinct | 35045 | 35101 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[17]/maximum | 65533 | 65531 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[17]/average | 32759.913 | 32719.4486 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[17]/median | 32828.5 | 32678 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[17]/stddev | 18844.0699 | 18876.7882 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[17]/sumofvals | 1637995650 | 1635972429 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[17]/sumofsqvals | 71415188401620 | 71344416084507 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[18]/name | B | R | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[18]/distinct | 34857 | 34846 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[18]/minimum | 3 | 0 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[18]/average | 32855.0917 | 32633.5201 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[18]/median | 32856 | 32531 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[18]/stddev | 18876.0356 | 18924.7404 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[18]/sumofvals | 1642754586 | 1631676007 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[18]/sumofsqvals | 71787732237106 | 71154263713957 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[19]/name | Amplitude | G | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[19]/distinct | 49862 | 35045 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[19]/minimum | -1.196 | 1 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[19]/maximum | 40.7273 | 65533 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[19]/average | 19.9951 | 32759.913 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[19]/median | 19.9619 | 32828.5 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[19]/stddev | 4.9835 | 18844.0699 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[19]/sumofvals | 999754.9443 | 1637995650 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[19]/sumofsqvals | 21231959.0711 | 71415188401620 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[20]/name | Deviation | B | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[20]/distinct | 100 | 34857 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[20]/minimum | 0 | 3 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[20]/maximum | 99 | 65534 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[20]/average | 49.2139 | 32855.0917 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[20]/median | 49 | 32856 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[20]/stddev | 28.8164 | 18876.0356 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[20]/sumofvals | 2460694 | 1642754586 | fix 7 |
| s_eb_pf3 | eb_pf3.json | /after_standardization/dimensions[20]/sumofsqvals | 162618762 | 71787732237106 | fix 7 |
| s_eb_pf3 | eb_pf3.laz | header.version | 1.2 | 1.4 | fix 7 (3DT-2840/1972) |
| s_eb_pf3 | eb_pf3.laz | header.point_format | 3 | 7 | fix 7 (3DT-2840/1972) |
| s_eb_pf3 | eb_pf3.laz | header.point_record_length | 40 | 42 | fix 7 (3DT-2840/1972) |
| s_eb_pf3 | eb_pf3.laz | header.number_of_points_by_return | [np.uint64(13338), np.uint64(11167), np.uint64(9294), np.uint64(7118), np.uint64(5009), np.uint64(0), np.uint64(0), np.u | [np.uint64(13338), np.uint64(11167), np.uint64(9294), np.uint64(7118), np.uint64(5009), np.uint64(3021), np.uint64(1053) | fix 7 (3DT-2840/1972) |
| s_eb_pf3 | eb_pf3.laz | header.global_encoding | 0 | 16 | fix 7 (3DT-2840/1972) |
| s_eb_pf3 | eb_pf3.laz | header.generating_software | rlas R package | 3Dtrees pc-standard 1.3.0 | fix 7 (3DT-2840/1972) |
| s_eb_pf3 | eb_pf3.laz | header.offset_to_point_data | 871 | 1606 | fix 7 (3DT-2840/1972) |
| s_eb_pf3 | eb_pf3.laz | header.legacy_point_count | 50000 | 0 | fix 7 (3DT-2840/1972) |
| s_eb_pf3 | eb_pf3.laz | header.legacy_by_return | [13338, 11167, 9294, 7118, 5009] | [0, 0, 0, 0, 0] | fix 7 (3DT-2840/1972) |
| s_eb_pf3 | eb_pf3.laz | vlrs (user_id, record_id) | [('LASF_Spec', 4), ('LASF_Projection', 34735)] | [('LASF_Spec', 4), ('LASF_Projection', 2112)] | fix 7 (3DT-2840/1972) |
| s_eb_pf3 | eb_pf3.laz | vlr LASF_Spec/4 | (0, 'by LAStools of rapidlasso GmbH', b'\x00\x00\t\x06Amplitude\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\ | (0, 'Extra bytes', b'\x00\x00\t\x06Amplitude\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00 | fix 7 (3DT-2840/1972) |
| s_eb_pf3 | eb_pf3.laz | vlr LASF_Projection/34735 | (0, 'by LAStools of rapidlasso GmbH', b'\x01\x00\x01\x00\x00\x00\x04\x00\x00\x04\x00\x00\x01\x00\x01\x00\x01\x04\x00\x00 | (0, 'OGC WKT coordinate system', b'PROJCS["ETRS89 / UTM zone 32N",GEOGCS["ETRS89",DATUM["European_Terrestrial_Reference_ | fix 7 (3DT-2840/1972) |
| s_eb_pf3 | eb_pf3.laz | points | 50000 x 40 B | 50000 x 42 B | fix 7 (3DT-2840/1972) |
| s_eb_pf3 | eb_pf3.log.jsonl | log messages (excluding las_check diagnostics) | [] | [('WARN', 'Point data format 3 written as 7 (LAS 1.4).'), ('WARN', 'Legacy scan angle ranks (whole degrees) were convert | fix 7 |
| s_ecef_4978 | ecef_4978.json | /before_standardization/crs | {"input":[["GEOCCS[\"WGS 84\",DATUM[\"WGS_1984\",SPHEROID[\"WGS 84\",6378137,298.257223563,AUTHORITY[\"EPSG\",\"7030\"]] | {"input":[["EPSG:4978"]],"wkt":[["GEODCRS[\"WGS 84\",\n    ENSEMBLE[\"World Geodetic System 1984 ensemble\",\n        ME | fix 2 + fix 6 (3DT-2288/1563) |
| s_ecef_4978 | ecef_4978.json | /after_standardization/bbox/xmin | 4235849.035 | 414211.594 | fix 6 (3DT-2288/1563) + fix 7 |
| s_ecef_4978 | ecef_4978.json | /after_standardization/bbox/ymin | 584005.432 | 5316915.267 | fix 6 (3DT-2288/1563) + fix 7 |
| s_ecef_4978 | ecef_4978.json | /after_standardization/bbox/xmax | 4235879.034 | 414245.457 | fix 6 (3DT-2288/1563) + fix 7 |
| s_ecef_4978 | ecef_4978.json | /after_standardization/bbox/ymax | 584035.43 | 5316956.169 | fix 6 (3DT-2288/1563) + fix 7 |
| s_ecef_4978 | ecef_4978.json | /after_standardization/crs | {"input":[["GEOCCS[\"WGS 84\",DATUM[\"WGS_1984\",SPHEROID[\"WGS 84\",6378137,298.257223563,AUTHORITY[\"EPSG\",\"7030\"]] | {"input":[["EPSG:32632"]],"wkt":[["PROJCRS[\"WGS 84 / UTM zone 32N\",\n    BASEGEOGCRS[\"WGS 84\",\n        ENSEMBLE[\"W | fix 2 + fix 6 (3DT-2288/1563) |
| s_ecef_4978 | ecef_4978.json | /after_standardization/dimensions[0]/distinct | 14558 | 14710 | fix 6 (3DT-2288/1563) + fix 7 |
| s_ecef_4978 | ecef_4978.json | /after_standardization/dimensions[0]/minimum | 4235849.035 | 414211.594 | fix 6 (3DT-2288/1563) + fix 7 |
| s_ecef_4978 | ecef_4978.json | /after_standardization/dimensions[0]/maximum | 4235879.034 | 414245.457 | fix 6 (3DT-2288/1563) + fix 7 |
| s_ecef_4978 | ecef_4978.json | /after_standardization/dimensions[0]/average | 4235864.0396 | 414228.528 | fix 6 (3DT-2288/1563) + fix 7 |
| s_ecef_4978 | ecef_4978.json | /after_standardization/dimensions[0]/median | 4235864.0175 | 414228.523 | fix 6 (3DT-2288/1563) + fix 7 |
| s_ecef_4978 | ecef_4978.json | /after_standardization/dimensions[0]/stddev | 8.6587 | 8.6499 | fix 6 (3DT-2288/1563) + fix 7 |
| s_ecef_4978 | ecef_4978.json | /after_standardization/dimensions[0]/sumofvals | 84717280791.363 | 8284570560.742 | fix 6 (3DT-2288/1563) + fix 7 |
| s_ecef_4978 | ecef_4978.json | /after_standardization/dimensions[0]/sumofsqvals | 3.5885088323563155e+17 | 3431705470291991 | fix 6 (3DT-2288/1563) + fix 7 |
| s_ecef_4978 | ecef_4978.json | /after_standardization/dimensions[1]/distinct | 14611 | 14647 | fix 6 (3DT-2288/1563) + fix 7 |
| s_ecef_4978 | ecef_4978.json | /after_standardization/dimensions[1]/minimum | 584005.432 | 5316915.267 | fix 6 (3DT-2288/1563) + fix 7 |
| s_ecef_4978 | ecef_4978.json | /after_standardization/dimensions[1]/maximum | 584035.43 | 5316956.169 | fix 6 (3DT-2288/1563) + fix 7 |
| s_ecef_4978 | ecef_4978.json | /after_standardization/dimensions[1]/average | 584020.4529 | 5316935.5521 | fix 6 (3DT-2288/1563) + fix 7 |
| s_ecef_4978 | ecef_4978.json | /after_standardization/dimensions[1]/median | 584020.525 | 5316935.548 | fix 6 (3DT-2288/1563) + fix 7 |
| s_ecef_4978 | ecef_4978.json | /after_standardization/dimensions[1]/stddev | 8.6594 | 8.0471 | fix 6 (3DT-2288/1563) + fix 7 |
| s_ecef_4978 | ecef_4978.json | /after_standardization/dimensions[1]/sumofvals | 11680409057.207 | 106338711042.523 | fix 6 (3DT-2288/1563) + fix 7 |
| s_ecef_4978 | ecef_4978.json | /after_standardization/dimensions[1]/sumofsqvals | 6821597788683804 | 5.653960733105551e+17 | fix 6 (3DT-2288/1563) + fix 7 |
| s_ecef_4978 | ecef_4978.json | /after_standardization/dimensions[2]/distinct | 13751 | 14529 | fix 6 (3DT-2288/1563) + fix 7 |
| s_ecef_4978 | ecef_4978.json | /after_standardization/dimensions[2]/minimum | 4717099.275 | 300.441 | fix 6 (3DT-2288/1563) + fix 7 |
| s_ecef_4978 | ecef_4978.json | /after_standardization/dimensions[2]/maximum | 4717124.273 | 340.572 | fix 6 (3DT-2288/1563) + fix 7 |
| s_ecef_4978 | ecef_4978.json | /after_standardization/dimensions[2]/average | 4717111.6387 | 320.5082 | fix 6 (3DT-2288/1563) + fix 7 |
| s_ecef_4978 | ecef_4978.json | /after_standardization/dimensions[2]/median | 4717111.601 | 320.496 | fix 6 (3DT-2288/1563) + fix 7 |
| s_ecef_4978 | ecef_4978.json | /after_standardization/dimensions[2]/stddev | 7.1799 | 7.864 | fix 6 (3DT-2288/1563) + fix 7 |
| s_ecef_4978 | ecef_4978.json | /after_standardization/dimensions[2]/sumofvals | 94342232773.977 | 6410164.894 | fix 6 (3DT-2288/1563) + fix 7 |
| s_ecef_4978 | ecef_4978.json | /after_standardization/dimensions[2]/sumofsqvals | 4.4502284423999405e+17 | 2055747475.4027 | fix 6 (3DT-2288/1563) + fix 7 |
| s_ecef_4978 | ecef_4978.laz | header.offsets | [np.float64(4235849.0), np.float64(584005.0), np.float64(4717099.0)] | [np.float64(414211.0), np.float64(5316918.0), np.float64(300.0)] | fix 6 (3DT-2288/1563) + fix 7 (3DT-2840/1972) |
| s_ecef_4978 | ecef_4978.laz | header.mins | [np.float64(4235849.035), np.float64(584005.432), np.float64(4717099.275)] | [np.float64(414211.594), np.float64(5316915.267), np.float64(300.441)] | fix 6 (3DT-2288/1563) + fix 7 (3DT-2840/1972) |
| s_ecef_4978 | ecef_4978.laz | header.maxs | [np.float64(4235879.034), np.float64(584035.43), np.float64(4717124.273)] | [np.float64(414245.457), np.float64(5316956.169), np.float64(340.572)] | fix 6 (3DT-2288/1563) + fix 7 (3DT-2840/1972) |
| s_ecef_4978 | ecef_4978.laz | header.generating_software | rlas R package | 3Dtrees pc-standard 1.3.0 | fix 6 (3DT-2288/1563) + fix 7 (3DT-2840/1972) |
| s_ecef_4978 | ecef_4978.laz | header.offset_to_point_data | 843 | 1120 | fix 6 (3DT-2288/1563) + fix 7 (3DT-2840/1972) |
| s_ecef_4978 | ecef_4978.laz | vlr LASF_Projection/2112 | (0, 'by LAStools of rapidlasso GmbH', b'GEOCCS["WGS 84",DATUM["WGS_1984",SPHEROID["WGS 84",6378137,298.257223563,AUTHORI | (0, 'OGC WKT coordinate system', b'PROJCS["WGS 84 / UTM zone 32N",GEOGCS["WGS 84",DATUM["WGS_1984",SPHEROID["WGS 84",637 | fix 6 (3DT-2288/1563) + fix 7 (3DT-2840/1972) |
| s_ecef_4978 | ecef_4978.laz | point records |  | 20000 records differ; by dimension: {'X': 20000, 'Y': 19999, 'Z': 20000, 'scan_angle': 10007} | fix 6 (3DT-2288/1563) + fix 7 (3DT-2840/1972) |
| s_ecef_4978 | ecef_4978.log.jsonl | log messages (excluding las_check diagnostics) | [] | [('WARN', 'Converted Earth-centred coordinates from WGS 84 to WGS 84 / UTM zone 32N (EPSG:32632) with PROJ (Conversion f | fix 6 (3DT-2288/1563) + fix 7 |
| s_ecef_nocrs | exit status | rc | 0 | 1 | fix 6 |
| s_ecef_nocrs | exit status | error | None | Error: The coordinates look Earth-centred (ECEF) but nothing names their CRS; give it with --source-crs, for example EPS | fix 6 |
| s_ecef_nocrs | ecef_nocrs.json | (file) | present | absent | fix 6 |
| s_ecef_nocrs | ecef_nocrs.laz | (file) | present | absent | fix 6 |
| s_ecef_nocrs | ecef_nocrs.log.jsonl | (file) | present | absent | fix 6 |
| s_epsg4326_utm_coords | exit status | rc | 1 | 0 | fix 2 |
| s_epsg4326_utm_coords | exit status | error | Error in wk_handle.wk_wkb(wkb, s2_geography_writer(oriented = oriented, : Loop 0 is not valid (latitude beyond 90 degree | None | fix 2 |
| s_epsg4326_utm_coords | epsg4326_utm_coords.json | (file) | absent | present | fix 5 (3DT-663/1293/1262) + fix 2 |
| s_epsg4326_utm_coords | epsg4326_utm_coords.laz | (file) | absent | present | fix 5 (3DT-663/1293/1262) + fix 2 |
| s_epsg4326_utm_coords | epsg4326_utm_coords.log.jsonl | log messages (excluding las_check diagnostics) | [] | [('WARN', 'CRS WGS 84 not usable: The coordinates (413000.000 … 413029.999, 5318000.001 … 5318030.000) are not longitude | fix 5 (3DT-663/1293/1262) + fix 2 + fix 7 |
| s_etrs89_degrees_4258 | etrs89_degrees_4258.json | /before_standardization/crs | {"input":[["GEOGCS[\"ETRS89\",DATUM[\"European_Terrestrial_Reference_System_1989\",SPHEROID[\"GRS 1980\",6378137,298.257 | {"input":[["EPSG:4258"]],"wkt":[["GEOGCRS[\"ETRS89\",\n    DATUM[\"European Terrestrial Reference System 1989\",\n       | fix 2 + fix 6 (3DT-2288/1563) |
| s_etrs89_degrees_4258 | etrs89_degrees_4258.json | /after_standardization/bbox/xmin | 7.85 | 414199.21 | fix 6 (3DT-2288/1563) + fix 7 |
| s_etrs89_degrees_4258 | etrs89_degrees_4258.json | /after_standardization/bbox/ymin | 47.99 | 5315828.195 | fix 6 (3DT-2288/1563) + fix 7 |
| s_etrs89_degrees_4258 | etrs89_degrees_4258.json | /after_standardization/bbox/xmax | 7.8504 | 414229.669 | fix 6 (3DT-2288/1563) + fix 7 |
| s_etrs89_degrees_4258 | etrs89_degrees_4258.json | /after_standardization/bbox/ymax | 47.9904 | 5315873.016 | fix 6 (3DT-2288/1563) + fix 7 |
| s_etrs89_degrees_4258 | etrs89_degrees_4258.json | /after_standardization/crs | {"input":[["GEOGCS[\"ETRS89\",DATUM[\"European_Terrestrial_Reference_System_1989\",SPHEROID[\"GRS 1980\",6378137,298.257 | {"input":[["EPSG:25832"]],"wkt":[["PROJCRS[\"ETRS89 / UTM zone 32N\",\n    BASEGEOGCRS[\"ETRS89\",\n        DATUM[\"Euro | fix 2 + fix 6 (3DT-2288/1563) |
| s_etrs89_degrees_4258 | etrs89_degrees_4258.json | /after_standardization/dimensions[0]/distinct | 3979 | 14713 | fix 6 (3DT-2288/1563) + fix 7 |
| s_etrs89_degrees_4258 | etrs89_degrees_4258.json | /after_standardization/dimensions[0]/minimum | 7.85 | 414199.21 | fix 6 (3DT-2288/1563) + fix 7 |
| s_etrs89_degrees_4258 | etrs89_degrees_4258.json | /after_standardization/dimensions[0]/maximum | 7.8504 | 414229.669 | fix 6 (3DT-2288/1563) + fix 7 |
| s_etrs89_degrees_4258 | etrs89_degrees_4258.json | /after_standardization/dimensions[0]/average | 7.8502 | 414214.3481 | fix 6 (3DT-2288/1563) + fix 7 |
| s_etrs89_degrees_4258 | etrs89_degrees_4258.json | /after_standardization/dimensions[0]/median | 7.8502 | 414214.282 | fix 6 (3DT-2288/1563) + fix 7 |
| s_etrs89_degrees_4258 | etrs89_degrees_4258.json | /after_standardization/dimensions[0]/stddev | 0.0001 | 8.6737 | fix 6 (3DT-2288/1563) + fix 7 |
| s_etrs89_degrees_4258 | etrs89_degrees_4258.json | /after_standardization/dimensions[0]/sumofvals | 157003.9762 | 8284286962.647 | fix 6 (3DT-2288/1563) + fix 7 |
| s_etrs89_degrees_4258 | etrs89_degrees_4258.json | /after_standardization/dimensions[0]/sumofsqvals | 1232512.4281 | 3431470525478724.5 | fix 6 (3DT-2288/1563) + fix 7 |
| s_etrs89_degrees_4258 | etrs89_degrees_4258.json | /after_standardization/dimensions[1]/distinct | 3969 | 16139 | fix 6 (3DT-2288/1563) + fix 7 |
| s_etrs89_degrees_4258 | etrs89_degrees_4258.json | /after_standardization/dimensions[1]/minimum | 47.99 | 5315828.195 | fix 6 (3DT-2288/1563) + fix 7 |
| s_etrs89_degrees_4258 | etrs89_degrees_4258.json | /after_standardization/dimensions[1]/maximum | 47.9904 | 5315873.016 | fix 6 (3DT-2288/1563) + fix 7 |
| s_etrs89_degrees_4258 | etrs89_degrees_4258.json | /after_standardization/dimensions[1]/average | 47.9902 | 5315850.3983 | fix 6 (3DT-2288/1563) + fix 7 |
| s_etrs89_degrees_4258 | etrs89_degrees_4258.json | /after_standardization/dimensions[1]/median | 47.9902 | 5315850.087 | fix 6 (3DT-2288/1563) + fix 7 |
| s_etrs89_degrees_4258 | etrs89_degrees_4258.json | /after_standardization/dimensions[1]/stddev | 0.0001 | 12.8314 | fix 6 (3DT-2288/1563) + fix 7 |
| s_etrs89_degrees_4258 | etrs89_degrees_4258.json | /after_standardization/dimensions[1]/sumofvals | 959803.9616 | 106317007965.946 | fix 6 (3DT-2288/1563) + fix 7 |
| s_etrs89_degrees_4258 | etrs89_degrees_4258.json | /after_standardization/dimensions[1]/sumofsqvals | 46061182.2362 | 5.6516530914484397e+17 | fix 6 (3DT-2288/1563) + fix 7 |
| s_etrs89_degrees_4258 | etrs89_degrees_4258.laz | header.scales | [np.float64(1e-07), np.float64(1e-07), np.float64(0.001)] | [np.float64(0.001), np.float64(0.001), np.float64(0.001)] | fix 6 (3DT-2288/1563) + fix 7 (3DT-2840/1972) |
| s_etrs89_degrees_4258 | etrs89_degrees_4258.laz | header.offsets | [np.float64(7.0), np.float64(47.0), np.float64(0.0)] | [np.float64(414199.0), np.float64(5315828.0), np.float64(300.0)] | fix 6 (3DT-2288/1563) + fix 7 (3DT-2840/1972) |
| s_etrs89_degrees_4258 | etrs89_degrees_4258.laz | header.mins | [np.float64(7.85), np.float64(47.99), np.float64(300.00100000000003)] | [np.float64(414199.21), np.float64(5315828.195), np.float64(300.001)] | fix 6 (3DT-2288/1563) + fix 7 (3DT-2840/1972) |
| s_etrs89_degrees_4258 | etrs89_degrees_4258.laz | header.maxs | [np.float64(7.8504), np.float64(47.9904), np.float64(324.999)] | [np.float64(414229.669), np.float64(5315873.016), np.float64(324.999)] | fix 6 (3DT-2288/1563) + fix 7 (3DT-2840/1972) |
| s_etrs89_degrees_4258 | etrs89_degrees_4258.laz | header.generating_software | rlas R package | 3Dtrees pc-standard 1.3.0 | fix 6 (3DT-2288/1563) + fix 7 (3DT-2840/1972) |
| s_etrs89_degrees_4258 | etrs89_degrees_4258.laz | header.offset_to_point_data | 816 | 1156 | fix 6 (3DT-2288/1563) + fix 7 (3DT-2840/1972) |
| s_etrs89_degrees_4258 | etrs89_degrees_4258.laz | vlr LASF_Projection/2112 | (0, 'by LAStools of rapidlasso GmbH', b'GEOGCS["ETRS89",DATUM["European_Terrestrial_Reference_System_1989",SPHEROID["GRS | (0, 'OGC WKT coordinate system', b'PROJCS["ETRS89 / UTM zone 32N",GEOGCS["ETRS89",DATUM["European_Terrestrial_Reference_ | fix 6 (3DT-2288/1563) + fix 7 (3DT-2840/1972) |
| s_etrs89_degrees_4258 | etrs89_degrees_4258.laz | point records |  | 20000 records differ; by dimension: {'X': 20000, 'Y': 20000, 'Z': 20000, 'scan_angle': 10040} | fix 6 (3DT-2288/1563) + fix 7 (3DT-2840/1972) |
| s_etrs89_degrees_4258 | etrs89_degrees_4258.log.jsonl | log messages (excluding las_check diagnostics) | [] | [('WARN', 'Converted geographic degrees from ETRS89 to ETRS89 / UTM zone 32N (EPSG:25832) with PROJ (axis order change ( | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/bbox/xmin | 2690000.012 | 484945.635 | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/bbox/ymin | 235000.005 | 4422173.579 | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/bbox/xmax | 2690099.999 | 484976.947 | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/bbox/ymax | 235099.996 | 4422204.914 | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/crs | {"input":[["EPSG:2272"]],"wkt":[["PROJCRS[\"NAD83 / Pennsylvania South (ftUS)\",\n    BASEGEOGCRS[\"NAD83\",\n        DA | {"input":[["EPSG:26918"]],"wkt":[["PROJCRS[\"NAD83 / UTM zone 18N\",\n    BASEGEOGCRS[\"NAD83\",\n        DATUM[\"North  | fix 2 + fix 6 (3DT-2288/1563) |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions (length) | 16 | 18 | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[0]/distinct | 18134 | 14739 | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[0]/minimum | 2690000.012 | 484945.635 | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[0]/maximum | 2690099.999 | 484976.947 | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[0]/average | 2690049.9964 | 484961.2643 | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[0]/median | 2690050.0475 | 484961.282 | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[0]/stddev | 28.9774 | 8.8275 | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[0]/sumofvals | 53800999928.214 | 9699225286.64 | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[0]/sumofsqvals | 1.447273796805771e+17 | 4703748559608245 | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[1]/distinct | 18095 | 14705 | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[1]/minimum | 235000.005 | 4422173.579 | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[1]/maximum | 235099.996 | 4422204.914 | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[1]/average | 235050.0328 | 4422189.25 | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[1]/median | 235050.0955 | 4422189.2635 | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[1]/stddev | 28.9312 | 8.8162 | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[1]/sumofvals | 4701000656.44 | 88443785000.631 | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[1]/sumofsqvals | 1104970375331876.8 | 3.9111515526344646e+17 | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[2]/distinct | 13715 | 7049 | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[2]/minimum | 300.001 | 91.44 | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[2]/maximum | 325 | 99.06 | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[2]/average | 312.5674 | 95.2707 | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[2]/median | 312.626 | 95.289 | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[2]/stddev | 7.2143 | 2.1989 | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[2]/sumofvals | 6251347.11 | 1905414.486 | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[2]/sumofsqvals | 1955007911.6292 | 181626919.1727 | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[10]/name | Synthetic_flag | ScannerChannel | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[10]/distinct | 2 | 1 | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[10]/minimum | None | 0 | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[10]/maximum | None | 0 | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[10]/average | None | 0 | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[10]/median | None | 0 | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[10]/stddev | None | 0 | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[10]/sumofvals | None | 0 | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[10]/sumofsqvals | None | 0 | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[10]/n | None | 20000 | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[11]/name | Keypoint_flag | Synthetic_flag | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[12]/name | Withheld_flag | Keypoint_flag | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[13]/name | ScanAngleRank | Withheld_flag | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[13]/distinct | 181 | 2 | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[13]/minimum | -90 | None | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[13]/maximum | 90 | None | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[13]/average | 0.4024 | None | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[13]/median | 1 | None | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[13]/stddev | 52.0841 | None | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[13]/sumofvals | 8048 | None | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[13]/sumofsqvals | 54255572 | None | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[13]/n | 20000 | None | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[14]/name | UserData | Overlap_flag | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[14]/distinct | 256 | 1 | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[14]/minimum | 0 | None | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[14]/maximum | 255 | None | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[14]/average | 126.6997 | None | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[14]/median | 127 | None | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[14]/stddev | 73.6154 | None | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[14]/sumofvals | 2533994 | None | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[14]/sumofsqvals | 429435306 | None | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[14]/n | 20000 | None | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[15]/name | PointSourceID | ScanAngle | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[15]/distinct | 17293 | 181 | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[15]/minimum | 1 | -90 | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[15]/maximum | 65534 | 90 | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[15]/average | 32750.0203 | 0.4024 | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[15]/median | 33062.5 | 1.002 | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[15]/stddev | 18844.012 | 52.0841 | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[15]/sumofvals | 655000406 | 8047.9501 | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.json | /after_standardization/dimensions[15]/sumofsqvals | 28552857271420 | 54255534.2077 | fix 6 (3DT-2288/1563) + fix 7 |
| s_feet_2272 | feet_2272.laz | header.version | 1.2 | 1.4 | fix 6 (3DT-2288/1563) + fix 7 (3DT-2840/1972) |
| s_feet_2272 | feet_2272.laz | header.point_format | 1 | 6 | fix 6 (3DT-2288/1563) + fix 7 (3DT-2840/1972) |
| s_feet_2272 | feet_2272.laz | header.point_record_length | 28 | 30 | fix 6 (3DT-2288/1563) + fix 7 (3DT-2840/1972) |
| s_feet_2272 | feet_2272.laz | header.offsets | [np.float64(2690000.0), np.float64(235000.0), np.float64(300.0)] | [np.float64(484945.0), np.float64(4422173.0), np.float64(91.0)] | fix 6 (3DT-2288/1563) + fix 7 (3DT-2840/1972) |
| s_feet_2272 | feet_2272.laz | header.mins | [np.float64(2690000.012), np.float64(235000.005), np.float64(300.001)] | [np.float64(484945.635), np.float64(4422173.579), np.float64(91.44)] | fix 6 (3DT-2288/1563) + fix 7 (3DT-2840/1972) |
| s_feet_2272 | feet_2272.laz | header.maxs | [np.float64(2690099.999), np.float64(235099.996), np.float64(325.0)] | [np.float64(484976.947), np.float64(4422204.914), np.float64(99.06)] | fix 6 (3DT-2288/1563) + fix 7 (3DT-2840/1972) |
| s_feet_2272 | feet_2272.laz | header.number_of_points_by_return | [np.uint64(5364), np.uint64(4352), np.uint64(3747), np.uint64(2829), np.uint64(2083), np.uint64(0), np.uint64(0), np.uin | [np.uint64(5364), np.uint64(4352), np.uint64(3747), np.uint64(2829), np.uint64(2083), np.uint64(1209), np.uint64(416), n | fix 6 (3DT-2288/1563) + fix 7 (3DT-2840/1972) |
| s_feet_2272 | feet_2272.laz | header.global_encoding | 0 | 16 | fix 6 (3DT-2288/1563) + fix 7 (3DT-2840/1972) |
| s_feet_2272 | feet_2272.laz | header.generating_software | rlas R package | 3Dtrees pc-standard 1.3.0 | fix 6 (3DT-2288/1563) + fix 7 (3DT-2840/1972) |
| s_feet_2272 | feet_2272.laz | header.offset_to_point_data | 421 | 1139 | fix 6 (3DT-2288/1563) + fix 7 (3DT-2840/1972) |
| s_feet_2272 | feet_2272.laz | header.legacy_point_count | 20000 | 0 | fix 6 (3DT-2288/1563) + fix 7 (3DT-2840/1972) |
| s_feet_2272 | feet_2272.laz | header.legacy_by_return | [5364, 4352, 3747, 2829, 2083] | [0, 0, 0, 0, 0] | fix 6 (3DT-2288/1563) + fix 7 (3DT-2840/1972) |
| s_feet_2272 | feet_2272.laz | vlrs (user_id, record_id) | [('LASF_Projection', 34735)] | [('LASF_Projection', 2112)] | fix 6 (3DT-2288/1563) + fix 7 (3DT-2840/1972) |
| s_feet_2272 | feet_2272.laz | vlr LASF_Projection/34735 | (0, 'by LAStools of rapidlasso GmbH', b'\x01\x00\x01\x00\x00\x00\x04\x00\x00\x04\x00\x00\x01\x00\x01\x00\x01\x04\x00\x00 | (0, 'OGC WKT coordinate system', b'PROJCS["NAD83 / UTM zone 18N",GEOGCS["NAD83",DATUM["North_American_Datum_1983",SPHERO | fix 6 (3DT-2288/1563) + fix 7 (3DT-2840/1972) |
| s_feet_2272 | feet_2272.laz | points | 20000 x 28 B | 20000 x 30 B | fix 6 (3DT-2288/1563) + fix 7 (3DT-2840/1972) |
| s_feet_2272 | feet_2272.log.jsonl | log messages (excluding las_check diagnostics) | [] | [('WARN', 'Converted projected coordinates in US survey foot from NAD83 / Pennsylvania South (ftUS) to NAD83 / UTM zone  | fix 6 (3DT-2288/1563) + fix 7 |
| s_geographic_4326 | geographic_4326.json | /before_standardization/crs | {"input":[["GEOGCS[\"WGS 84\",DATUM[\"WGS_1984\",SPHEROID[\"WGS 84\",6378137,298.257223563,AUTHORITY[\"EPSG\",\"7030\"]] | {"input":[["EPSG:4326"]],"wkt":[["GEOGCRS[\"WGS 84\",\n    ENSEMBLE[\"World Geodetic System 1984 ensemble\",\n        ME | fix 2 + fix 6 (3DT-2288/1563) |
| s_geographic_4326 | geographic_4326.json | /after_standardization/bbox/xmin | 7.85 | 414199.217 | fix 6 (3DT-2288/1563) + fix 7 |
| s_geographic_4326 | geographic_4326.json | /after_standardization/bbox/ymin | 47.99 | 5315828.065 | fix 6 (3DT-2288/1563) + fix 7 |
| s_geographic_4326 | geographic_4326.json | /after_standardization/bbox/xmax | 7.8505 | 414237.25 | fix 6 (3DT-2288/1563) + fix 7 |
| s_geographic_4326 | geographic_4326.json | /after_standardization/bbox/ymax | 47.9905 | 5315884.163 | fix 6 (3DT-2288/1563) + fix 7 |
| s_geographic_4326 | geographic_4326.json | /after_standardization/crs | {"input":[["GEOGCS[\"WGS 84\",DATUM[\"WGS_1984\",SPHEROID[\"WGS 84\",6378137,298.257223563,AUTHORITY[\"EPSG\",\"7030\"]] | {"input":[["EPSG:32632"]],"wkt":[["PROJCRS[\"WGS 84 / UTM zone 32N\",\n    BASEGEOGCRS[\"WGS 84\",\n        ENSEMBLE[\"W | fix 2 + fix 6 (3DT-2288/1563) |
| s_geographic_4326 | geographic_4326.json | /after_standardization/dimensions[0]/distinct | 5001 | 27717 | fix 6 (3DT-2288/1563) + fix 7 |
| s_geographic_4326 | geographic_4326.json | /after_standardization/dimensions[0]/minimum | 7.85 | 414199.217 | fix 6 (3DT-2288/1563) + fix 7 |
| s_geographic_4326 | geographic_4326.json | /after_standardization/dimensions[0]/maximum | 7.8505 | 414237.25 | fix 6 (3DT-2288/1563) + fix 7 |
| s_geographic_4326 | geographic_4326.json | /after_standardization/dimensions[0]/average | 7.8502 | 414218.2512 | fix 6 (3DT-2288/1563) + fix 7 |
| s_geographic_4326 | geographic_4326.json | /after_standardization/dimensions[0]/median | 7.8503 | 414218.291 | fix 6 (3DT-2288/1563) + fix 7 |
| s_geographic_4326 | geographic_4326.json | /after_standardization/dimensions[0]/stddev | 0.0001 | 10.777 | fix 6 (3DT-2288/1563) + fix 7 |
| s_geographic_4326 | geographic_4326.json | /after_standardization/dimensions[0]/sumofvals | 392512.4995 | 20710912561.828 | fix 6 (3DT-2288/1563) + fix 7 |
| s_geographic_4326 | geographic_4326.json | /after_standardization/dimensions[0]/sumofsqvals | 3081321.2471 | 8578837988680729 | fix 6 (3DT-2288/1563) + fix 7 |
| s_geographic_4326 | geographic_4326.json | /after_standardization/dimensions[1]/distinct | 5001 | 32996 | fix 6 (3DT-2288/1563) + fix 7 |
| s_geographic_4326 | geographic_4326.json | /after_standardization/dimensions[1]/minimum | 47.99 | 5315828.065 | fix 6 (3DT-2288/1563) + fix 7 |
| s_geographic_4326 | geographic_4326.json | /after_standardization/dimensions[1]/maximum | 47.9905 | 5315884.163 | fix 6 (3DT-2288/1563) + fix 7 |
| s_geographic_4326 | geographic_4326.json | /after_standardization/dimensions[1]/average | 47.9902 | 5315856.0245 | fix 6 (3DT-2288/1563) + fix 7 |
| s_geographic_4326 | geographic_4326.json | /after_standardization/dimensions[1]/median | 47.9902 | 5315855.973 | fix 6 (3DT-2288/1563) + fix 7 |
| s_geographic_4326 | geographic_4326.json | /after_standardization/dimensions[1]/stddev | 0.0001 | 16.0631 | fix 6 (3DT-2288/1563) + fix 7 |
| s_geographic_4326 | geographic_4326.json | /after_standardization/dimensions[1]/sumofvals | 2399512.4606 | 265792801223.205 | fix 6 (3DT-2288/1563) + fix 7 |
| s_geographic_4326 | geographic_4326.json | /after_standardization/dimensions[1]/sumofsqvals | 115153200.9746 | 1.412916263654464e+18 | fix 6 (3DT-2288/1563) + fix 7 |
| s_geographic_4326 | geographic_4326.laz | header.scales | [np.float64(1e-07), np.float64(1e-07), np.float64(0.001)] | [np.float64(0.001), np.float64(0.001), np.float64(0.001)] | fix 6 (3DT-2288/1563) + fix 7 (3DT-2840/1972) |
| s_geographic_4326 | geographic_4326.laz | header.offsets | [np.float64(7.0), np.float64(47.0), np.float64(0.0)] | [np.float64(414199.0), np.float64(5315828.0), np.float64(250.0)] | fix 6 (3DT-2288/1563) + fix 7 (3DT-2840/1972) |
| s_geographic_4326 | geographic_4326.laz | header.mins | [np.float64(7.85), np.float64(47.99), np.float64(250.001)] | [np.float64(414199.217), np.float64(5315828.065), np.float64(250.001)] | fix 6 (3DT-2288/1563) + fix 7 (3DT-2840/1972) |
| s_geographic_4326 | geographic_4326.laz | header.maxs | [np.float64(7.8505), np.float64(47.9905), np.float64(275.0)] | [np.float64(414237.25), np.float64(5315884.163), np.float64(275.0)] | fix 6 (3DT-2288/1563) + fix 7 (3DT-2840/1972) |
| s_geographic_4326 | geographic_4326.laz | header.generating_software | rlas R package | 3Dtrees pc-standard 1.3.0 | fix 6 (3DT-2288/1563) + fix 7 (3DT-2840/1972) |
| s_geographic_4326 | geographic_4326.laz | header.offset_to_point_data | 780 | 1120 | fix 6 (3DT-2288/1563) + fix 7 (3DT-2840/1972) |
| s_geographic_4326 | geographic_4326.laz | vlr LASF_Projection/2112 | (0, 'by LAStools of rapidlasso GmbH', b'GEOGCS["WGS 84",DATUM["WGS_1984",SPHEROID["WGS 84",6378137,298.257223563,AUTHORI | (0, 'OGC WKT coordinate system', b'PROJCS["WGS 84 / UTM zone 32N",GEOGCS["WGS 84",DATUM["WGS_1984",SPHEROID["WGS 84",637 | fix 6 (3DT-2288/1563) + fix 7 (3DT-2840/1972) |
| s_geographic_4326 | geographic_4326.laz | point records |  | 50000 records differ; by dimension: {'X': 50000, 'Y': 50000, 'Z': 50000, 'scan_angle': 24956} | fix 6 (3DT-2288/1563) + fix 7 (3DT-2840/1972) |
| s_geographic_4326 | geographic_4326.log.jsonl | log messages (excluding las_check diagnostics) | [] | [('WARN', 'Converted geographic degrees from WGS 84 to WGS 84 / UTM zone 32N (EPSG:32632) with PROJ (axis order change ( | fix 6 (3DT-2288/1563) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/bbox/xmin | 0 | 413000.001 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/bbox/ymin | 0 | 5318000 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/bbox/xmax | 29.999 | 413030 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/bbox/ymax | 29.999 | 5318029.999 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/crs | {"input":[["EPSG:4978"]],"wkt":[["GEODCRS[\"WGS 84\",\n    ENSEMBLE[\"World Geodetic System 1984 ensemble\",\n        ME | {"input":[["local"]],"wkt":[["ENGCRS[\"Local coordinates (metres)\",\n    EDATUM[\"Unknown local datum\"],\n    CS[Carte | fix 5 (3DT-663/1293/1262) + fix 2 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions (length) | 16 | 18 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[0]/minimum | 0 | 413000.001 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[0]/maximum | 29.999 | 413030 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[0]/average | 14.9218 | 413014.9228 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[0]/median | 14.8345 | 413014.8355 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[0]/sumofvals | 746091.232 | 20650746141.232 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[0]/sumofsqvals | 14891213.3333 | 8529066327550338 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[1]/minimum | 0 | 5318000 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[1]/maximum | 29.999 | 5318029.999 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[1]/average | 14.9681 | 5318014.9681 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[1]/median | 15.0005 | 5318015.0005 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[1]/stddev | 8.6577 | 8.6576 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[1]/sumofvals | 748402.585 | 265900748402.585 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[1]/sumofsqvals | 14949817.5998 | 1.4140641600248438e+18 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[2]/minimum | 0 | 250 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[2]/maximum | 24.999 | 274.999 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[2]/average | 12.4681 | 262.4681 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[2]/median | 12.4285 | 262.4285 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[2]/sumofvals | 623407.386 | 13123407.386 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[2]/sumofsqvals | 10374317.0783 | 3447078010.0783 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[10]/name | Synthetic_flag | ScannerChannel | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[10]/distinct | 2 | 1 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[10]/minimum | None | 0 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[10]/maximum | None | 0 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[10]/average | None | 0 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[10]/median | None | 0 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[10]/stddev | None | 0 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[10]/sumofvals | None | 0 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[10]/sumofsqvals | None | 0 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[10]/n | None | 50000 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[11]/name | Keypoint_flag | Synthetic_flag | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[12]/name | Withheld_flag | Keypoint_flag | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[13]/name | ScanAngleRank | Withheld_flag | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[13]/distinct | 181 | 2 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[13]/minimum | -90 | None | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[13]/maximum | 90 | None | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[13]/average | 0.6577 | None | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[13]/median | 1 | None | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[13]/stddev | 52.0758 | None | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[13]/sumofvals | 32887 | None | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[13]/sumofsqvals | 135613165 | None | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[13]/n | 50000 | None | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[14]/name | UserData | Overlap_flag | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[14]/distinct | 256 | 1 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[14]/minimum | 0 | None | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[14]/maximum | 255 | None | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[14]/average | 128.0128 | None | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[14]/median | 128 | None | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[14]/stddev | 74.0519 | None | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[14]/sumofvals | 6400638 | None | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[14]/sumofsqvals | 1093541774 | None | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[14]/n | 50000 | None | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[15]/name | PointSourceID | ScanAngle | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[15]/distinct | 35060 | 181 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[15]/minimum | 1 | -90 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[15]/maximum | 65535 | 90 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[15]/average | 32715.1374 | 0.6577 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[15]/median | 32717 | 1.002 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[15]/stddev | 18879.3147 | 52.0757 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[15]/sumofvals | 1635756871 | 32887.1158 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.json | /after_standardization/dimensions[15]/sumofsqvals | 71335080554047 | 135613045.7843 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_geokey_2048_only | geokey_2048_only.laz | header.version | 1.2 | 1.4 | fix 5 (3DT-663/1293/1262) + fix 7 (3DT-2840/1972) |
| s_geokey_2048_only | geokey_2048_only.laz | header.point_format | 1 | 6 | fix 5 (3DT-663/1293/1262) + fix 7 (3DT-2840/1972) |
| s_geokey_2048_only | geokey_2048_only.laz | header.point_record_length | 28 | 30 | fix 5 (3DT-663/1293/1262) + fix 7 (3DT-2840/1972) |
| s_geokey_2048_only | geokey_2048_only.laz | header.mins | [np.float64(0.0), np.float64(4294967.296), np.float64(0.0)] | [np.float64(413000.001), np.float64(5318000.0), np.float64(250.0)] | fix 5 (3DT-663/1293/1262) + fix 7 (3DT-2840/1972) |
| s_geokey_2048_only | geokey_2048_only.laz | header.maxs | [np.float64(29.99900000001071), np.float64(4294997.295), np.float64(24.998999999999995)] | [np.float64(413030.0), np.float64(5318029.999), np.float64(274.999)] | fix 5 (3DT-663/1293/1262) + fix 7 (3DT-2840/1972) |
| s_geokey_2048_only | geokey_2048_only.laz | header.number_of_points_by_return | [np.uint64(13158), np.uint64(11350), np.uint64(9127), np.uint64(7142), np.uint64(5104), np.uint64(0), np.uint64(0), np.u | [np.uint64(13158), np.uint64(11350), np.uint64(9127), np.uint64(7142), np.uint64(5104), np.uint64(3113), np.uint64(1006) | fix 5 (3DT-663/1293/1262) + fix 7 (3DT-2840/1972) |
| s_geokey_2048_only | geokey_2048_only.laz | header.global_encoding | 0 | 16 | fix 5 (3DT-663/1293/1262) + fix 7 (3DT-2840/1972) |
| s_geokey_2048_only | geokey_2048_only.laz | header.generating_software | rlas R package | 3Dtrees pc-standard 1.3.0 | fix 5 (3DT-663/1293/1262) + fix 7 (3DT-2840/1972) |
| s_geokey_2048_only | geokey_2048_only.laz | header.offset_to_point_data | 413 | 688 | fix 5 (3DT-663/1293/1262) + fix 2 + fix 7 (3DT-2840/1972) |
| s_geokey_2048_only | geokey_2048_only.laz | header.legacy_point_count | 50000 | 0 | fix 5 (3DT-663/1293/1262) + fix 7 (3DT-2840/1972) |
| s_geokey_2048_only | geokey_2048_only.laz | header.legacy_by_return | [13158, 11350, 9127, 7142, 5104] | [0, 0, 0, 0, 0] | fix 5 (3DT-663/1293/1262) + fix 7 (3DT-2840/1972) |
| s_geokey_2048_only | geokey_2048_only.laz | vlrs (user_id, record_id) | [('LASF_Projection', 34735)] | [('LASF_Projection', 2112)] | fix 5 (3DT-663/1293/1262) + fix 7 (3DT-2840/1972) |
| s_geokey_2048_only | geokey_2048_only.laz | vlr LASF_Projection/34735 | (0, 'by LAStools of rapidlasso GmbH', b'\x01\x00\x01\x00\x00\x00\x03\x00\x00\x04\x00\x00\x01\x00\x02\x00\x00\x08\x00\x00 | (0, 'OGC WKT coordinate system', b'LOCAL_CS["Local coordinates (metres)",LOCAL_DATUM["Unknown local datum",32767],UNIT[" | fix 5 (3DT-663/1293/1262) + fix 2 + fix 7 (3DT-2840/1972) |
| s_geokey_2048_only | geokey_2048_only.laz | points | 50000 x 28 B | 50000 x 30 B | fix 5 (3DT-663/1293/1262) + fix 7 (3DT-2840/1972) |
| s_geokey_2048_only | geokey_2048_only.log.jsonl | log messages (excluding las_check diagnostics) | [('ERROR', 'CRS is not transformable to epsg:4978'), ('WARN', 'Reoffset dataset to 0,0,0, fake-CRS will be set to EPSG:4 | [('WARN', 'CRS WGS 84 not usable: The coordinates (413000.001 … 413030.000, 5318000.000 … 5318029.999) are not longitude | fix 5 (3DT-663/1293/1262) + fix 2 + fix 2 + fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions (length) | 18 | 21 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[3]/name | Intensity | gpstime | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[3]/distinct | 895 | 1 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[3]/minimum | 33 | 0 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[3]/maximum | 65488 | 0 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[3]/average | 33379.8856 | 0 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[3]/median | 33123.5 | 0 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[3]/stddev | 18600.2007 | 0 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[3]/sumofvals | 30041897 | 0 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[3]/sumofsqvals | 1313819835345 | 0 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[4]/name | ReturnNumber | Intensity | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[4]/distinct | 7 | 895 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[4]/minimum | 1 | 33 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[4]/maximum | 7 | 65488 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[4]/average | 2.8467 | 33379.8856 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[4]/median | 3 | 33123.5 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[4]/stddev | 1.6423 | 18600.2007 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[4]/sumofvals | 2562 | 30041897 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[4]/sumofsqvals | 9718 | 1313819835345 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[5]/name | NumberOfReturns | ReturnNumber | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[5]/average | 4.0078 | 2.8467 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[5]/median | 4 | 3 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[5]/stddev | 2.0185 | 1.6423 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[5]/sumofvals | 3607 | 2562 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[5]/sumofsqvals | 18119 | 9718 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[6]/name | ScanDirectionFlag | NumberOfReturns | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[6]/distinct | 2 | 7 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[6]/minimum | 0 | 1 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[6]/maximum | 1 | 7 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[6]/average | 0.4933 | 4.0078 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[6]/median | 0 | 4 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[6]/stddev | 0.5002 | 2.0185 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[6]/sumofvals | 444 | 3607 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[6]/sumofsqvals | 444 | 18119 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[7]/name | EdgeOfFlightline | ScanDirectionFlag | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[7]/average | 0.5 | 0.4933 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[7]/median | 0.5 | 0 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[7]/stddev | 0.5003 | 0.5002 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[7]/sumofvals | 450 | 444 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[7]/sumofsqvals | 450 | 444 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[8]/name | Classification | EdgeOfFlightline | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[8]/distinct | 32 | 2 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[8]/maximum | 31 | 1 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[8]/average | 15.0889 | 0.5 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[8]/median | 15 | 0.5 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[8]/stddev | 8.9539 | 0.5003 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[8]/sumofvals | 13580 | 450 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[8]/sumofsqvals | 276982 | 450 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[9]/name | Synthetic_flag | Classification | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[9]/distinct | 2 | 32 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[9]/minimum | None | 0 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[9]/maximum | None | 31 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[9]/average | None | 15.0889 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[9]/median | None | 15 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[9]/stddev | None | 8.9539 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[9]/sumofvals | None | 13580 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[9]/sumofsqvals | None | 276982 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[9]/n | None | 900 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[10]/name | Keypoint_flag | ScannerChannel | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[10]/distinct | 2 | 1 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[10]/minimum | None | 0 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[10]/maximum | None | 0 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[10]/average | None | 0 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[10]/median | None | 0 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[10]/stddev | None | 0 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[10]/sumofvals | None | 0 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[10]/sumofsqvals | None | 0 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[10]/n | None | 900 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[11]/name | Withheld_flag | Synthetic_flag | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[12]/name | ScanAngleRank | Keypoint_flag | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[12]/distinct | 180 | 2 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[12]/minimum | -90 | None | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[12]/maximum | 90 | None | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[12]/average | -0.2267 | None | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[12]/median | 1 | None | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[12]/stddev | 52.4829 | None | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[12]/sumofvals | -204 | None | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[12]/sumofsqvals | 2476298 | None | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[12]/n | 900 | None | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[13]/name | UserData | Withheld_flag | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[13]/distinct | 245 | 2 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[13]/minimum | 0 | None | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[13]/maximum | 255 | None | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[13]/average | 127.5489 | None | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[13]/median | 125 | None | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[13]/stddev | 74.4869 | None | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[13]/sumofvals | 114794 | None | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[13]/sumofsqvals | 19629772 | None | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[13]/n | 900 | None | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[14]/name | PointSourceID | Overlap_flag | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[14]/distinct | 892 | 1 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[14]/minimum | 0 | None | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[14]/maximum | 65496 | None | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[14]/average | 32540.4967 | None | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[14]/median | 32134 | None | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[14]/stddev | 18868.5302 | None | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[14]/sumofvals | 29286447 | None | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[14]/sumofsqvals | 1273058798977 | None | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[14]/n | 900 | None | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[15]/name | R | ScanAngle | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[15]/distinct | 897 | 180 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[15]/minimum | 7 | -90 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[15]/maximum | 65372 | 90 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[15]/average | 33633.3111 | -0.2266 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[15]/median | 34293.5 | 1.002 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[15]/stddev | 18691.6952 | 52.4829 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[15]/sumofvals | 30269980 | -203.916 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[15]/sumofsqvals | 1332171798788 | 2476296.5882 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[16]/name | G | UserData | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[16]/distinct | 899 | 245 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[16]/minimum | 77 | 0 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[16]/maximum | 65343 | 255 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[16]/average | 32563.1444 | 127.5489 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[16]/median | 32480 | 125 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[16]/stddev | 18764.2147 | 74.4869 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[16]/sumofvals | 29306830 | 114794 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[16]/sumofsqvals | 1270856621118 | 19629772 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[17]/name | B | PointSourceID | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[17]/distinct | 893 | 892 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[17]/minimum | 41 | 0 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[17]/maximum | 65486 | 65496 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[17]/average | 32689.7467 | 32540.4967 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[17]/median | 32231.5 | 32134 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[17]/stddev | 19436.7582 | 18868.5302 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[17]/sumofvals | 29420772 | 29286447 | fix 7 |
| s_grid_collinear | grid_collinear.json | /after_standardization/dimensions[17]/sumofsqvals | 1301388607270 | 1273058798977 | fix 7 |
| s_grid_collinear | grid_collinear.laz | header.version | 1.2 | 1.4 | fix 7 (3DT-2840/1972) |
| s_grid_collinear | grid_collinear.laz | header.point_format | 2 | 7 | fix 7 (3DT-2840/1972) |
| s_grid_collinear | grid_collinear.laz | header.point_record_length | 26 | 36 | fix 7 (3DT-2840/1972) |
| s_grid_collinear | grid_collinear.laz | header.number_of_points_by_return | [np.uint64(240), np.uint64(201), np.uint64(168), np.uint64(136), np.uint64(80), np.uint64(0), np.uint64(0), np.uint64(0) | [np.uint64(240), np.uint64(201), np.uint64(168), np.uint64(136), np.uint64(80), np.uint64(53), np.uint64(22), np.uint64( | fix 7 (3DT-2840/1972) |
| s_grid_collinear | grid_collinear.laz | header.global_encoding | 0 | 16 | fix 7 (3DT-2840/1972) |
| s_grid_collinear | grid_collinear.laz | header.generating_software | rlas R package | 3Dtrees pc-standard 1.3.0 | fix 7 (3DT-2840/1972) |
| s_grid_collinear | grid_collinear.laz | header.offset_to_point_data | 421 | 1162 | fix 7 (3DT-2840/1972) |
| s_grid_collinear | grid_collinear.laz | header.legacy_point_count | 900 | 0 | fix 7 (3DT-2840/1972) |
| s_grid_collinear | grid_collinear.laz | header.legacy_by_return | [240, 201, 168, 136, 80] | [0, 0, 0, 0, 0] | fix 7 (3DT-2840/1972) |
| s_grid_collinear | grid_collinear.laz | vlrs (user_id, record_id) | [('LASF_Projection', 34735)] | [('LASF_Projection', 2112)] | fix 7 (3DT-2840/1972) |
| s_grid_collinear | grid_collinear.laz | vlr LASF_Projection/34735 | (0, 'by LAStools of rapidlasso GmbH', b'\x01\x00\x01\x00\x00\x00\x04\x00\x00\x04\x00\x00\x01\x00\x01\x00\x01\x04\x00\x00 | (0, 'OGC WKT coordinate system', b'PROJCS["ETRS89 / UTM zone 32N",GEOGCS["ETRS89",DATUM["European_Terrestrial_Reference_ | fix 7 (3DT-2840/1972) |
| s_grid_collinear | grid_collinear.laz | points | 900 x 26 B | 900 x 36 B | fix 7 (3DT-2840/1972) |
| s_grid_collinear | grid_collinear.log.jsonl | log messages (excluding las_check diagnostics) | [] | [('WARN', 'Point data format 2 written as 7 (LAS 1.4).'), ('WARN', 'The input has no GPS time; it is written as 0.'), (' | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions (length) | 15 | 18 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[3]/name | Intensity | gpstime | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[3]/distinct | 5535 | 1 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[3]/minimum | 60000 | 0 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[3]/maximum | 65535 | 0 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[3]/average | 62763.1849 | 0 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[3]/median | 62754 | 0 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[3]/stddev | 1601.2485 | 0 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[3]/sumofvals | 3138159243 | 0 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[3]/sumofsqvals | 197089065958627 | 0 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[4]/name | ReturnNumber | Intensity | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[4]/distinct | 7 | 5535 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[4]/minimum | 1 | 60000 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[4]/maximum | 7 | 65535 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[4]/average | 2.8633 | 62763.1849 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[4]/median | 3 | 62754 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[4]/stddev | 1.6475 | 1601.2485 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[4]/sumofvals | 143163 | 3138159243 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[4]/sumofsqvals | 545621 | 197089065958627 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[5]/name | NumberOfReturns | ReturnNumber | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[5]/average | 4.0077 | 2.8633 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[5]/median | 4 | 3 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[5]/stddev | 2.0036 | 1.6475 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[5]/sumofvals | 200385 | 143163 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[5]/sumofsqvals | 1003795 | 545621 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[6]/name | ScanDirectionFlag | NumberOfReturns | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[6]/distinct | 2 | 7 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[6]/minimum | 0 | 1 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[6]/maximum | 1 | 7 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[6]/average | 0.5011 | 4.0077 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[6]/median | 1 | 4 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[6]/stddev | 0.5 | 2.0036 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[6]/sumofvals | 25054 | 200385 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[6]/sumofsqvals | 25054 | 1003795 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[7]/name | EdgeOfFlightline | ScanDirectionFlag | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[7]/average | 0.501 | 0.5011 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[7]/sumofvals | 25048 | 25054 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[7]/sumofsqvals | 25048 | 25054 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[8]/name | Classification | EdgeOfFlightline | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[8]/distinct | 32 | 2 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[8]/maximum | 31 | 1 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[8]/average | 15.4527 | 0.501 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[8]/median | 15 | 1 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[8]/stddev | 9.2367 | 0.5 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[8]/sumofvals | 772633 | 25048 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[8]/sumofsqvals | 16204951 | 25048 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[9]/name | Synthetic_flag | Classification | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[9]/distinct | 2 | 32 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[9]/minimum | None | 0 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[9]/maximum | None | 31 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[9]/average | None | 15.4527 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[9]/median | None | 15 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[9]/stddev | None | 9.2367 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[9]/sumofvals | None | 772633 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[9]/sumofsqvals | None | 16204951 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[9]/n | None | 50000 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[10]/name | Keypoint_flag | ScannerChannel | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[10]/distinct | 2 | 1 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[10]/minimum | None | 0 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[10]/maximum | None | 0 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[10]/average | None | 0 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[10]/median | None | 0 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[10]/stddev | None | 0 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[10]/sumofvals | None | 0 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[10]/sumofsqvals | None | 0 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[10]/n | None | 50000 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[11]/name | Withheld_flag | Synthetic_flag | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[12]/name | ScanAngleRank | Keypoint_flag | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[12]/distinct | 181 | 2 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[12]/minimum | -90 | None | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[12]/maximum | 90 | None | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[12]/average | -0.071 | None | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[12]/median | 0 | None | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[12]/stddev | 52.2237 | None | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[12]/sumofvals | -3551 | None | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[12]/sumofsqvals | 136363215 | None | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[12]/n | 50000 | None | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[13]/name | UserData | Withheld_flag | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[13]/distinct | 256 | 2 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[13]/minimum | 0 | None | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[13]/maximum | 255 | None | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[13]/average | 127.2728 | None | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[13]/median | 127 | None | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[13]/stddev | 73.9779 | None | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[13]/sumofvals | 6363641 | None | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[13]/sumofsqvals | 1083549299 | None | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[13]/n | 50000 | None | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[14]/name | PointSourceID | Overlap_flag | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[14]/distinct | 35078 | 1 | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[14]/minimum | 1 | None | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[14]/maximum | 65535 | None | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[14]/average | 32677.0628 | None | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[14]/median | 32699 | None | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[14]/stddev | 18911.7919 | None | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[14]/sumofvals | 1633853139 | None | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[14]/sumofsqvals | 71271957556925 | None | fix 7 |
| s_intensity_overflow | intensity_overflow.json | /after_standardization/dimensions[14]/n | 50000 | None | fix 7 |
| s_intensity_overflow | intensity_overflow.laz | header.version | 1.2 | 1.4 | fix 7 (3DT-2840/1972) |
| s_intensity_overflow | intensity_overflow.laz | header.point_format | 0 | 6 | fix 7 (3DT-2840/1972) |
| s_intensity_overflow | intensity_overflow.laz | header.point_record_length | 20 | 30 | fix 7 (3DT-2840/1972) |
| s_intensity_overflow | intensity_overflow.laz | header.number_of_points_by_return | [np.uint64(13201), np.uint64(11250), np.uint64(9227), np.uint64(7130), np.uint64(4984), np.uint64(0), np.uint64(0), np.u | [np.uint64(13201), np.uint64(11250), np.uint64(9227), np.uint64(7130), np.uint64(4984), np.uint64(3115), np.uint64(1093) | fix 7 (3DT-2840/1972) |
| s_intensity_overflow | intensity_overflow.laz | header.global_encoding | 0 | 16 | fix 7 (3DT-2840/1972) |
| s_intensity_overflow | intensity_overflow.laz | header.generating_software | rlas R package | 3Dtrees pc-standard 1.3.0 | fix 7 (3DT-2840/1972) |
| s_intensity_overflow | intensity_overflow.laz | header.offset_to_point_data | 415 | 1156 | fix 7 (3DT-2840/1972) |
| s_intensity_overflow | intensity_overflow.laz | header.legacy_point_count | 50000 | 0 | fix 7 (3DT-2840/1972) |
| s_intensity_overflow | intensity_overflow.laz | header.legacy_by_return | [13201, 11250, 9227, 7130, 4984] | [0, 0, 0, 0, 0] | fix 7 (3DT-2840/1972) |
| s_intensity_overflow | intensity_overflow.laz | vlrs (user_id, record_id) | [('LASF_Projection', 34735)] | [('LASF_Projection', 2112)] | fix 7 (3DT-2840/1972) |
| s_intensity_overflow | intensity_overflow.laz | vlr LASF_Projection/34735 | (0, 'by LAStools of rapidlasso GmbH', b'\x01\x00\x01\x00\x00\x00\x04\x00\x00\x04\x00\x00\x01\x00\x01\x00\x01\x04\x00\x00 | (0, 'OGC WKT coordinate system', b'PROJCS["ETRS89 / UTM zone 32N",GEOGCS["ETRS89",DATUM["European_Terrestrial_Reference_ | fix 7 (3DT-2840/1972) |
| s_intensity_overflow | intensity_overflow.laz | points | 50000 x 20 B | 50000 x 30 B | fix 7 (3DT-2840/1972) |
| s_intensity_overflow | intensity_overflow.log.jsonl | log messages (excluding las_check diagnostics) | [] | [('WARN', 'Point data format 0 written as 6 (LAS 1.4).'), ('WARN', 'The input has no GPS time; it is written as 0.'), (' | fix 7 |
| s_local_nocrs | local_nocrs.json | /after_standardization/crs | {"input":[["EPSG:4978"]],"wkt":[["GEODCRS[\"WGS 84\",\n    ENSEMBLE[\"World Geodetic System 1984 ensemble\",\n        ME | {"input":[["local"]],"wkt":[["ENGCRS[\"Local coordinates (metres)\",\n    EDATUM[\"Unknown local datum\"],\n    CS[Carte | fix 5 (3DT-663/1293/1262) + fix 2 |
| s_local_nocrs | local_nocrs.json | /after_standardization/dimensions (length) | 16 | 18 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_local_nocrs | local_nocrs.json | /after_standardization/dimensions[10]/name | Synthetic_flag | ScannerChannel | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_local_nocrs | local_nocrs.json | /after_standardization/dimensions[10]/distinct | 2 | 1 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_local_nocrs | local_nocrs.json | /after_standardization/dimensions[10]/minimum | None | 0 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_local_nocrs | local_nocrs.json | /after_standardization/dimensions[10]/maximum | None | 0 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_local_nocrs | local_nocrs.json | /after_standardization/dimensions[10]/average | None | 0 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_local_nocrs | local_nocrs.json | /after_standardization/dimensions[10]/median | None | 0 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_local_nocrs | local_nocrs.json | /after_standardization/dimensions[10]/stddev | None | 0 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_local_nocrs | local_nocrs.json | /after_standardization/dimensions[10]/sumofvals | None | 0 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_local_nocrs | local_nocrs.json | /after_standardization/dimensions[10]/sumofsqvals | None | 0 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_local_nocrs | local_nocrs.json | /after_standardization/dimensions[10]/n | None | 50000 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_local_nocrs | local_nocrs.json | /after_standardization/dimensions[11]/name | Keypoint_flag | Synthetic_flag | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_local_nocrs | local_nocrs.json | /after_standardization/dimensions[12]/name | Withheld_flag | Keypoint_flag | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_local_nocrs | local_nocrs.json | /after_standardization/dimensions[13]/name | ScanAngleRank | Withheld_flag | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_local_nocrs | local_nocrs.json | /after_standardization/dimensions[13]/distinct | 181 | 2 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_local_nocrs | local_nocrs.json | /after_standardization/dimensions[13]/minimum | -90 | None | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_local_nocrs | local_nocrs.json | /after_standardization/dimensions[13]/maximum | 90 | None | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_local_nocrs | local_nocrs.json | /after_standardization/dimensions[13]/average | -0.1674 | None | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_local_nocrs | local_nocrs.json | /after_standardization/dimensions[13]/median | 0 | None | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_local_nocrs | local_nocrs.json | /after_standardization/dimensions[13]/stddev | 52.1487 | None | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_local_nocrs | local_nocrs.json | /after_standardization/dimensions[13]/sumofvals | -8370 | None | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_local_nocrs | local_nocrs.json | /after_standardization/dimensions[13]/sumofsqvals | 135972948 | None | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_local_nocrs | local_nocrs.json | /after_standardization/dimensions[13]/n | 50000 | None | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_local_nocrs | local_nocrs.json | /after_standardization/dimensions[14]/name | UserData | Overlap_flag | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_local_nocrs | local_nocrs.json | /after_standardization/dimensions[14]/distinct | 256 | 1 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_local_nocrs | local_nocrs.json | /after_standardization/dimensions[14]/minimum | 0 | None | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_local_nocrs | local_nocrs.json | /after_standardization/dimensions[14]/maximum | 255 | None | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_local_nocrs | local_nocrs.json | /after_standardization/dimensions[14]/average | 127.3675 | None | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_local_nocrs | local_nocrs.json | /after_standardization/dimensions[14]/median | 127 | None | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_local_nocrs | local_nocrs.json | /after_standardization/dimensions[14]/stddev | 73.8833 | None | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_local_nocrs | local_nocrs.json | /after_standardization/dimensions[14]/sumofvals | 6368376 | None | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_local_nocrs | local_nocrs.json | /after_standardization/dimensions[14]/sumofsqvals | 1084055796 | None | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_local_nocrs | local_nocrs.json | /after_standardization/dimensions[14]/n | 50000 | None | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_local_nocrs | local_nocrs.json | /after_standardization/dimensions[15]/name | PointSourceID | ScanAngle | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_local_nocrs | local_nocrs.json | /after_standardization/dimensions[15]/distinct | 34995 | 181 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_local_nocrs | local_nocrs.json | /after_standardization/dimensions[15]/minimum | 2 | -90 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_local_nocrs | local_nocrs.json | /after_standardization/dimensions[15]/maximum | 65535 | 90 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_local_nocrs | local_nocrs.json | /after_standardization/dimensions[15]/average | 32831.3282 | -0.1674 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_local_nocrs | local_nocrs.json | /after_standardization/dimensions[15]/median | 32721 | 0 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_local_nocrs | local_nocrs.json | /after_standardization/dimensions[15]/stddev | 18901.5799 | 52.1487 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_local_nocrs | local_nocrs.json | /after_standardization/dimensions[15]/sumofvals | 1641566412 | -8369.64 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_local_nocrs | local_nocrs.json | /after_standardization/dimensions[15]/sumofsqvals | 71757934562490 | 135972867.335 | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_local_nocrs | local_nocrs.laz | header.version | 1.2 | 1.4 | fix 5 (3DT-663/1293/1262) + fix 7 (3DT-2840/1972) |
| s_local_nocrs | local_nocrs.laz | header.point_format | 1 | 6 | fix 5 (3DT-663/1293/1262) + fix 7 (3DT-2840/1972) |
| s_local_nocrs | local_nocrs.laz | header.point_record_length | 28 | 30 | fix 5 (3DT-663/1293/1262) + fix 7 (3DT-2840/1972) |
| s_local_nocrs | local_nocrs.laz | header.number_of_points_by_return | [np.uint64(13333), np.uint64(11235), np.uint64(9140), np.uint64(7061), np.uint64(4998), np.uint64(0), np.uint64(0), np.u | [np.uint64(13333), np.uint64(11235), np.uint64(9140), np.uint64(7061), np.uint64(4998), np.uint64(3186), np.uint64(1047) | fix 5 (3DT-663/1293/1262) + fix 7 (3DT-2840/1972) |
| s_local_nocrs | local_nocrs.laz | header.global_encoding | 0 | 16 | fix 5 (3DT-663/1293/1262) + fix 7 (3DT-2840/1972) |
| s_local_nocrs | local_nocrs.laz | header.generating_software | rlas R package | 3Dtrees pc-standard 1.3.0 | fix 5 (3DT-663/1293/1262) + fix 7 (3DT-2840/1972) |
| s_local_nocrs | local_nocrs.laz | header.offset_to_point_data | 397 | 688 | fix 5 (3DT-663/1293/1262) + fix 7 (3DT-2840/1972) |
| s_local_nocrs | local_nocrs.laz | header.legacy_point_count | 50000 | 0 | fix 5 (3DT-663/1293/1262) + fix 7 (3DT-2840/1972) |
| s_local_nocrs | local_nocrs.laz | header.legacy_by_return | [13333, 11235, 9140, 7061, 4998] | [0, 0, 0, 0, 0] | fix 5 (3DT-663/1293/1262) + fix 7 (3DT-2840/1972) |
| s_local_nocrs | local_nocrs.laz | vlrs (user_id, record_id) | [('LASF_Projection', 34735)] | [('LASF_Projection', 2112)] | fix 5 (3DT-663/1293/1262) + fix 7 (3DT-2840/1972) |
| s_local_nocrs | local_nocrs.laz | vlr LASF_Projection/34735 | (0, 'by LAStools of rapidlasso GmbH', b'\x01\x00\x01\x00\x00\x00\x01\x00\x00\x0c\x00\x00\x01\x00r\x13') | (0, 'OGC WKT coordinate system', b'LOCAL_CS["Local coordinates (metres)",LOCAL_DATUM["Unknown local datum",32767],UNIT[" | fix 5 (3DT-663/1293/1262) + fix 7 (3DT-2840/1972) |
| s_local_nocrs | local_nocrs.laz | points | 50000 x 28 B | 50000 x 30 B | fix 5 (3DT-663/1293/1262) + fix 7 (3DT-2840/1972) |
| s_local_nocrs | local_nocrs.log.jsonl | log messages (excluding las_check diagnostics) | [('ERROR', 'CRS is not transformable to epsg:4978'), ('WARN', 'Reoffset dataset to 0,0,0, fake-CRS will be set to EPSG:4 | [('WARN', 'No usable CRS: the coordinates are kept unchanged and marked as local (LOCAL_CS, metres).'), ('WARN', 'Point  | fix 5 (3DT-663/1293/1262) + fix 7 |
| s_lv95_2056 | lv95_2056.json | /before_standardization/crs | {"input":[["PROJCS[\"CH1903+ / LV95\",GEOGCS[\"CH1903+\",DATUM[\"CH1903+\",SPHEROID[\"Bessel 1841\",6377397.155,299.1528 | {"input":[["EPSG:2056"]],"wkt":[["PROJCRS[\"CH1903+ / LV95\",\n    BASEGEOGCRS[\"CH1903+\",\n        DATUM[\"CH1903+\",\ | fix 2 |
| s_lv95_2056 | lv95_2056.json | /after_standardization/crs | {"input":[["PROJCS[\"CH1903+ / LV95\",GEOGCS[\"CH1903+\",DATUM[\"CH1903+\",SPHEROID[\"Bessel 1841\",6377397.155,299.1528 | {"input":[["EPSG:2056"]],"wkt":[["PROJCRS[\"CH1903+ / LV95\",\n    BASEGEOGCRS[\"CH1903+\",\n        DATUM[\"CH1903+\",\ | fix 2 |
| s_lv95_2056 | lv95_2056.laz | header.generating_software | rlas R package | 3Dtrees pc-standard 1.3.0 | fix 7 (3DT-2840/1972) |
| s_lv95_2056 | lv95_2056.laz | vlr LASF_Projection/2112 | (0, 'by LAStools of rapidlasso GmbH', b'PROJCS["CH1903+ / LV95",GEOGCS["CH1903+",DATUM["CH1903+",SPHEROID["Bessel 1841", | (0, 'OGC WKT coordinate system', b'PROJCS["CH1903+ / LV95",GEOGCS["CH1903+",DATUM["CH1903+",SPHEROID["Bessel 1841",63773 | fix 7 (3DT-2840/1972) |
| s_lv95_2056 | lv95_2056.laz | point records |  | 24984 records differ; by dimension: {'scan_angle': 24984} | fix 7 (3DT-2840/1972) |
| s_lv95_2056 | lv95_2056.log.jsonl | log messages (excluding las_check diagnostics) | [] | [('WARN', 'Dropped the VLR LASF_Projection/2112 ("OGC WKT").')] | fix 7 |
| s_ocean_32631 | ocean_32631_convex_hull_wgs84.GeoJSON | (file) | present | absent | fix 5 (3DT-663/1293/1262) + fix 3 |
| s_ocean_32631 | ocean_32631.json | /before_standardization/crs | {"input":[["EPSG:32631"]],"wkt":[["PROJCRS[\"WGS 84 / UTM zone 31N\",\n    BASEGEOGCRS[\"WGS 84\",\n        ENSEMBLE[\"W | {"input":[[null]],"wkt":[[null]]} | fix 5 (3DT-663/1293/1262) + fix 2 + fix 3 |
| s_ocean_32631 | ocean_32631.json | /after_standardization/crs | {"input":[["EPSG:32631"]],"wkt":[["PROJCRS[\"WGS 84 / UTM zone 31N\",\n    BASEGEOGCRS[\"WGS 84\",\n        ENSEMBLE[\"W | {"input":[["local"]],"wkt":[["ENGCRS[\"Local coordinates (metres)\",\n    EDATUM[\"Unknown local datum\"],\n    CS[Carte | fix 5 (3DT-663/1293/1262) + fix 2 + fix 3 |
| s_ocean_32631 | ocean_32631.json | /after_standardization/dimensions (length) | 16 | 18 | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 |
| s_ocean_32631 | ocean_32631.json | /after_standardization/dimensions[10]/name | Synthetic_flag | ScannerChannel | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 |
| s_ocean_32631 | ocean_32631.json | /after_standardization/dimensions[10]/distinct | 2 | 1 | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 |
| s_ocean_32631 | ocean_32631.json | /after_standardization/dimensions[10]/minimum | None | 0 | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 |
| s_ocean_32631 | ocean_32631.json | /after_standardization/dimensions[10]/maximum | None | 0 | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 |
| s_ocean_32631 | ocean_32631.json | /after_standardization/dimensions[10]/average | None | 0 | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 |
| s_ocean_32631 | ocean_32631.json | /after_standardization/dimensions[10]/median | None | 0 | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 |
| s_ocean_32631 | ocean_32631.json | /after_standardization/dimensions[10]/stddev | None | 0 | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 |
| s_ocean_32631 | ocean_32631.json | /after_standardization/dimensions[10]/sumofvals | None | 0 | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 |
| s_ocean_32631 | ocean_32631.json | /after_standardization/dimensions[10]/sumofsqvals | None | 0 | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 |
| s_ocean_32631 | ocean_32631.json | /after_standardization/dimensions[10]/n | None | 50000 | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 |
| s_ocean_32631 | ocean_32631.json | /after_standardization/dimensions[11]/name | Keypoint_flag | Synthetic_flag | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 |
| s_ocean_32631 | ocean_32631.json | /after_standardization/dimensions[12]/name | Withheld_flag | Keypoint_flag | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 |
| s_ocean_32631 | ocean_32631.json | /after_standardization/dimensions[13]/name | ScanAngleRank | Withheld_flag | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 |
| s_ocean_32631 | ocean_32631.json | /after_standardization/dimensions[13]/distinct | 181 | 2 | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 |
| s_ocean_32631 | ocean_32631.json | /after_standardization/dimensions[13]/minimum | -90 | None | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 |
| s_ocean_32631 | ocean_32631.json | /after_standardization/dimensions[13]/maximum | 90 | None | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 |
| s_ocean_32631 | ocean_32631.json | /after_standardization/dimensions[13]/average | 0.2154 | None | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 |
| s_ocean_32631 | ocean_32631.json | /after_standardization/dimensions[13]/median | 0 | None | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 |
| s_ocean_32631 | ocean_32631.json | /after_standardization/dimensions[13]/stddev | 52.172 | None | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 |
| s_ocean_32631 | ocean_32631.json | /after_standardization/dimensions[13]/sumofvals | 10770 | None | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 |
| s_ocean_32631 | ocean_32631.json | /after_standardization/dimensions[13]/sumofsqvals | 136095390 | None | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 |
| s_ocean_32631 | ocean_32631.json | /after_standardization/dimensions[13]/n | 50000 | None | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 |
| s_ocean_32631 | ocean_32631.json | /after_standardization/dimensions[14]/name | UserData | Overlap_flag | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 |
| s_ocean_32631 | ocean_32631.json | /after_standardization/dimensions[14]/distinct | 256 | 1 | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 |
| s_ocean_32631 | ocean_32631.json | /after_standardization/dimensions[14]/minimum | 0 | None | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 |
| s_ocean_32631 | ocean_32631.json | /after_standardization/dimensions[14]/maximum | 255 | None | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 |
| s_ocean_32631 | ocean_32631.json | /after_standardization/dimensions[14]/average | 127.7994 | None | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 |
| s_ocean_32631 | ocean_32631.json | /after_standardization/dimensions[14]/median | 128 | None | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 |
| s_ocean_32631 | ocean_32631.json | /after_standardization/dimensions[14]/stddev | 73.9276 | None | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 |
| s_ocean_32631 | ocean_32631.json | /after_standardization/dimensions[14]/sumofvals | 6389968 | None | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 |
| s_ocean_32631 | ocean_32631.json | /after_standardization/dimensions[14]/sumofsqvals | 1089892654 | None | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 |
| s_ocean_32631 | ocean_32631.json | /after_standardization/dimensions[14]/n | 50000 | None | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 |
| s_ocean_32631 | ocean_32631.json | /after_standardization/dimensions[15]/name | PointSourceID | ScanAngle | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 |
| s_ocean_32631 | ocean_32631.json | /after_standardization/dimensions[15]/distinct | 35005 | 181 | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 |
| s_ocean_32631 | ocean_32631.json | /after_standardization/dimensions[15]/minimum | 1 | -90 | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 |
| s_ocean_32631 | ocean_32631.json | /after_standardization/dimensions[15]/maximum | 65534 | 90 | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 |
| s_ocean_32631 | ocean_32631.json | /after_standardization/dimensions[15]/average | 32790.285 | 0.2154 | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 |
| s_ocean_32631 | ocean_32631.json | /after_standardization/dimensions[15]/median | 32853.5 | 0 | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 |
| s_ocean_32631 | ocean_32631.json | /after_standardization/dimensions[15]/stddev | 18898.2461 | 52.172 | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 |
| s_ocean_32631 | ocean_32631.json | /after_standardization/dimensions[15]/sumofvals | 1639514251 | 10769.9219 | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 |
| s_ocean_32631 | ocean_32631.json | /after_standardization/dimensions[15]/sumofsqvals | 71616967748491 | 136095300.7297 | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 |
| s_ocean_32631 | ocean_32631.laz | header.version | 1.2 | 1.4 | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 (3DT-2840/1972) |
| s_ocean_32631 | ocean_32631.laz | header.point_format | 1 | 6 | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 (3DT-2840/1972) |
| s_ocean_32631 | ocean_32631.laz | header.point_record_length | 28 | 30 | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 (3DT-2840/1972) |
| s_ocean_32631 | ocean_32631.laz | header.number_of_points_by_return | [np.uint64(13216), np.uint64(11216), np.uint64(9119), np.uint64(7203), np.uint64(5145), np.uint64(0), np.uint64(0), np.u | [np.uint64(13216), np.uint64(11216), np.uint64(9119), np.uint64(7203), np.uint64(5145), np.uint64(3046), np.uint64(1055) | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 (3DT-2840/1972) |
| s_ocean_32631 | ocean_32631.laz | header.global_encoding | 0 | 16 | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 (3DT-2840/1972) |
| s_ocean_32631 | ocean_32631.laz | header.generating_software | rlas R package | 3Dtrees pc-standard 1.3.0 | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 (3DT-2840/1972) |
| s_ocean_32631 | ocean_32631.laz | header.offset_to_point_data | 421 | 688 | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 (3DT-2840/1972) |
| s_ocean_32631 | ocean_32631.laz | header.legacy_point_count | 50000 | 0 | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 (3DT-2840/1972) |
| s_ocean_32631 | ocean_32631.laz | header.legacy_by_return | [13216, 11216, 9119, 7203, 5145] | [0, 0, 0, 0, 0] | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 (3DT-2840/1972) |
| s_ocean_32631 | ocean_32631.laz | vlrs (user_id, record_id) | [('LASF_Projection', 34735)] | [('LASF_Projection', 2112)] | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 (3DT-2840/1972) |
| s_ocean_32631 | ocean_32631.laz | vlr LASF_Projection/34735 | (0, 'by LAStools of rapidlasso GmbH', b'\x01\x00\x01\x00\x00\x00\x04\x00\x00\x04\x00\x00\x01\x00\x01\x00\x01\x04\x00\x00 | (0, 'OGC WKT coordinate system', b'LOCAL_CS["Local coordinates (metres)",LOCAL_DATUM["Unknown local datum",32767],UNIT[" | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 (3DT-2840/1972) |
| s_ocean_32631 | ocean_32631.laz | points | 50000 x 28 B | 50000 x 30 B | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 (3DT-2840/1972) |
| s_ocean_32631 | ocean_32631.log.jsonl | log messages (excluding las_check diagnostics) | [('INFO', 'CRS is not NA: FALSE'), ('INFO', 'CRS is transformable to 4978: TRUE'), ('INFO', 'Centroid is within land are | [('WARN', 'CRS WGS 84 / UTM zone 31N not usable: Neither the centre (3.3064, 54.1478) nor a corner of the data lies on l | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767_convex_hull_wgs84.GeoJSON | (file) | absent | present | fix 2 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /before_standardization/crs | {"input":[[null]],"wkt":[[null]]} | {"input":[["EPSG:31983"]],"wkt":[["PROJCRS[\"SIRGAS 2000 / UTM zone 23S\",\n    BASEGEOGCRS[\"SIRGAS 2000\",\n        DA | fix 2 + fix 2 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/bbox/xmin | 0 | 330000.007 | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/bbox/ymin | 0 | 7390000.002 | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/bbox/xmax | 29.99 | 330029.997 | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/bbox/ymax | 29.997 | 7390029.999 | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/crs | {"input":[["EPSG:4978"]],"wkt":[["GEODCRS[\"WGS 84\",\n    ENSEMBLE[\"World Geodetic System 1984 ensemble\",\n        ME | {"input":[["EPSG:31983"]],"wkt":[["PROJCRS[\"SIRGAS 2000 / UTM zone 23S\",\n    BASEGEOGCRS[\"SIRGAS 2000\",\n        DA | fix 2 + fix 2 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions (length) | 16 | 18 | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[0]/minimum | 0 | 330000.007 | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[0]/maximum | 29.99 | 330029.997 | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[0]/average | 14.9366 | 330014.9436 | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[0]/median | 14.882 | 330014.889 | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[0]/sumofvals | 298732.776 | 6600298872.776 | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[0]/sumofsqvals | 5946232.3772 | 2178197261982575.5 | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[1]/minimum | 0 | 7390000.002 | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[1]/maximum | 29.997 | 7390029.999 | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[1]/average | 15.0061 | 7390015.0081 | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[1]/median | 14.9845 | 7390014.9865 | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[1]/sumofvals | 300122.966 | 147800300162.966 | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[1]/sumofsqvals | 6002085.9755 | 1.0922464364146408e+18 | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[2]/minimum | 0 | 750.003 | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[2]/maximum | 24.996 | 774.999 | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[2]/average | 12.4394 | 762.4424 | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[2]/median | 12.441 | 762.444 | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[2]/sumofvals | 248788.835 | 15248848.835 | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[2]/sumofsqvals | 4144120.9244 | 11627418866.3374 | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[10]/name | Synthetic_flag | ScannerChannel | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[10]/distinct | 2 | 1 | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[10]/minimum | None | 0 | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[10]/maximum | None | 0 | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[10]/average | None | 0 | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[10]/median | None | 0 | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[10]/stddev | None | 0 | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[10]/sumofvals | None | 0 | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[10]/sumofsqvals | None | 0 | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[10]/n | None | 20000 | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[11]/name | Keypoint_flag | Synthetic_flag | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[12]/name | Withheld_flag | Keypoint_flag | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[13]/name | ScanAngleRank | Withheld_flag | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[13]/distinct | 181 | 2 | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[13]/minimum | -90 | None | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[13]/maximum | 90 | None | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[13]/average | -0.6647 | None | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[13]/median | -1 | None | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[13]/stddev | 52.1106 | None | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[13]/sumofvals | -13294 | None | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[13]/sumofsqvals | 54316314 | None | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[13]/n | 20000 | None | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[14]/name | UserData | Overlap_flag | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[14]/distinct | 256 | 1 | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[14]/minimum | 0 | None | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[14]/maximum | 255 | None | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[14]/average | 126.9103 | None | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[14]/median | 127 | None | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[14]/stddev | 74.0904 | None | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[14]/sumofvals | 2538206 | None | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[14]/sumofsqvals | 431906800 | None | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[14]/n | 20000 | None | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[15]/name | PointSourceID | ScanAngle | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[15]/distinct | 17276 | 181 | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[15]/minimum | 3 | -90 | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[15]/maximum | 65526 | 90 | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[15]/average | 32725.0003 | -0.6647 | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[15]/median | 32681 | -1.002 | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[15]/stddev | 18987.1104 | 52.1105 | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[15]/sumofvals | 654500005 | -13293.7081 | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.json | /after_standardization/dimensions[15]/sumofsqvals | 28628359578023 | 54316292.2054 | fix 2 + fix 7 |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.laz | header.version | 1.2 | 1.4 | fix 2 + fix 7 (3DT-2840/1972) |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.laz | header.point_format | 1 | 6 | fix 2 + fix 7 (3DT-2840/1972) |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.laz | header.point_record_length | 28 | 30 | fix 2 + fix 7 (3DT-2840/1972) |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.laz | header.mins | [np.float64(0.0), np.float64(8589934.592), np.float64(0.0)] | [np.float64(330000.007), np.float64(7390000.002), np.float64(750.003)] | fix 2 + fix 7 (3DT-2840/1972) |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.laz | header.maxs | [np.float64(29.989999999990687), np.float64(8589964.589), np.float64(24.99599999999998)] | [np.float64(330029.997), np.float64(7390029.999), np.float64(774.999)] | fix 2 + fix 7 (3DT-2840/1972) |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.laz | header.number_of_points_by_return | [np.uint64(5304), np.uint64(4399), np.uint64(3789), np.uint64(2897), np.uint64(2027), np.uint64(0), np.uint64(0), np.uin | [np.uint64(5304), np.uint64(4399), np.uint64(3789), np.uint64(2897), np.uint64(2027), np.uint64(1192), np.uint64(392), n | fix 2 + fix 7 (3DT-2840/1972) |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.laz | header.global_encoding | 0 | 16 | fix 2 + fix 7 (3DT-2840/1972) |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.laz | header.generating_software | rlas R package | 3Dtrees pc-standard 1.3.0 | fix 2 + fix 7 (3DT-2840/1972) |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.laz | header.offset_to_point_data | 1125 | 1189 | fix 2 + fix 7 (3DT-2840/1972) |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.laz | header.legacy_point_count | 20000 | 0 | fix 2 + fix 7 (3DT-2840/1972) |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.laz | header.legacy_by_return | [5304, 4399, 3789, 2897, 2027] | [0, 0, 0, 0, 0] | fix 2 + fix 7 (3DT-2840/1972) |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.laz | vlrs (user_id, record_id) | [('LASF_Projection', 34735), ('LASF_Projection', 2112)] | [('LASF_Projection', 2112)] | fix 2 + fix 7 (3DT-2840/1972) |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.laz | vlr LASF_Projection/34735 | (0, 'by LAStools of rapidlasso GmbH', b'\x01\x00\x01\x00\x00\x00\x02\x00\x00\x04\x00\x00\x01\x00\x01\x00\x00\x0c\x00\x00 | (0, 'OGC WKT coordinate system', b'PROJCS["SIRGAS 2000 / UTM zone 23S",GEOGCS["SIRGAS 2000",DATUM["Sistema_de_Referencia | fix 2 + fix 7 (3DT-2840/1972) |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.laz | points | 20000 x 28 B | 20000 x 30 B | fix 2 + fix 7 (3DT-2840/1972) |
| s_p1368_las12_wkt_geokeys32767 | p1368_las12_wkt_geokeys32767.log.jsonl | log messages (excluding las_check diagnostics) | [('INFO', 'CRS is not NA: TRUE'), ('WARN', 'CRS is NA'), ('ERROR', 'CRS is not transformable to epsg:4978'), ('WARN', 'R | [('INFO', 'CRS is not NA: FALSE'), ('INFO', 'CRS is transformable to 4978: TRUE'), ('INFO', 'Centroid is within land are | fix 2 + fix 7 |
| s_p1939_25832_on_local | p1939_25832_on_local_convex_hull_wgs84.GeoJSON | (file) | present | absent | fix 5 (3DT-663/1293/1262) + fix 3 |
| s_p1939_25832_on_local | p1939_25832_on_local.json | /before_standardization/crs | {"input":[["PROJCS[\"ETRS89 / UTM zone 32N\",GEOGCS[\"ETRS89\",DATUM[\"European_Terrestrial_Reference_System_1989\",SPHE | {"input":[[null]],"wkt":[[null]]} | fix 5 (3DT-663/1293/1262) + fix 2 + fix 3 |
| s_p1939_25832_on_local | p1939_25832_on_local.json | /after_standardization/crs | {"input":[["PROJCS[\"ETRS89 / UTM zone 32N\",GEOGCS[\"ETRS89\",DATUM[\"European_Terrestrial_Reference_System_1989\",SPHE | {"input":[["local"]],"wkt":[["ENGCRS[\"Local coordinates (metres)\",\n    EDATUM[\"Unknown local datum\"],\n    CS[Carte | fix 5 (3DT-663/1293/1262) + fix 2 + fix 3 |
| s_p1939_25832_on_local | p1939_25832_on_local.laz | header.generating_software | rlas R package | 3Dtrees pc-standard 1.3.0 | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 (3DT-2840/1972) |
| s_p1939_25832_on_local | p1939_25832_on_local.laz | header.offset_to_point_data | 1156 | 688 | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 (3DT-2840/1972) |
| s_p1939_25832_on_local | p1939_25832_on_local.laz | vlr LASF_Projection/2112 | (0, 'by LAStools of rapidlasso GmbH', b'PROJCS["ETRS89 / UTM zone 32N",GEOGCS["ETRS89",DATUM["European_Terrestrial_Refer | (0, 'OGC WKT coordinate system', b'LOCAL_CS["Local coordinates (metres)",LOCAL_DATUM["Unknown local datum",32767],UNIT[" | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 (3DT-2840/1972) |
| s_p1939_25832_on_local | p1939_25832_on_local.laz | point records |  | 9979 records differ; by dimension: {'scan_angle': 9979} | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 (3DT-2840/1972) |
| s_p1939_25832_on_local | p1939_25832_on_local.log.jsonl | log messages (excluding las_check diagnostics) | [('INFO', 'CRS is not NA: FALSE'), ('INFO', 'CRS is transformable to 4978: TRUE'), ('INFO', 'Centroid is within land are | [('WARN', 'CRS ETRS89 / UTM zone 32N not usable: The data (centre 4.5114, 0.0002) lie outside the area of use of ETRS89  | fix 5 (3DT-663/1293/1262) + fix 3 + fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions (length) | 15 | 18 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[3]/name | Intensity | gpstime | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[3]/distinct | 35001 | 1 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[3]/minimum | 1 | 0 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[3]/maximum | 65535 | 0 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[3]/average | 32799.6569 | 0 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[3]/median | 32874 | 0 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[3]/stddev | 18965.1343 | 0 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[3]/sumofvals | 1639982844 | 0 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[3]/sumofsqvals | 71774330757956 | 0 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[4]/name | ReturnNumber | Intensity | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[4]/distinct | 7 | 35001 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[4]/maximum | 7 | 65535 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[4]/average | 2.8462 | 32799.6569 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[4]/median | 3 | 32874 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[4]/stddev | 1.6381 | 18965.1343 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[4]/sumofvals | 142311 | 1639982844 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[4]/sumofsqvals | 539215 | 71774330757956 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[5]/name | NumberOfReturns | ReturnNumber | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[5]/average | 3.9828 | 2.8462 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[5]/median | 4 | 3 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[5]/stddev | 2.0012 | 1.6381 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[5]/sumofvals | 199141 | 142311 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[5]/sumofsqvals | 993387 | 539215 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[6]/name | ScanDirectionFlag | NumberOfReturns | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[6]/distinct | 2 | 7 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[6]/minimum | 0 | 1 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[6]/maximum | 1 | 7 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[6]/average | 0.4993 | 3.9828 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[6]/median | 0 | 4 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[6]/stddev | 0.5 | 2.0012 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[6]/sumofvals | 24967 | 199141 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[6]/sumofsqvals | 24967 | 993387 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[7]/name | EdgeOfFlightline | ScanDirectionFlag | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[7]/average | 0.4947 | 0.4993 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[7]/sumofvals | 24736 | 24967 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[7]/sumofsqvals | 24736 | 24967 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[8]/name | Classification | EdgeOfFlightline | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[8]/distinct | 32 | 2 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[8]/maximum | 31 | 1 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[8]/average | 15.493 | 0.4947 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[8]/median | 16 | 0 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[8]/stddev | 9.2509 | 0.5 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[8]/sumofvals | 774648 | 24736 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[8]/sumofsqvals | 16280436 | 24736 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[9]/name | Synthetic_flag | Classification | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[9]/distinct | 2 | 32 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[9]/minimum | None | 0 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[9]/maximum | None | 31 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[9]/average | None | 15.493 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[9]/median | None | 16 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[9]/stddev | None | 9.2509 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[9]/sumofvals | None | 774648 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[9]/sumofsqvals | None | 16280436 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[9]/n | None | 50000 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[10]/name | Keypoint_flag | ScannerChannel | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[10]/distinct | 2 | 1 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[10]/minimum | None | 0 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[10]/maximum | None | 0 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[10]/average | None | 0 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[10]/median | None | 0 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[10]/stddev | None | 0 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[10]/sumofvals | None | 0 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[10]/sumofsqvals | None | 0 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[10]/n | None | 50000 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[11]/name | Withheld_flag | Synthetic_flag | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[12]/name | ScanAngleRank | Keypoint_flag | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[12]/distinct | 181 | 2 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[12]/minimum | -90 | None | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[12]/maximum | 90 | None | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[12]/average | -0.1323 | None | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[12]/median | 0 | None | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[12]/stddev | 52.2849 | None | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[12]/sumofvals | -6614 | None | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[12]/sumofsqvals | 136683934 | None | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[12]/n | 50000 | None | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[13]/name | UserData | Withheld_flag | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[13]/distinct | 256 | 2 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[13]/minimum | 0 | None | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[13]/maximum | 255 | None | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[13]/average | 127.3591 | None | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[13]/median | 128 | None | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[13]/stddev | 74.0538 | None | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[13]/sumofvals | 6367955 | None | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[13]/sumofsqvals | 1085209735 | None | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[13]/n | 50000 | None | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[14]/name | PointSourceID | Overlap_flag | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[14]/distinct | 35079 | 1 | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[14]/minimum | 1 | None | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[14]/maximum | 65535 | None | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[14]/average | 32967.8914 | None | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[14]/median | 33123.5 | None | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[14]/stddev | 18908.1282 | None | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[14]/sumofvals | 1648394572 | None | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[14]/sumofsqvals | 72219601329270 | None | fix 7 |
| s_pf0_utm | pf0_utm.json | /after_standardization/dimensions[14]/n | 50000 | None | fix 7 |
| s_pf0_utm | pf0_utm.laz | header.version | 1.2 | 1.4 | fix 7 (3DT-2840/1972) |
| s_pf0_utm | pf0_utm.laz | header.point_format | 0 | 6 | fix 7 (3DT-2840/1972) |
| s_pf0_utm | pf0_utm.laz | header.point_record_length | 20 | 30 | fix 7 (3DT-2840/1972) |
| s_pf0_utm | pf0_utm.laz | header.number_of_points_by_return | [np.uint64(13361), np.uint64(11311), np.uint64(9062), np.uint64(7230), np.uint64(4999), np.uint64(0), np.uint64(0), np.u | [np.uint64(13361), np.uint64(11311), np.uint64(9062), np.uint64(7230), np.uint64(4999), np.uint64(3032), np.uint64(1005) | fix 7 (3DT-2840/1972) |
| s_pf0_utm | pf0_utm.laz | header.global_encoding | 0 | 16 | fix 7 (3DT-2840/1972) |
| s_pf0_utm | pf0_utm.laz | header.generating_software | rlas R package | 3Dtrees pc-standard 1.3.0 | fix 7 (3DT-2840/1972) |
| s_pf0_utm | pf0_utm.laz | header.offset_to_point_data | 415 | 1156 | fix 7 (3DT-2840/1972) |
| s_pf0_utm | pf0_utm.laz | header.legacy_point_count | 50000 | 0 | fix 7 (3DT-2840/1972) |
| s_pf0_utm | pf0_utm.laz | header.legacy_by_return | [13361, 11311, 9062, 7230, 4999] | [0, 0, 0, 0, 0] | fix 7 (3DT-2840/1972) |
| s_pf0_utm | pf0_utm.laz | vlrs (user_id, record_id) | [('LASF_Projection', 34735)] | [('LASF_Projection', 2112)] | fix 7 (3DT-2840/1972) |
| s_pf0_utm | pf0_utm.laz | vlr LASF_Projection/34735 | (0, 'by LAStools of rapidlasso GmbH', b'\x01\x00\x01\x00\x00\x00\x04\x00\x00\x04\x00\x00\x01\x00\x01\x00\x01\x04\x00\x00 | (0, 'OGC WKT coordinate system', b'PROJCS["ETRS89 / UTM zone 32N",GEOGCS["ETRS89",DATUM["European_Terrestrial_Reference_ | fix 7 (3DT-2840/1972) |
| s_pf0_utm | pf0_utm.laz | points | 50000 x 20 B | 50000 x 30 B | fix 7 (3DT-2840/1972) |
| s_pf0_utm | pf0_utm.log.jsonl | log messages (excluding las_check diagnostics) | [] | [('WARN', 'Point data format 0 written as 6 (LAS 1.4).'), ('WARN', 'The input has no GPS time; it is written as 0.'), (' | fix 7 |
| s_pf10_utm | exit status | rc | 1 | 0 | fix 7 |
| s_pf10_utm | exit status | error | Error in data.table::uniqueN(vec, na.rm = TRUE) : x must be an atomic vector or a data.frame/data.table | None | fix 7 |
| s_pf10_utm | pf10_utm.json | (file) | absent | present | fix 7 |
| s_pf10_utm | pf10_utm.laz | (file) | absent | present | fix 7 |
| s_pf10_utm | pf10_utm_convex_hull_wgs84.GeoJSON | (file) | absent | present | fix 7 |
| s_pf10_utm | pf10_utm.log.jsonl | log messages (excluding las_check diagnostics) | [] | [('INFO', 'LAS file loaded successfully'), ('INFO', 'Number of points: 50000'), ('INFO', 'Point format: 10'), ('INFO', ' | fix 7 + fix 7 |
| s_pf1_utm | pf1_utm.json | /after_standardization/dimensions (length) | 16 | 18 | fix 7 |
| s_pf1_utm | pf1_utm.json | /after_standardization/dimensions[10]/name | Synthetic_flag | ScannerChannel | fix 7 |
| s_pf1_utm | pf1_utm.json | /after_standardization/dimensions[10]/distinct | 2 | 1 | fix 7 |
| s_pf1_utm | pf1_utm.json | /after_standardization/dimensions[10]/minimum | None | 0 | fix 7 |
| s_pf1_utm | pf1_utm.json | /after_standardization/dimensions[10]/maximum | None | 0 | fix 7 |
| s_pf1_utm | pf1_utm.json | /after_standardization/dimensions[10]/average | None | 0 | fix 7 |
| s_pf1_utm | pf1_utm.json | /after_standardization/dimensions[10]/median | None | 0 | fix 7 |
| s_pf1_utm | pf1_utm.json | /after_standardization/dimensions[10]/stddev | None | 0 | fix 7 |
| s_pf1_utm | pf1_utm.json | /after_standardization/dimensions[10]/sumofvals | None | 0 | fix 7 |
| s_pf1_utm | pf1_utm.json | /after_standardization/dimensions[10]/sumofsqvals | None | 0 | fix 7 |
| s_pf1_utm | pf1_utm.json | /after_standardization/dimensions[10]/n | None | 50000 | fix 7 |
| s_pf1_utm | pf1_utm.json | /after_standardization/dimensions[11]/name | Keypoint_flag | Synthetic_flag | fix 7 |
| s_pf1_utm | pf1_utm.json | /after_standardization/dimensions[12]/name | Withheld_flag | Keypoint_flag | fix 7 |
| s_pf1_utm | pf1_utm.json | /after_standardization/dimensions[13]/name | ScanAngleRank | Withheld_flag | fix 7 |
| s_pf1_utm | pf1_utm.json | /after_standardization/dimensions[13]/distinct | 181 | 2 | fix 7 |
| s_pf1_utm | pf1_utm.json | /after_standardization/dimensions[13]/minimum | -90 | None | fix 7 |
| s_pf1_utm | pf1_utm.json | /after_standardization/dimensions[13]/maximum | 90 | None | fix 7 |
| s_pf1_utm | pf1_utm.json | /after_standardization/dimensions[13]/average | 0.0186 | None | fix 7 |
| s_pf1_utm | pf1_utm.json | /after_standardization/dimensions[13]/median | 0 | None | fix 7 |
| s_pf1_utm | pf1_utm.json | /after_standardization/dimensions[13]/stddev | 52.284 | None | fix 7 |
| s_pf1_utm | pf1_utm.json | /after_standardization/dimensions[13]/sumofvals | 931 | None | fix 7 |
| s_pf1_utm | pf1_utm.json | /after_standardization/dimensions[13]/sumofsqvals | 136677953 | None | fix 7 |
| s_pf1_utm | pf1_utm.json | /after_standardization/dimensions[13]/n | 50000 | None | fix 7 |
| s_pf1_utm | pf1_utm.json | /after_standardization/dimensions[14]/name | UserData | Overlap_flag | fix 7 |
| s_pf1_utm | pf1_utm.json | /after_standardization/dimensions[14]/distinct | 256 | 1 | fix 7 |
| s_pf1_utm | pf1_utm.json | /after_standardization/dimensions[14]/minimum | 0 | None | fix 7 |
| s_pf1_utm | pf1_utm.json | /after_standardization/dimensions[14]/maximum | 255 | None | fix 7 |
| s_pf1_utm | pf1_utm.json | /after_standardization/dimensions[14]/average | 128.013 | None | fix 7 |
| s_pf1_utm | pf1_utm.json | /after_standardization/dimensions[14]/median | 128 | None | fix 7 |
| s_pf1_utm | pf1_utm.json | /after_standardization/dimensions[14]/stddev | 73.7108 | None | fix 7 |
| s_pf1_utm | pf1_utm.json | /after_standardization/dimensions[14]/sumofvals | 6400649 | None | fix 7 |
| s_pf1_utm | pf1_utm.json | /after_standardization/dimensions[14]/sumofsqvals | 1091024837 | None | fix 7 |
| s_pf1_utm | pf1_utm.json | /after_standardization/dimensions[14]/n | 50000 | None | fix 7 |
| s_pf1_utm | pf1_utm.json | /after_standardization/dimensions[15]/name | PointSourceID | ScanAngle | fix 7 |
| s_pf1_utm | pf1_utm.json | /after_standardization/dimensions[15]/distinct | 34934 | 181 | fix 7 |
| s_pf1_utm | pf1_utm.json | /after_standardization/dimensions[15]/minimum | 0 | -90 | fix 7 |
| s_pf1_utm | pf1_utm.json | /after_standardization/dimensions[15]/maximum | 65535 | 90 | fix 7 |
| s_pf1_utm | pf1_utm.json | /after_standardization/dimensions[15]/average | 32908.8764 | 0.0186 | fix 7 |
| s_pf1_utm | pf1_utm.json | /after_standardization/dimensions[15]/median | 33041 | 0 | fix 7 |
| s_pf1_utm | pf1_utm.json | /after_standardization/dimensions[15]/stddev | 18886.77 | 52.284 | fix 7 |
| s_pf1_utm | pf1_utm.json | /after_standardization/dimensions[15]/sumofvals | 1645443819 | 931.2597 | fix 7 |
| s_pf1_utm | pf1_utm.json | /after_standardization/dimensions[15]/sumofsqvals | 71984854610737 | 136677959.4737 | fix 7 |
| s_pf1_utm | pf1_utm.laz | header.version | 1.2 | 1.4 | fix 7 (3DT-2840/1972) |
| s_pf1_utm | pf1_utm.laz | header.point_format | 1 | 6 | fix 7 (3DT-2840/1972) |
| s_pf1_utm | pf1_utm.laz | header.point_record_length | 28 | 30 | fix 7 (3DT-2840/1972) |
| s_pf1_utm | pf1_utm.laz | header.number_of_points_by_return | [np.uint64(13414), np.uint64(11227), np.uint64(9073), np.uint64(7202), np.uint64(5098), np.uint64(0), np.uint64(0), np.u | [np.uint64(13414), np.uint64(11227), np.uint64(9073), np.uint64(7202), np.uint64(5098), np.uint64(2985), np.uint64(1001) | fix 7 (3DT-2840/1972) |
| s_pf1_utm | pf1_utm.laz | header.global_encoding | 0 | 16 | fix 7 (3DT-2840/1972) |
| s_pf1_utm | pf1_utm.laz | header.generating_software | rlas R package | 3Dtrees pc-standard 1.3.0 | fix 7 (3DT-2840/1972) |
| s_pf1_utm | pf1_utm.laz | header.offset_to_point_data | 421 | 1156 | fix 7 (3DT-2840/1972) |
| s_pf1_utm | pf1_utm.laz | header.legacy_point_count | 50000 | 0 | fix 7 (3DT-2840/1972) |
| s_pf1_utm | pf1_utm.laz | header.legacy_by_return | [13414, 11227, 9073, 7202, 5098] | [0, 0, 0, 0, 0] | fix 7 (3DT-2840/1972) |
| s_pf1_utm | pf1_utm.laz | vlrs (user_id, record_id) | [('LASF_Projection', 34735)] | [('LASF_Projection', 2112)] | fix 7 (3DT-2840/1972) |
| s_pf1_utm | pf1_utm.laz | vlr LASF_Projection/34735 | (0, 'by LAStools of rapidlasso GmbH', b'\x01\x00\x01\x00\x00\x00\x04\x00\x00\x04\x00\x00\x01\x00\x01\x00\x01\x04\x00\x00 | (0, 'OGC WKT coordinate system', b'PROJCS["ETRS89 / UTM zone 32N",GEOGCS["ETRS89",DATUM["European_Terrestrial_Reference_ | fix 7 (3DT-2840/1972) |
| s_pf1_utm | pf1_utm.laz | points | 50000 x 28 B | 50000 x 30 B | fix 7 (3DT-2840/1972) |
| s_pf1_utm | pf1_utm.log.jsonl | log messages (excluding las_check diagnostics) | [] | [('WARN', 'Point data format 1 written as 6 (LAS 1.4).'), ('WARN', 'Legacy scan angle ranks (whole degrees) were convert | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions (length) | 18 | 21 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[3]/name | Intensity | gpstime | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[3]/distinct | 34853 | 1 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[3]/maximum | 65534 | 0 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[3]/average | 32864.6915 | 0 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[3]/median | 32835.5 | 0 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[3]/stddev | 18949.5641 | 0 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[3]/sumofvals | 1643234574 | 0 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[3]/sumofsqvals | 71958337273640 | 0 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[4]/name | ReturnNumber | Intensity | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[4]/distinct | 7 | 34853 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[4]/minimum | 1 | 0 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[4]/maximum | 7 | 65534 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[4]/average | 2.847 | 32864.6915 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[4]/median | 3 | 32835.5 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[4]/stddev | 1.6416 | 18949.5641 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[4]/sumofvals | 142348 | 1643234574 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[4]/sumofsqvals | 539998 | 71958337273640 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[5]/name | NumberOfReturns | ReturnNumber | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[5]/average | 3.9875 | 2.847 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[5]/median | 4 | 3 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[5]/stddev | 2.0022 | 1.6416 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[5]/sumofvals | 199376 | 142348 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[5]/sumofsqvals | 995458 | 539998 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[6]/name | ScanDirectionFlag | NumberOfReturns | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[6]/distinct | 2 | 7 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[6]/minimum | 0 | 1 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[6]/maximum | 1 | 7 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[6]/average | 0.5 | 3.9875 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[6]/median | 0 | 4 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[6]/stddev | 0.5 | 2.0022 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[6]/sumofvals | 24999 | 199376 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[6]/sumofsqvals | 24999 | 995458 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[7]/name | EdgeOfFlightline | ScanDirectionFlag | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[7]/average | 0.501 | 0.5 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[7]/median | 1 | 0 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[7]/sumofvals | 25048 | 24999 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[7]/sumofsqvals | 25048 | 24999 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[8]/name | Classification | EdgeOfFlightline | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[8]/distinct | 32 | 2 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[8]/maximum | 31 | 1 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[8]/average | 15.4368 | 0.501 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[8]/median | 15 | 1 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[8]/stddev | 9.2231 | 0.5 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[8]/sumofvals | 771842 | 25048 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[8]/sumofsqvals | 16167954 | 25048 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[9]/name | Synthetic_flag | Classification | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[9]/distinct | 2 | 32 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[9]/minimum | None | 0 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[9]/maximum | None | 31 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[9]/average | None | 15.4368 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[9]/median | None | 15 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[9]/stddev | None | 9.2231 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[9]/sumofvals | None | 771842 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[9]/sumofsqvals | None | 16167954 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[9]/n | None | 50000 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[10]/name | Keypoint_flag | ScannerChannel | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[10]/distinct | 2 | 1 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[10]/minimum | None | 0 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[10]/maximum | None | 0 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[10]/average | None | 0 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[10]/median | None | 0 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[10]/stddev | None | 0 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[10]/sumofvals | None | 0 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[10]/sumofsqvals | None | 0 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[10]/n | None | 50000 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[11]/name | Withheld_flag | Synthetic_flag | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[12]/name | ScanAngleRank | Keypoint_flag | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[12]/distinct | 181 | 2 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[12]/minimum | -90 | None | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[12]/maximum | 90 | None | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[12]/average | 0.1317 | None | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[12]/median | 0 | None | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[12]/stddev | 52.3982 | None | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[12]/sumofvals | 6584 | None | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[12]/sumofsqvals | 137276460 | None | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[12]/n | 50000 | None | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[13]/name | UserData | Withheld_flag | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[13]/distinct | 256 | 2 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[13]/minimum | 0 | None | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[13]/maximum | 255 | None | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[13]/average | 127.392 | None | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[13]/median | 127 | None | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[13]/stddev | 74.0176 | None | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[13]/sumofvals | 6369598 | None | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[13]/sumofsqvals | 1085360720 | None | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[13]/n | 50000 | None | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[14]/name | PointSourceID | Overlap_flag | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[14]/distinct | 34984 | 1 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[14]/minimum | 0 | None | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[14]/maximum | 65534 | None | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[14]/average | 32745.8331 | None | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[14]/median | 32692 | None | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[14]/stddev | 18903.2832 | None | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[14]/sumofvals | 1637291656 | None | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[14]/sumofsqvals | 71480827783898 | None | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[14]/n | 50000 | None | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[15]/name | R | ScanAngle | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[15]/distinct | 34901 | 181 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[15]/minimum | 0 | -90 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[15]/maximum | 65528 | 90 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[15]/average | 32800.4625 | 0.1317 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[15]/median | 32792 | 0 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[15]/stddev | 18932.2039 | 52.3981 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[15]/sumofvals | 1640023125 | 6584.13 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[15]/sumofsqvals | 71714575891891 | 137276410.0706 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[16]/name | G | UserData | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[16]/distinct | 35092 | 256 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[16]/minimum | 4 | 0 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[16]/maximum | 65535 | 255 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[16]/average | 32797.4683 | 127.392 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[16]/median | 32761.5 | 127 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[16]/stddev | 18965.0753 | 74.0176 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[16]/sumofvals | 1639873416 | 6369598 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[16]/sumofsqvals | 71767040866674 | 1085360720 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[17]/name | B | PointSourceID | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[17]/distinct | 34874 | 34984 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[17]/minimum | 1 | 0 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[17]/maximum | 65535 | 65534 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[17]/average | 32783.6191 | 32745.8331 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[17]/median | 32889.5 | 32692 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[17]/stddev | 18997.0432 | 18903.2832 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[17]/sumofvals | 1639180956 | 1637291656 | fix 7 |
| s_pf2_utm | pf2_utm.json | /after_standardization/dimensions[17]/sumofsqvals | 71782305829322 | 71480827783898 | fix 7 |
| s_pf2_utm | pf2_utm.laz | header.version | 1.2 | 1.4 | fix 7 (3DT-2840/1972) |
| s_pf2_utm | pf2_utm.laz | header.point_format | 2 | 7 | fix 7 (3DT-2840/1972) |
| s_pf2_utm | pf2_utm.laz | header.point_record_length | 26 | 36 | fix 7 (3DT-2840/1972) |
| s_pf2_utm | pf2_utm.laz | header.number_of_points_by_return | [np.uint64(13328), np.uint64(11439), np.uint64(9031), np.uint64(7060), np.uint64(5061), np.uint64(0), np.uint64(0), np.u | [np.uint64(13328), np.uint64(11439), np.uint64(9031), np.uint64(7060), np.uint64(5061), np.uint64(3063), np.uint64(1018) | fix 7 (3DT-2840/1972) |
| s_pf2_utm | pf2_utm.laz | header.global_encoding | 0 | 16 | fix 7 (3DT-2840/1972) |
| s_pf2_utm | pf2_utm.laz | header.generating_software | rlas R package | 3Dtrees pc-standard 1.3.0 | fix 7 (3DT-2840/1972) |
| s_pf2_utm | pf2_utm.laz | header.offset_to_point_data | 421 | 1162 | fix 7 (3DT-2840/1972) |
| s_pf2_utm | pf2_utm.laz | header.legacy_point_count | 50000 | 0 | fix 7 (3DT-2840/1972) |
| s_pf2_utm | pf2_utm.laz | header.legacy_by_return | [13328, 11439, 9031, 7060, 5061] | [0, 0, 0, 0, 0] | fix 7 (3DT-2840/1972) |
| s_pf2_utm | pf2_utm.laz | vlrs (user_id, record_id) | [('LASF_Projection', 34735)] | [('LASF_Projection', 2112)] | fix 7 (3DT-2840/1972) |
| s_pf2_utm | pf2_utm.laz | vlr LASF_Projection/34735 | (0, 'by LAStools of rapidlasso GmbH', b'\x01\x00\x01\x00\x00\x00\x04\x00\x00\x04\x00\x00\x01\x00\x01\x00\x01\x04\x00\x00 | (0, 'OGC WKT coordinate system', b'PROJCS["ETRS89 / UTM zone 32N",GEOGCS["ETRS89",DATUM["European_Terrestrial_Reference_ | fix 7 (3DT-2840/1972) |
| s_pf2_utm | pf2_utm.laz | points | 50000 x 26 B | 50000 x 36 B | fix 7 (3DT-2840/1972) |
| s_pf2_utm | pf2_utm.log.jsonl | log messages (excluding las_check diagnostics) | [] | [('WARN', 'Point data format 2 written as 7 (LAS 1.4).'), ('WARN', 'The input has no GPS time; it is written as 0.'), (' | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions (length) | 17 | 21 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[4]/name | ReturnNumber | Intensity | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[4]/distinct | 7 | 1 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[4]/minimum | 1 | 0 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[4]/maximum | 7 | 0 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[4]/average | 2.8657 | 0 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[4]/median | 3 | 0 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[4]/stddev | 1.6461 | 0 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[4]/sumofvals | 143287 | 0 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[4]/sumofsqvals | 546105 | 0 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[5]/name | NumberOfReturns | ReturnNumber | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[5]/average | 4.0038 | 2.8657 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[5]/median | 4 | 3 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[5]/stddev | 1.9917 | 1.6461 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[5]/sumofvals | 200189 | 143287 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[5]/sumofsqvals | 999861 | 546105 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[6]/name | ScanDirectionFlag | NumberOfReturns | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[6]/distinct | 2 | 7 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[6]/minimum | 0 | 1 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[6]/maximum | 1 | 7 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[6]/average | 0.4995 | 4.0038 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[6]/median | 0 | 4 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[6]/stddev | 0.5 | 1.9917 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[6]/sumofvals | 24977 | 200189 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[6]/sumofsqvals | 24977 | 999861 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[7]/name | EdgeOfFlightline | ScanDirectionFlag | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[7]/average | 0.4982 | 0.4995 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[7]/sumofvals | 24911 | 24977 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[7]/sumofsqvals | 24911 | 24977 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[8]/name | Classification | EdgeOfFlightline | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[8]/distinct | 32 | 2 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[8]/maximum | 31 | 1 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[8]/average | 15.4738 | 0.4982 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[8]/median | 15 | 0 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[8]/stddev | 9.2333 | 0.5 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[8]/sumofvals | 773690 | 24911 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[8]/sumofsqvals | 16234568 | 24911 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[9]/name | Synthetic_flag | Classification | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[9]/distinct | 2 | 32 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[9]/minimum | None | 0 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[9]/maximum | None | 31 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[9]/average | None | 15.4738 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[9]/median | None | 15 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[9]/stddev | None | 9.2333 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[9]/sumofvals | None | 773690 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[9]/sumofsqvals | None | 16234568 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[9]/n | None | 50000 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[10]/name | Keypoint_flag | ScannerChannel | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[10]/distinct | 2 | 1 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[10]/minimum | None | 0 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[10]/maximum | None | 0 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[10]/average | None | 0 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[10]/median | None | 0 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[10]/stddev | None | 0 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[10]/sumofvals | None | 0 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[10]/sumofsqvals | None | 0 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[10]/n | None | 50000 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[11]/name | Withheld_flag | Synthetic_flag | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[12]/name | ScanAngleRank | Keypoint_flag | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[12]/distinct | 181 | 2 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[12]/minimum | -90 | None | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[12]/maximum | 90 | None | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[12]/average | 0.2074 | None | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[12]/median | 0 | None | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[12]/stddev | 52.1497 | None | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[12]/sumofvals | 10372 | None | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[12]/sumofsqvals | 135978838 | None | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[12]/n | 50000 | None | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[13]/name | PointSourceID | Withheld_flag | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[13]/distinct | 34972 | 2 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[13]/minimum | 0 | None | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[13]/maximum | 65535 | None | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[13]/average | 32666.8283 | None | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[13]/median | 32752 | None | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[13]/stddev | 18857.2591 | None | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[13]/sumofvals | 1633341414 | None | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[13]/sumofsqvals | 71135538960194 | None | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[13]/n | 50000 | None | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[14]/name | R | Overlap_flag | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[14]/distinct | 34962 | 1 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[14]/minimum | 1 | None | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[14]/maximum | 65533 | None | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[14]/average | 32813.9886 | None | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[14]/median | 32766.5 | None | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[14]/stddev | 18831.2875 | None | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[14]/sumofvals | 1640699430 | None | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[14]/sumofsqvals | 71568407164120 | None | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[14]/n | 50000 | None | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[15]/name | G | ScanAngle | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[15]/distinct | 34857 | 181 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[15]/minimum | 2 | -90 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[15]/maximum | 65533 | 90 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[15]/average | 32673.8087 | 0.2074 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[15]/median | 32625 | 0 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[15]/stddev | 18923.0273 | 52.1497 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[15]/sumofvals | 1633690435 | 10372.038 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[15]/sumofsqvals | 71282578759911 | 135978750.8039 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[16]/name | B | UserData | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[16]/distinct | 34943 | 1 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[16]/maximum | 65533 | 0 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[16]/average | 32758.0863 | 0 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[16]/median | 32763.5 | 0 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[16]/stddev | 19001.5514 | 0 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[16]/sumofvals | 1637904314 | 0 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.json | /after_standardization/dimensions[16]/sumofsqvals | 71707197634792 | 0 | fix 7 |
| s_pf3_remove_attrs | pf3_utm.laz | header.version | 1.2 | 1.4 | fix 7 (3DT-2840/1972) |
| s_pf3_remove_attrs | pf3_utm.laz | header.point_format | 3 | 7 | fix 7 (3DT-2840/1972) |
| s_pf3_remove_attrs | pf3_utm.laz | header.point_record_length | 34 | 36 | fix 7 (3DT-2840/1972) |
| s_pf3_remove_attrs | pf3_utm.laz | header.number_of_points_by_return | [np.uint64(13187), np.uint64(11219), np.uint64(9187), np.uint64(7136), np.uint64(5162), np.uint64(0), np.uint64(0), np.u | [np.uint64(13187), np.uint64(11219), np.uint64(9187), np.uint64(7136), np.uint64(5162), np.uint64(3016), np.uint64(1093) | fix 7 (3DT-2840/1972) |
| s_pf3_remove_attrs | pf3_utm.laz | header.global_encoding | 0 | 16 | fix 7 (3DT-2840/1972) |
| s_pf3_remove_attrs | pf3_utm.laz | header.generating_software | rlas R package | 3Dtrees pc-standard 1.3.0 | fix 7 (3DT-2840/1972) |
| s_pf3_remove_attrs | pf3_utm.laz | header.offset_to_point_data | 427 | 1162 | fix 7 (3DT-2840/1972) |
| s_pf3_remove_attrs | pf3_utm.laz | header.legacy_point_count | 50000 | 0 | fix 7 (3DT-2840/1972) |
| s_pf3_remove_attrs | pf3_utm.laz | header.legacy_by_return | [13187, 11219, 9187, 7136, 5162] | [0, 0, 0, 0, 0] | fix 7 (3DT-2840/1972) |
| s_pf3_remove_attrs | pf3_utm.laz | vlrs (user_id, record_id) | [('LASF_Projection', 34735)] | [('LASF_Projection', 2112)] | fix 7 (3DT-2840/1972) |
| s_pf3_remove_attrs | pf3_utm.laz | vlr LASF_Projection/34735 | (0, 'by LAStools of rapidlasso GmbH', b'\x01\x00\x01\x00\x00\x00\x04\x00\x00\x04\x00\x00\x01\x00\x01\x00\x01\x04\x00\x00 | (0, 'OGC WKT coordinate system', b'PROJCS["ETRS89 / UTM zone 32N",GEOGCS["ETRS89",DATUM["European_Terrestrial_Reference_ | fix 7 (3DT-2840/1972) |
| s_pf3_remove_attrs | pf3_utm.laz | points | 50000 x 34 B | 50000 x 36 B | fix 7 (3DT-2840/1972) |
| s_pf3_remove_attrs | pf3_utm.log.jsonl | log messages (excluding las_check diagnostics) | [] | [('WARN', 'Point data format 3 written as 7 (LAS 1.4).'), ('WARN', 'Legacy scan angle ranks (whole degrees) were convert | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions (length) | 19 | 21 | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[10]/name | Synthetic_flag | ScannerChannel | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[10]/distinct | 2 | 1 | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[10]/minimum | None | 0 | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[10]/maximum | None | 0 | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[10]/average | None | 0 | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[10]/median | None | 0 | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[10]/stddev | None | 0 | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[10]/sumofvals | None | 0 | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[10]/sumofsqvals | None | 0 | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[10]/n | None | 50000 | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[11]/name | Keypoint_flag | Synthetic_flag | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[12]/name | Withheld_flag | Keypoint_flag | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[13]/name | ScanAngleRank | Withheld_flag | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[13]/distinct | 181 | 2 | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[13]/minimum | -90 | None | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[13]/maximum | 90 | None | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[13]/average | 0.2074 | None | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[13]/median | 0 | None | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[13]/stddev | 52.1497 | None | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[13]/sumofvals | 10372 | None | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[13]/sumofsqvals | 135978838 | None | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[13]/n | 50000 | None | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[14]/name | UserData | Overlap_flag | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[14]/distinct | 256 | 1 | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[14]/minimum | 0 | None | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[14]/maximum | 255 | None | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[14]/average | 127.4131 | None | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[14]/median | 128 | None | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[14]/stddev | 73.9896 | None | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[14]/sumofvals | 6370653 | None | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[14]/sumofsqvals | 1085422267 | None | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[14]/n | 50000 | None | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[15]/name | PointSourceID | ScanAngle | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[15]/distinct | 34972 | 181 | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[15]/minimum | 0 | -90 | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[15]/maximum | 65535 | 90 | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[15]/average | 32666.8283 | 0.2074 | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[15]/median | 32752 | 0 | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[15]/stddev | 18857.2591 | 52.1497 | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[15]/sumofvals | 1633341414 | 10372.038 | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[15]/sumofsqvals | 71135538960194 | 135978750.8039 | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[16]/name | R | UserData | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[16]/distinct | 34962 | 256 | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[16]/minimum | 1 | 0 | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[16]/maximum | 65533 | 255 | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[16]/average | 32813.9886 | 127.4131 | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[16]/median | 32766.5 | 128 | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[16]/stddev | 18831.2875 | 73.9896 | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[16]/sumofvals | 1640699430 | 6370653 | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[16]/sumofsqvals | 71568407164120 | 1085422267 | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[17]/name | G | PointSourceID | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[17]/distinct | 34857 | 34972 | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[17]/minimum | 2 | 0 | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[17]/maximum | 65533 | 65535 | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[17]/average | 32673.8087 | 32666.8283 | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[17]/median | 32625 | 32752 | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[17]/stddev | 18923.0273 | 18857.2591 | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[17]/sumofvals | 1633690435 | 1633341414 | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[17]/sumofsqvals | 71282578759911 | 71135538960194 | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[18]/name | B | R | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[18]/distinct | 34943 | 34962 | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[18]/minimum | 0 | 1 | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[18]/average | 32758.0863 | 32813.9886 | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[18]/median | 32763.5 | 32766.5 | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[18]/stddev | 19001.5514 | 18831.2875 | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[18]/sumofvals | 1637904314 | 1640699430 | fix 7 |
| s_pf3_utm | pf3_utm.json | /after_standardization/dimensions[18]/sumofsqvals | 71707197634792 | 71568407164120 | fix 7 |
| s_pf3_utm | pf3_utm.laz | header.version | 1.2 | 1.4 | fix 7 (3DT-2840/1972) |
| s_pf3_utm | pf3_utm.laz | header.point_format | 3 | 7 | fix 7 (3DT-2840/1972) |
| s_pf3_utm | pf3_utm.laz | header.point_record_length | 34 | 36 | fix 7 (3DT-2840/1972) |
| s_pf3_utm | pf3_utm.laz | header.number_of_points_by_return | [np.uint64(13187), np.uint64(11219), np.uint64(9187), np.uint64(7136), np.uint64(5162), np.uint64(0), np.uint64(0), np.u | [np.uint64(13187), np.uint64(11219), np.uint64(9187), np.uint64(7136), np.uint64(5162), np.uint64(3016), np.uint64(1093) | fix 7 (3DT-2840/1972) |
| s_pf3_utm | pf3_utm.laz | header.global_encoding | 0 | 16 | fix 7 (3DT-2840/1972) |
| s_pf3_utm | pf3_utm.laz | header.generating_software | rlas R package | 3Dtrees pc-standard 1.3.0 | fix 7 (3DT-2840/1972) |
| s_pf3_utm | pf3_utm.laz | header.offset_to_point_data | 427 | 1162 | fix 7 (3DT-2840/1972) |
| s_pf3_utm | pf3_utm.laz | header.legacy_point_count | 50000 | 0 | fix 7 (3DT-2840/1972) |
| s_pf3_utm | pf3_utm.laz | header.legacy_by_return | [13187, 11219, 9187, 7136, 5162] | [0, 0, 0, 0, 0] | fix 7 (3DT-2840/1972) |
| s_pf3_utm | pf3_utm.laz | vlrs (user_id, record_id) | [('LASF_Projection', 34735)] | [('LASF_Projection', 2112)] | fix 7 (3DT-2840/1972) |
| s_pf3_utm | pf3_utm.laz | vlr LASF_Projection/34735 | (0, 'by LAStools of rapidlasso GmbH', b'\x01\x00\x01\x00\x00\x00\x04\x00\x00\x04\x00\x00\x01\x00\x01\x00\x01\x04\x00\x00 | (0, 'OGC WKT coordinate system', b'PROJCS["ETRS89 / UTM zone 32N",GEOGCS["ETRS89",DATUM["European_Terrestrial_Reference_ | fix 7 (3DT-2840/1972) |
| s_pf3_utm | pf3_utm.laz | points | 50000 x 34 B | 50000 x 36 B | fix 7 (3DT-2840/1972) |
| s_pf3_utm | pf3_utm.log.jsonl | log messages (excluding las_check diagnostics) | [] | [('WARN', 'Point data format 3 written as 7 (LAS 1.4).'), ('WARN', 'Legacy scan angle ranks (whole degrees) were convert | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions (length) | 19 | 21 | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[10]/name | Synthetic_flag | ScannerChannel | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[10]/distinct | 2 | 1 | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[10]/minimum | None | 0 | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[10]/maximum | None | 0 | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[10]/average | None | 0 | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[10]/median | None | 0 | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[10]/stddev | None | 0 | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[10]/sumofvals | None | 0 | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[10]/sumofsqvals | None | 0 | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[10]/n | None | 50000 | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[11]/name | Keypoint_flag | Synthetic_flag | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[12]/name | Withheld_flag | Keypoint_flag | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[13]/name | ScanAngleRank | Withheld_flag | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[13]/distinct | 181 | 2 | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[13]/minimum | -90 | None | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[13]/maximum | 90 | None | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[13]/average | 0.1962 | None | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[13]/median | 0 | None | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[13]/stddev | 52.2352 | None | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[13]/sumofvals | 9809 | None | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[13]/sumofsqvals | 136424983 | None | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[13]/n | 50000 | None | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[14]/name | UserData | Overlap_flag | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[14]/distinct | 256 | 1 | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[14]/minimum | 0 | None | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[14]/maximum | 255 | None | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[14]/average | 127.2469 | None | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[14]/median | 127 | None | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[14]/stddev | 73.9174 | None | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[14]/sumofvals | 6362346 | None | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[14]/sumofsqvals | 1082772584 | None | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[14]/n | 50000 | None | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[15]/name | PointSourceID | ScanAngle | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[15]/distinct | 35066 | 181 | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[15]/minimum | 0 | -90 | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[15]/maximum | 65534 | 90 | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[15]/average | 32795.194 | 0.1962 | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[15]/median | 32881.5 | 0 | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[15]/stddev | 18834.8012 | 52.2352 | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[15]/sumofvals | 1639759701 | 9808.8299 | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[15]/sumofsqvals | 71513369691317 | 136424887.3183 | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[16]/name | R | UserData | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[16]/distinct | 35063 | 256 | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[16]/maximum | 65534 | 255 | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[16]/average | 32857.2623 | 127.2469 | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[16]/median | 32925 | 127 | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[16]/stddev | 18904.467 | 73.9174 | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[16]/sumofvals | 1642863113 | 6362346 | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[16]/sumofsqvals | 71848570432421 | 1082772584 | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[17]/name | G | PointSourceID | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[17]/distinct | 34926 | 35066 | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[17]/average | 32655.5348 | 32795.194 | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[17]/median | 32659 | 32881.5 | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[17]/stddev | 18888.9497 | 18834.8012 | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[17]/sumofvals | 1632776738 | 1639759701 | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[17]/sumofsqvals | 71158461857594 | 71513369691317 | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[18]/name | B | R | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[18]/distinct | 34994 | 35063 | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[18]/maximum | 65535 | 65534 | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[18]/average | 32648.8666 | 32857.2623 | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[18]/median | 32700 | 32925 | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[18]/stddev | 18969.8972 | 18904.467 | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[18]/sumofvals | 1632443331 | 1642863113 | fix 7 |
| s_pf3_v14 | pf3_v14.json | /after_standardization/dimensions[18]/sumofsqvals | 71289914715621 | 71848570432421 | fix 7 |
| s_pf3_v14 | pf3_v14.laz | header.point_format | 3 | 7 | fix 7 (3DT-2840/1972) |
| s_pf3_v14 | pf3_v14.laz | header.point_record_length | 34 | 36 | fix 7 (3DT-2840/1972) |
| s_pf3_v14 | pf3_v14.laz | header.global_encoding | 0 | 16 | fix 7 (3DT-2840/1972) |
| s_pf3_v14 | pf3_v14.laz | header.generating_software | rlas R package | 3Dtrees pc-standard 1.3.0 | fix 7 (3DT-2840/1972) |
| s_pf3_v14 | pf3_v14.laz | header.offset_to_point_data | 575 | 1162 | fix 7 (3DT-2840/1972) |
| s_pf3_v14 | pf3_v14.laz | header.legacy_point_count | 50000 | 0 | fix 7 (3DT-2840/1972) |
| s_pf3_v14 | pf3_v14.laz | header.legacy_by_return | [13359, 11186, 9142, 7120, 5155] | [0, 0, 0, 0, 0] | fix 7 (3DT-2840/1972) |
| s_pf3_v14 | pf3_v14.laz | vlrs (user_id, record_id) | [('LASF_Projection', 34735)] | [('LASF_Projection', 2112)] | fix 7 (3DT-2840/1972) |
| s_pf3_v14 | pf3_v14.laz | vlr LASF_Projection/34735 | (0, 'by LAStools of rapidlasso GmbH', b'\x01\x00\x01\x00\x00\x00\x04\x00\x00\x04\x00\x00\x01\x00\x01\x00\x01\x04\x00\x00 | (0, 'OGC WKT coordinate system', b'PROJCS["ETRS89 / UTM zone 32N",GEOGCS["ETRS89",DATUM["European_Terrestrial_Reference_ | fix 7 (3DT-2840/1972) |
| s_pf3_v14 | pf3_v14.laz | points | 50000 x 34 B | 50000 x 36 B | fix 7 (3DT-2840/1972) |
| s_pf3_v14 | pf3_v14.log.jsonl | log messages (excluding las_check diagnostics) | [] | [('WARN', 'Point data format 3 written as 7 (LAS 1.4).'), ('WARN', 'Legacy scan angle ranks (whole degrees) were convert | fix 7 |
| s_pf4_utm | exit status | rc | 1 | 0 | fix 7 |
| s_pf4_utm | exit status | error | Error in data.table::uniqueN(vec, na.rm = TRUE) : x must be an atomic vector or a data.frame/data.table | None | fix 7 |
| s_pf4_utm | pf4_utm.json | (file) | absent | present | fix 7 |
| s_pf4_utm | pf4_utm.laz | (file) | absent | present | fix 7 |
| s_pf4_utm | pf4_utm_convex_hull_wgs84.GeoJSON | (file) | absent | present | fix 7 |
| s_pf4_utm | pf4_utm.log.jsonl | log messages (excluding las_check diagnostics) | [] | [('INFO', 'LAS file loaded successfully'), ('INFO', 'Number of points: 50000'), ('INFO', 'Point format: 4'), ('INFO', 'E | fix 7 + fix 7 |
| s_pf5_utm | exit status | rc | 1 | 0 | fix 7 |
| s_pf5_utm | exit status | error | Error in data.table::uniqueN(vec, na.rm = TRUE) : x must be an atomic vector or a data.frame/data.table | None | fix 7 |
| s_pf5_utm | pf5_utm.json | (file) | absent | present | fix 7 |
| s_pf5_utm | pf5_utm.laz | (file) | absent | present | fix 7 |
| s_pf5_utm | pf5_utm_convex_hull_wgs84.GeoJSON | (file) | absent | present | fix 7 |
| s_pf5_utm | pf5_utm.log.jsonl | log messages (excluding las_check diagnostics) | [] | [('INFO', 'LAS file loaded successfully'), ('INFO', 'Number of points: 50000'), ('INFO', 'Point format: 5'), ('INFO', 'E | fix 7 + fix 7 |
| s_pf6_utm | pf6_utm.json | /before_standardization/crs | {"input":[["PROJCS[\"ETRS89 / UTM zone 32N\",GEOGCS[\"ETRS89\",DATUM[\"European_Terrestrial_Reference_System_1989\",SPHE | {"input":[["EPSG:25832"]],"wkt":[["PROJCRS[\"ETRS89 / UTM zone 32N\",\n    BASEGEOGCRS[\"ETRS89\",\n        DATUM[\"Euro | fix 2 |
| s_pf6_utm | pf6_utm.json | /after_standardization/crs | {"input":[["PROJCS[\"ETRS89 / UTM zone 32N\",GEOGCS[\"ETRS89\",DATUM[\"European_Terrestrial_Reference_System_1989\",SPHE | {"input":[["EPSG:25832"]],"wkt":[["PROJCRS[\"ETRS89 / UTM zone 32N\",\n    BASEGEOGCRS[\"ETRS89\",\n        DATUM[\"Euro | fix 2 |
| s_pf6_utm | pf6_utm.laz | header.generating_software | rlas R package | 3Dtrees pc-standard 1.3.0 | fix 7 (3DT-2840/1972) |
| s_pf6_utm | pf6_utm.laz | vlr LASF_Projection/2112 | (0, 'by LAStools of rapidlasso GmbH', b'PROJCS["ETRS89 / UTM zone 32N",GEOGCS["ETRS89",DATUM["European_Terrestrial_Refer | (0, 'OGC WKT coordinate system', b'PROJCS["ETRS89 / UTM zone 32N",GEOGCS["ETRS89",DATUM["European_Terrestrial_Reference_ | fix 7 (3DT-2840/1972) |
| s_pf6_utm | pf6_utm.laz | point records |  | 25052 records differ; by dimension: {'scan_angle': 25052} | fix 7 (3DT-2840/1972) |
| s_pf6_utm | pf6_utm.log.jsonl | log messages (excluding las_check diagnostics) | [] | [('WARN', 'Dropped the VLR LASF_Projection/2112 ("OGC WKT").')] | fix 7 |
| s_pf7_utm | pf7_utm.json | /before_standardization/crs | {"input":[["PROJCS[\"ETRS89 / UTM zone 32N\",GEOGCS[\"ETRS89\",DATUM[\"European_Terrestrial_Reference_System_1989\",SPHE | {"input":[["EPSG:25832"]],"wkt":[["PROJCRS[\"ETRS89 / UTM zone 32N\",\n    BASEGEOGCRS[\"ETRS89\",\n        DATUM[\"Euro | fix 2 |
| s_pf7_utm | pf7_utm.json | /after_standardization/crs | {"input":[["PROJCS[\"ETRS89 / UTM zone 32N\",GEOGCS[\"ETRS89\",DATUM[\"European_Terrestrial_Reference_System_1989\",SPHE | {"input":[["EPSG:25832"]],"wkt":[["PROJCRS[\"ETRS89 / UTM zone 32N\",\n    BASEGEOGCRS[\"ETRS89\",\n        DATUM[\"Euro | fix 2 |
| s_pf7_utm | pf7_utm.laz | header.generating_software | rlas R package | 3Dtrees pc-standard 1.3.0 | fix 7 (3DT-2840/1972) |
| s_pf7_utm | pf7_utm.laz | vlr LASF_Projection/2112 | (0, 'by LAStools of rapidlasso GmbH', b'PROJCS["ETRS89 / UTM zone 32N",GEOGCS["ETRS89",DATUM["European_Terrestrial_Refer | (0, 'OGC WKT coordinate system', b'PROJCS["ETRS89 / UTM zone 32N",GEOGCS["ETRS89",DATUM["European_Terrestrial_Reference_ | fix 7 (3DT-2840/1972) |
| s_pf7_utm | pf7_utm.laz | point records |  | 25140 records differ; by dimension: {'scan_angle': 25140} | fix 7 (3DT-2840/1972) |
| s_pf7_utm | pf7_utm.log.jsonl | log messages (excluding las_check diagnostics) | [] | [('WARN', 'Dropped the VLR LASF_Projection/2112 ("OGC WKT").')] | fix 7 |
| s_pf8_utm | pf8_utm.json | /before_standardization/crs | {"input":[["PROJCS[\"ETRS89 / UTM zone 32N\",GEOGCS[\"ETRS89\",DATUM[\"European_Terrestrial_Reference_System_1989\",SPHE | {"input":[["EPSG:25832"]],"wkt":[["PROJCRS[\"ETRS89 / UTM zone 32N\",\n    BASEGEOGCRS[\"ETRS89\",\n        DATUM[\"Euro | fix 2 |
| s_pf8_utm | pf8_utm.json | /after_standardization/crs | {"input":[["PROJCS[\"ETRS89 / UTM zone 32N\",GEOGCS[\"ETRS89\",DATUM[\"European_Terrestrial_Reference_System_1989\",SPHE | {"input":[["EPSG:25832"]],"wkt":[["PROJCRS[\"ETRS89 / UTM zone 32N\",\n    BASEGEOGCRS[\"ETRS89\",\n        DATUM[\"Euro | fix 2 |
| s_pf8_utm | pf8_utm.json | /after_standardization/dimensions[21]/name | NIRe | NIR | fix 7 |
| s_pf8_utm | pf8_utm.laz | header.point_format | 7 | 8 | fix 7 (3DT-2840/1972) |
| s_pf8_utm | pf8_utm.laz | header.point_record_length | 40 | 38 | fix 7 (3DT-2840/1972) |
| s_pf8_utm | pf8_utm.laz | header.generating_software | rlas R package | 3Dtrees pc-standard 1.3.0 | fix 7 (3DT-2840/1972) |
| s_pf8_utm | pf8_utm.laz | header.offset_to_point_data | 1414 | 1162 | fix 7 (3DT-2840/1972) |
| s_pf8_utm | pf8_utm.laz | header.extra_dims | [('NIRe', 'int32')] | [] | fix 7 (3DT-2840/1972) |
| s_pf8_utm | pf8_utm.laz | vlrs (user_id, record_id) | [('LASF_Projection', 2112), ('LASF_Spec', 4)] | [('LASF_Projection', 2112)] | fix 7 (3DT-2840/1972) |
| s_pf8_utm | pf8_utm.laz | vlr LASF_Projection/2112 | (0, 'by LAStools of rapidlasso GmbH', b'PROJCS["ETRS89 / UTM zone 32N",GEOGCS["ETRS89",DATUM["European_Terrestrial_Refer | (0, 'OGC WKT coordinate system', b'PROJCS["ETRS89 / UTM zone 32N",GEOGCS["ETRS89",DATUM["European_Terrestrial_Reference_ | fix 7 (3DT-2840/1972) |
| s_pf8_utm | pf8_utm.laz | points | 50000 x 40 B | 50000 x 38 B | fix 7 (3DT-2840/1972) |
| s_pf8_utm | pf8_utm.log.jsonl | log messages (excluding las_check diagnostics) | [] | [('WARN', 'Dropped the VLR LASF_Projection/2112 ("OGC WKT").')] | fix 7 |
| s_pf9_utm | exit status | rc | 1 | 0 | fix 7 |
| s_pf9_utm | exit status | error | Error in data.table::uniqueN(vec, na.rm = TRUE) : x must be an atomic vector or a data.frame/data.table | None | fix 7 |
| s_pf9_utm | pf9_utm.json | (file) | absent | present | fix 7 |
| s_pf9_utm | pf9_utm.laz | (file) | absent | present | fix 7 |
| s_pf9_utm | pf9_utm_convex_hull_wgs84.GeoJSON | (file) | absent | present | fix 7 |
| s_pf9_utm | pf9_utm.log.jsonl | log messages (excluding las_check diagnostics) | [] | [('INFO', 'LAS file loaded successfully'), ('INFO', 'Number of points: 50000'), ('INFO', 'Point format: 9'), ('INFO', 'E | fix 7 + fix 7 |
| s_reject_not_las | exit status | error | None | Error: The input is not a LAS/LAZ file (the LASF signature is missing). | fix 1 (3DT-2048/2585) |
| s_reject_not_las | reject_not_las.log.jsonl | (file) | present | absent | fix 1 (3DT-2048/2585) |
| s_reject_offset_nan | exit status | rc | 0 | 1 | fix 1 (3DT-2048/2585) |
| s_reject_offset_nan | exit status | error | None | Error: The X offset in the header is nan; it must be a finite number. | fix 1 (3DT-2048/2585) |
| s_reject_offset_nan | reject_offset_nan.json | (file) | present | absent | fix 1 (3DT-2048/2585) |
| s_reject_offset_nan | reject_offset_nan.laz | (file) | present | absent | fix 1 (3DT-2048/2585) |
| s_reject_offset_nan | reject_offset_nan.log.jsonl | (file) | present | absent | fix 1 (3DT-2048/2585) |
| s_reject_scale_nan | exit status | error | Error: Invalid header: Y scale factors should be factor ten of 0.1 or 0.5 or 0.25 not NaN | Error: The Y scale factor in the header is nan; it must be a positive finite number. | fix 1 (3DT-2048/2585) |
| s_reject_scale_nan | reject_scale_nan.log.jsonl | (file) | present | absent | fix 1 (3DT-2048/2585) |
| s_reject_scale_negative | exit status | error | Error: Invalid header: Z scale factors should be factor ten of 0.1 or 0.5 or 0.25 not -0.001 | Error: The Z scale factor in the header is -0.001; it must be a positive finite number. | fix 1 (3DT-2048/2585) |
| s_reject_scale_negative | reject_scale_negative.log.jsonl | (file) | present | absent | fix 1 (3DT-2048/2585) |
| s_reject_scale_zero | exit status | error | Error: Invalid header: X scale factors should be factor ten of 0.1 or 0.5 or 0.25 not 0 | Error: The X scale factor in the header is 0.0; it must be a positive finite number. | fix 1 (3DT-2048/2585) |
| s_reject_scale_zero | reject_scale_zero.log.jsonl | (file) | present | absent | fix 1 (3DT-2048/2585) |
| s_reject_truncated | exit status | rc | 0 | 1 | fix 1 (3DT-2048/2585) |
| s_reject_truncated | exit status | error | None | Error: The file is truncated: the header announces 20000 points, but the file holds only 9994. | fix 1 (3DT-2048/2585) |
| s_reject_truncated | reject_truncated.json | (file) | present | absent | fix 1 (3DT-2048/2585) |
| s_reject_truncated | reject_truncated.laz | (file) | present | absent | fix 1 (3DT-2048/2585) |
| s_reject_truncated | reject_truncated.log.jsonl | (file) | present | absent | fix 1 (3DT-2048/2585) |
| s_reject_truncated | reject_truncated_convex_hull_wgs84.GeoJSON | (file) | present | absent | fix 1 (3DT-2048/2585) |
| s_reject_version_15 | exit status | rc | 0 | 1 | fix 1 (3DT-2048/2585) |
| s_reject_version_15 | exit status | error | None | Error: LAS version 1.5 is not supported; only LAS 1.0 to 1.4 can be standardized. | fix 1 (3DT-2048/2585) |
| s_reject_version_15 | reject_version_15.json | (file) | present | absent | fix 1 (3DT-2048/2585) |
| s_reject_version_15 | reject_version_15.laz | (file) | present | absent | fix 1 (3DT-2048/2585) |
| s_reject_version_15 | reject_version_15.log.jsonl | (file) | present | absent | fix 1 (3DT-2048/2585) |
| s_reject_version_15 | reject_version_15_convex_hull_wgs84.GeoJSON | (file) | present | absent | fix 1 (3DT-2048/2585) |
| s_reject_zero_points | exit status | error | Error: Cannot write a file with 0 point | Error: The file contains no points. | fix 1 (3DT-2048/2585) |
| s_reject_zero_points | reject_zero_points.log.jsonl | (file) | present | absent | fix 1 (3DT-2048/2585) |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630.json | /before_standardization/crs | {"input":[["PROJCS[\"WGS 84 / UTM zone 30N\",GEOGCS[\"WGS 84\",DATUM[\"WGS_1984\",SPHEROID[\"WGS 84\",6378137,298.257223 | {"input":[["EPSG:32630"]],"wkt":[["PROJCRS[\"WGS 84 / UTM zone 30N\",\n    BASEGEOGCRS[\"WGS 84\",\n        ENSEMBLE[\"W | fix 2 + fix 2 |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630.json | /after_standardization/crs | {"input":[["PROJCS[\"WGS 84 / UTM zone 30N\",GEOGCS[\"WGS 84\",DATUM[\"WGS_1984\",SPHEROID[\"WGS 84\",6378137,298.257223 | {"input":[["EPSG:32630"]],"wkt":[["PROJCRS[\"WGS 84 / UTM zone 30N\",\n    BASEGEOGCRS[\"WGS 84\",\n        ENSEMBLE[\"W | fix 2 + fix 2 |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630.json | /after_standardization/dimensions (length) | 16 | 18 | fix 2 + fix 7 |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630.json | /after_standardization/dimensions[10]/name | Synthetic_flag | ScannerChannel | fix 2 + fix 7 |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630.json | /after_standardization/dimensions[10]/distinct | 2 | 1 | fix 2 + fix 7 |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630.json | /after_standardization/dimensions[10]/minimum | None | 0 | fix 2 + fix 7 |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630.json | /after_standardization/dimensions[10]/maximum | None | 0 | fix 2 + fix 7 |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630.json | /after_standardization/dimensions[10]/average | None | 0 | fix 2 + fix 7 |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630.json | /after_standardization/dimensions[10]/median | None | 0 | fix 2 + fix 7 |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630.json | /after_standardization/dimensions[10]/stddev | None | 0 | fix 2 + fix 7 |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630.json | /after_standardization/dimensions[10]/sumofvals | None | 0 | fix 2 + fix 7 |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630.json | /after_standardization/dimensions[10]/sumofsqvals | None | 0 | fix 2 + fix 7 |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630.json | /after_standardization/dimensions[10]/n | None | 20000 | fix 2 + fix 7 |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630.json | /after_standardization/dimensions[11]/name | Keypoint_flag | Synthetic_flag | fix 2 + fix 7 |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630.json | /after_standardization/dimensions[12]/name | Withheld_flag | Keypoint_flag | fix 2 + fix 7 |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630.json | /after_standardization/dimensions[13]/name | ScanAngleRank | Withheld_flag | fix 2 + fix 7 |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630.json | /after_standardization/dimensions[13]/distinct | 181 | 2 | fix 2 + fix 7 |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630.json | /after_standardization/dimensions[13]/minimum | -90 | None | fix 2 + fix 7 |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630.json | /after_standardization/dimensions[13]/maximum | 90 | None | fix 2 + fix 7 |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630.json | /after_standardization/dimensions[13]/average | 0.0591 | None | fix 2 + fix 7 |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630.json | /after_standardization/dimensions[13]/median | 0 | None | fix 2 + fix 7 |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630.json | /after_standardization/dimensions[13]/stddev | 52.2516 | None | fix 2 + fix 7 |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630.json | /after_standardization/dimensions[13]/sumofvals | 1182 | None | fix 2 + fix 7 |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630.json | /after_standardization/dimensions[13]/sumofsqvals | 54601860 | None | fix 2 + fix 7 |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630.json | /after_standardization/dimensions[13]/n | 20000 | None | fix 2 + fix 7 |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630.json | /after_standardization/dimensions[14]/name | UserData | Overlap_flag | fix 2 + fix 7 |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630.json | /after_standardization/dimensions[14]/distinct | 256 | 1 | fix 2 + fix 7 |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630.json | /after_standardization/dimensions[14]/minimum | 0 | None | fix 2 + fix 7 |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630.json | /after_standardization/dimensions[14]/maximum | 255 | None | fix 2 + fix 7 |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630.json | /after_standardization/dimensions[14]/average | 127.4112 | None | fix 2 + fix 7 |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630.json | /after_standardization/dimensions[14]/median | 127 | None | fix 2 + fix 7 |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630.json | /after_standardization/dimensions[14]/stddev | 73.9105 | None | fix 2 + fix 7 |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630.json | /after_standardization/dimensions[14]/sumofvals | 2548225 | None | fix 2 + fix 7 |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630.json | /after_standardization/dimensions[14]/sumofsqvals | 433922391 | None | fix 2 + fix 7 |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630.json | /after_standardization/dimensions[14]/n | 20000 | None | fix 2 + fix 7 |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630.json | /after_standardization/dimensions[15]/name | PointSourceID | ScanAngle | fix 2 + fix 7 |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630.json | /after_standardization/dimensions[15]/distinct | 17236 | 181 | fix 2 + fix 7 |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630.json | /after_standardization/dimensions[15]/minimum | 5 | -90 | fix 2 + fix 7 |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630.json | /after_standardization/dimensions[15]/maximum | 65520 | 90 | fix 2 + fix 7 |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630.json | /after_standardization/dimensions[15]/average | 32646.6577 | 0.0591 | fix 2 + fix 7 |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630.json | /after_standardization/dimensions[15]/median | 32350.5 | 0 | fix 2 + fix 7 |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630.json | /after_standardization/dimensions[15]/stddev | 18889.6262 | 52.2516 | fix 2 + fix 7 |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630.json | /after_standardization/dimensions[15]/sumofvals | 652933153 | 1182.4497 | fix 2 + fix 7 |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630.json | /after_standardization/dimensions[15]/sumofsqvals | 28452087845169 | 54601874.639 | fix 2 + fix 7 |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630.laz | header.version | 1.2 | 1.4 | fix 2 + fix 7 (3DT-2840/1972) |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630.laz | header.point_format | 1 | 6 | fix 2 + fix 7 (3DT-2840/1972) |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630.laz | header.point_record_length | 28 | 30 | fix 2 + fix 7 (3DT-2840/1972) |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630.laz | header.number_of_points_by_return | [np.uint64(5362), np.uint64(4461), np.uint64(3694), np.uint64(2806), np.uint64(2044), np.uint64(0), np.uint64(0), np.uin | [np.uint64(5362), np.uint64(4461), np.uint64(3694), np.uint64(2806), np.uint64(2044), np.uint64(1239), np.uint64(394), n | fix 2 + fix 7 (3DT-2840/1972) |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630.laz | header.generating_software | rlas R package | 3Dtrees pc-standard 1.3.0 | fix 2 + fix 7 (3DT-2840/1972) |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630.laz | header.offset_to_point_data | 936 | 1121 | fix 2 + fix 2 + fix 7 (3DT-2840/1972) |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630.laz | header.legacy_point_count | 20000 | 0 | fix 2 + fix 7 (3DT-2840/1972) |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630.laz | header.legacy_by_return | [5362, 4461, 3694, 2806, 2044] | [0, 0, 0, 0, 0] | fix 2 + fix 7 (3DT-2840/1972) |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630.laz | vlr LASF_Projection/2112 | (0, 'by LAStools of rapidlasso GmbH', b'PROJCS["WGS 84 / UTM zone 30N",GEOGCS["WGS 84",DATUM["WGS_1984",SPHEROID["WGS 84 | (0, 'OGC WKT coordinate system', b'PROJCS["WGS 84 / UTM zone 30N",GEOGCS["WGS 84",DATUM["WGS_1984",SPHEROID["WGS 84",637 | fix 2 + fix 2 + fix 7 (3DT-2840/1972) |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630.laz | points | 20000 x 28 B | 20000 x 30 B | fix 2 + fix 7 (3DT-2840/1972) |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630.log.jsonl | log messages (excluding las_check diagnostics) | [] | [('WARN', 'CRS repair: The WKT gives the geographic angle unit as "Meter"; used the WKT\'s own AUTHORITY code EPSG:32630 | fix 2 + fix 2 + fix 2 + fix 7 |
| s_riegl_meter_angle_32630 | riegl_meter_angle_32630_convex_hull_wgs84.GeoJSON | coordinates | 30 R vertices without a port vertex within 1e-09 | max distance 169 | fix 2 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n_convex_hull_wgs84.GeoJSON | (file) | absent | present | fix 2 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /before_standardization/crs | {"input":[[null]],"wkt":[[null]]} | {"input":[["EPSG:32617"]],"wkt":[["PROJCRS[\"WGS 84 / UTM zone 17N\",\n    BASEGEOGCRS[\"WGS 84\",\n        ENSEMBLE[\"W | fix 2 + fix 2 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/bbox/xmin | 0 | 508843.001 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/bbox/ymin | 0 | 2782974.0043 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/bbox/xmax | 29.9988 | 508872.9998 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/bbox/ymax | 29.9957 | 2783004 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/crs | {"input":[["EPSG:4978"]],"wkt":[["GEODCRS[\"WGS 84\",\n    ENSEMBLE[\"World Geodetic System 1984 ensemble\",\n        ME | {"input":[["EPSG:32617"]],"wkt":[["PROJCRS[\"WGS 84 / UTM zone 17N\",\n    BASEGEOGCRS[\"WGS 84\",\n        ENSEMBLE[\"W | fix 2 + fix 2 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions (length) | 19 | 21 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[0]/minimum | 0 | 508843.001 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[0]/maximum | 29.9988 | 508872.9998 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[0]/average | 14.9914 | 508857.9924 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[0]/median | 15.0074 | 508858.0084 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[0]/sumofvals | 299827.8493 | 10177159847.8493 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[0]/sumofsqvals | 5981389.0168 | 5178729129920301 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[1]/minimum | 0 | 2782974.0043 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[1]/maximum | 29.9957 | 2783004 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[1]/average | 15.0411 | 2782989.0454 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[1]/median | 15.0352 | 2782989.0395 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[1]/sumofvals | 300822.911 | 55659780907.911 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[1]/sumofsqvals | 6017199.3839 | 1.549005605373252e+17 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[2]/minimum | 0 | -19.9978 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[2]/maximum | 24.9975 | 4.9997 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[2]/average | 12.4433 | -7.5545 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[2]/median | 12.3759 | -7.6219 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[2]/sumofvals | 248865.9805 | -151089.0195 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[2]/sumofsqvals | 4142275.2017 | 2186955.9799 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[10]/name | Synthetic_flag | ScannerChannel | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[10]/distinct | 2 | 1 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[10]/minimum | None | 0 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[10]/maximum | None | 0 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[10]/average | None | 0 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[10]/median | None | 0 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[10]/stddev | None | 0 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[10]/sumofvals | None | 0 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[10]/sumofsqvals | None | 0 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[10]/n | None | 20000 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[11]/name | Keypoint_flag | Synthetic_flag | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[12]/name | Withheld_flag | Keypoint_flag | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[13]/name | ScanAngleRank | Withheld_flag | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[13]/distinct | 181 | 2 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[13]/minimum | -90 | None | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[13]/maximum | 90 | None | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[13]/average | -0.1608 | None | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[13]/median | 0 | None | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[13]/stddev | 52.4303 | None | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[13]/sumofvals | -3217 | None | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[13]/sumofsqvals | 54976547 | None | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[13]/n | 20000 | None | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[14]/name | UserData | Overlap_flag | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[14]/distinct | 256 | 1 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[14]/minimum | 0 | None | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[14]/maximum | 255 | None | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[14]/average | 126.8817 | None | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[14]/median | 128 | None | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[14]/stddev | 73.5546 | None | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[14]/sumofvals | 2537635 | None | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[14]/sumofsqvals | 430179795 | None | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[14]/n | 20000 | None | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[15]/name | PointSourceID | ScanAngle | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[15]/distinct | 17292 | 181 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[15]/minimum | 4 | -90 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[15]/maximum | 65533 | 90 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[15]/average | 32893.0219 | -0.1609 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[15]/median | 32915 | 0 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[15]/stddev | 18909.0383 | 52.4303 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[15]/sumofvals | 657860438 | -3217.026 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[15]/sumofsqvals | 28789694838774 | 54976548.2207 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[16]/name | R | UserData | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[16]/distinct | 17221 | 256 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[16]/maximum | 65529 | 255 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[16]/average | 32956.8757 | 126.8817 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[16]/median | 33120.5 | 128 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[16]/stddev | 18907.5077 | 73.5546 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[16]/sumofvals | 659137513 | 2537635 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[16]/sumofsqvals | 28872632511273 | 430179795 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[17]/name | G | PointSourceID | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[17]/distinct | 17192 | 17292 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[17]/minimum | 11 | 4 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[17]/average | 32829.749 | 32893.0219 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[17]/median | 32747.5 | 32915 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[17]/stddev | 18984.7361 | 18909.0383 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[17]/sumofvals | 656594979 | 657860438 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[17]/sumofsqvals | 28763891986953 | 28789694838774 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[18]/name | B | R | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[18]/distinct | 17245 | 17221 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[18]/maximum | 65534 | 65529 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[18]/average | 32890.1315 | 32956.8757 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[18]/median | 32841 | 33120.5 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[18]/stddev | 18962.4034 | 18907.5077 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[18]/sumofvals | 657802629 | 659137513 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.json | /after_standardization/dimensions[18]/sumofsqvals | 28826310200587 | 28872632511273 | fix 2 + fix 7 |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.laz | header.version | 1.2 | 1.4 | fix 2 + fix 7 (3DT-2840/1972) |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.laz | header.point_format | 3 | 7 | fix 2 + fix 7 (3DT-2840/1972) |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.laz | header.point_record_length | 34 | 36 | fix 2 + fix 7 (3DT-2840/1972) |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.laz | header.mins | [np.float64(0.0), np.float64(3221225.472), np.float64(0.0)] | [np.float64(508843.001), np.float64(2782974.00425), np.float64(-19.99775)] | fix 2 + fix 7 (3DT-2840/1972) |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.laz | header.maxs | [np.float64(29.998749999969732), np.float64(3221255.46775), np.float64(24.997500000000002)] | [np.float64(508872.99975), np.float64(2783004.0), np.float64(4.99975)] | fix 2 + fix 7 (3DT-2840/1972) |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.laz | header.number_of_points_by_return | [np.uint64(5266), np.uint64(4453), np.uint64(3718), np.uint64(2944), np.uint64(2064), np.uint64(0), np.uint64(0), np.uin | [np.uint64(5266), np.uint64(4453), np.uint64(3718), np.uint64(2944), np.uint64(2064), np.uint64(1164), np.uint64(391), n | fix 2 + fix 7 (3DT-2840/1972) |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.laz | header.global_encoding | 0 | 16 | fix 2 + fix 7 (3DT-2840/1972) |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.laz | header.generating_software | rlas R package | 3Dtrees pc-standard 1.3.0 | fix 2 + fix 7 (3DT-2840/1972) |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.laz | header.offset_to_point_data | 669 | 1128 | fix 2 + fix 7 (3DT-2840/1972) |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.laz | header.legacy_point_count | 20000 | 0 | fix 2 + fix 7 (3DT-2840/1972) |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.laz | header.legacy_by_return | [5266, 4453, 3718, 2944, 2064] | [0, 0, 0, 0, 0] | fix 2 + fix 7 (3DT-2840/1972) |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.laz | vlrs (user_id, record_id) | [('LASF_Projection', 34735), ('LASF_Projection', 34736), ('LASF_Projection', 34737)] | [('LASF_Projection', 2112)] | fix 2 + fix 7 (3DT-2840/1972) |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.laz | vlr LASF_Projection/34735 | (0, 'by LAStools of rapidlasso GmbH', b'\x01\x00\x01\x00\x00\x00\r\x00\x00\x04\x00\x00\x01\x00\x01\x00\x01\x04\x00\x00\x | (0, 'OGC WKT coordinate system', b'PROJCS["WGS 84 / UTM zone 17N",GEOGCS["WGS 84",DATUM["WGS_1984",SPHEROID["WGS 84",637 | fix 2 + fix 7 (3DT-2840/1972) |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.laz | points | 20000 x 34 B | 20000 x 36 B | fix 2 + fix 7 (3DT-2840/1972) |
| s_riegl_userdefined_utm17n | riegl_userdefined_utm17n.log.jsonl | log messages (excluding las_check diagnostics) | [('INFO', 'CRS is not NA: TRUE'), ('WARN', 'CRS is NA'), ('ERROR', 'CRS is not transformable to epsg:4978'), ('WARN', 'R | [('INFO', 'CRS is not NA: FALSE'), ('INFO', 'CRS is transformable to 4978: TRUE'), ('INFO', 'Centroid is within land are | fix 2 + fix 7 |
| s_scale_0002 | exit status | rc | 1 | 0 | fix 1 |
| s_scale_0002 | exit status | error | Error: Invalid header: X scale factors should be factor ten of 0.1 or 0.5 or 0.25 not 0.002 | None | fix 1 |
| s_scale_0002 | scale_0002.json | (file) | absent | present | fix 1 |
| s_scale_0002 | scale_0002.laz | (file) | absent | present | fix 1 |
| s_scale_0002 | scale_0002_convex_hull_wgs84.GeoJSON | (file) | absent | present | fix 1 |
| s_scale_0002 | scale_0002.log.jsonl | log messages (excluding las_check diagnostics) | [] | [('WARN', 'Point data format 1 written as 6 (LAS 1.4).'), ('WARN', 'Legacy scan angle ranks (whole degrees) were convert | fix 1 + fix 7 |
| s_scale_0003_nondecimal | exit status | rc | 1 | 0 | fix 1 |
| s_scale_0003_nondecimal | exit status | error | Error: Invalid header: X scale factors should be factor ten of 0.1 or 0.5 or 0.25 not 0.0003 | None | fix 1 |
| s_scale_0003_nondecimal | scale_0003_nondecimal.json | (file) | absent | present | fix 1 |
| s_scale_0003_nondecimal | scale_0003_nondecimal.laz | (file) | absent | present | fix 1 |
| s_scale_0003_nondecimal | scale_0003_nondecimal_convex_hull_wgs84.GeoJSON | (file) | absent | present | fix 1 |
| s_scale_0003_nondecimal | scale_0003_nondecimal.log.jsonl | log messages (excluding las_check diagnostics) | [] | [('WARN', 'Point data format 1 written as 6 (LAS 1.4).'), ('WARN', 'Legacy scan angle ranks (whole degrees) were convert | fix 1 + fix 7 |
| s_srccrs_detected_fills | exit status | error | None | Error: The detected source CRS ETRS89 / UTM zone 32N does not fit the data: The data (centre 4.5114, 0.0001) lie outside | fix 4 (3DT-2611) |
| s_srccrs_detected_ignored | exit status | rc | 1 | 0 | fix 4 (3DT-2611) |
| s_srccrs_detected_ignored | pf1_utm.json | (file) | absent | present | fix 4 (3DT-2611) |
| s_srccrs_detected_ignored | pf1_utm.laz | (file) | absent | present | fix 4 (3DT-2611) |
| s_srccrs_detected_ignored | pf1_utm.log.jsonl | (file) | absent | present | fix 4 (3DT-2611) |
| s_srccrs_detected_ignored | pf1_utm_convex_hull_wgs84.GeoJSON | (file) | absent | present | fix 4 (3DT-2611) |
| s_srccrs_implausible | exit status | error | None | Error: The uploader source CRS CH1903+ / LV95 does not fit the data: The data (centre -60.0959, 72.6295) lie outside the | fix 4 (3DT-2611) |
| s_srccrs_uploader_override | exit status | rc | 1 | 0 | fix 4 (3DT-2611) |
| s_srccrs_uploader_override | pf1_utm.json | (file) | absent | present | fix 4 (3DT-2611) |
| s_srccrs_uploader_override | pf1_utm.laz | (file) | absent | present | fix 4 (3DT-2611) |
| s_srccrs_uploader_override | pf1_utm.log.jsonl | (file) | absent | present | fix 4 (3DT-2611) |
| s_srccrs_uploader_override | pf1_utm_convex_hull_wgs84.GeoJSON | (file) | absent | present | fix 4 (3DT-2611) |
| s_srccrs_wsl_missing | exit status | rc | 1 | 0 | fix 4 (3DT-2611) |
| s_srccrs_wsl_missing | ecef_nocrs.json | (file) | absent | present | fix 4 (3DT-2611) |
| s_srccrs_wsl_missing | ecef_nocrs.laz | (file) | absent | present | fix 4 (3DT-2611) |
| s_srccrs_wsl_missing | ecef_nocrs.log.jsonl | (file) | absent | present | fix 4 (3DT-2611) |
| s_srccrs_wsl_missing | ecef_nocrs_convex_hull_wgs84.GeoJSON | (file) | absent | present | fix 4 (3DT-2611) |
| s_sydney_28356 | sydney_28356.json | /before_standardization/crs | {"input":[["PROJCS[\"GDA94 / MGA zone 56\",GEOGCS[\"GDA94\",DATUM[\"Geocentric_Datum_of_Australia_1994\",SPHEROID[\"GRS  | {"input":[["EPSG:28356"]],"wkt":[["PROJCRS[\"GDA94 / MGA zone 56\",\n    BASEGEOGCRS[\"GDA94\",\n        DATUM[\"Geocent | fix 2 |
| s_sydney_28356 | sydney_28356.json | /after_standardization/crs | {"input":[["PROJCS[\"GDA94 / MGA zone 56\",GEOGCS[\"GDA94\",DATUM[\"Geocentric_Datum_of_Australia_1994\",SPHEROID[\"GRS  | {"input":[["EPSG:28356"]],"wkt":[["PROJCRS[\"GDA94 / MGA zone 56\",\n    BASEGEOGCRS[\"GDA94\",\n        DATUM[\"Geocent | fix 2 |
| s_sydney_28356 | sydney_28356.laz | header.generating_software | rlas R package | 3Dtrees pc-standard 1.3.0 | fix 7 (3DT-2840/1972) |
| s_sydney_28356 | sydney_28356.laz | vlr LASF_Projection/2112 | (0, 'by LAStools of rapidlasso GmbH', b'PROJCS["GDA94 / MGA zone 56",GEOGCS["GDA94",DATUM["Geocentric_Datum_of_Australia | (0, 'OGC WKT coordinate system', b'PROJCS["GDA94 / MGA zone 56",GEOGCS["GDA94",DATUM["Geocentric_Datum_of_Australia_1994 | fix 7 (3DT-2840/1972) |
| s_sydney_28356 | sydney_28356.laz | point records |  | 24930 records differ; by dimension: {'scan_angle': 24930} | fix 7 (3DT-2840/1972) |
| s_sydney_28356 | sydney_28356.log.jsonl | log messages (excluding las_check diagnostics) | [] | [('WARN', 'Dropped the VLR LASF_Projection/2112 ("OGC WKT").')] | fix 7 |
| s_towgs84_wkt | towgs84_wkt.json | /before_standardization/crs | {"input":[["PROJCS[\"ETRS89 / UTM zone 32N\",GEOGCS[\"ETRS89\",DATUM[\"European_Terrestrial_Reference_System_1989\",SPHE | {"input":[["EPSG:25832"]],"wkt":[["PROJCRS[\"ETRS89 / UTM zone 32N\",\n    BASEGEOGCRS[\"ETRS89\",\n        DATUM[\"Euro | fix 2 |
| s_towgs84_wkt | towgs84_wkt.json | /after_standardization/crs | {"input":[["PROJCS[\"ETRS89 / UTM zone 32N\",GEOGCS[\"ETRS89\",DATUM[\"European_Terrestrial_Reference_System_1989\",SPHE | {"input":[["EPSG:25832"]],"wkt":[["PROJCRS[\"ETRS89 / UTM zone 32N\",\n    BASEGEOGCRS[\"ETRS89\",\n        DATUM[\"Euro | fix 2 |
| s_towgs84_wkt | towgs84_wkt.json | /after_standardization/dimensions (length) | 16 | 18 | fix 7 |
| s_towgs84_wkt | towgs84_wkt.json | /after_standardization/dimensions[10]/name | Synthetic_flag | ScannerChannel | fix 7 |
| s_towgs84_wkt | towgs84_wkt.json | /after_standardization/dimensions[10]/distinct | 2 | 1 | fix 7 |
| s_towgs84_wkt | towgs84_wkt.json | /after_standardization/dimensions[10]/minimum | None | 0 | fix 7 |
| s_towgs84_wkt | towgs84_wkt.json | /after_standardization/dimensions[10]/maximum | None | 0 | fix 7 |
| s_towgs84_wkt | towgs84_wkt.json | /after_standardization/dimensions[10]/average | None | 0 | fix 7 |
| s_towgs84_wkt | towgs84_wkt.json | /after_standardization/dimensions[10]/median | None | 0 | fix 7 |
| s_towgs84_wkt | towgs84_wkt.json | /after_standardization/dimensions[10]/stddev | None | 0 | fix 7 |
| s_towgs84_wkt | towgs84_wkt.json | /after_standardization/dimensions[10]/sumofvals | None | 0 | fix 7 |
| s_towgs84_wkt | towgs84_wkt.json | /after_standardization/dimensions[10]/sumofsqvals | None | 0 | fix 7 |
| s_towgs84_wkt | towgs84_wkt.json | /after_standardization/dimensions[10]/n | None | 50000 | fix 7 |
| s_towgs84_wkt | towgs84_wkt.json | /after_standardization/dimensions[11]/name | Keypoint_flag | Synthetic_flag | fix 7 |
| s_towgs84_wkt | towgs84_wkt.json | /after_standardization/dimensions[12]/name | Withheld_flag | Keypoint_flag | fix 7 |
| s_towgs84_wkt | towgs84_wkt.json | /after_standardization/dimensions[13]/name | ScanAngleRank | Withheld_flag | fix 7 |
| s_towgs84_wkt | towgs84_wkt.json | /after_standardization/dimensions[13]/distinct | 181 | 2 | fix 7 |
| s_towgs84_wkt | towgs84_wkt.json | /after_standardization/dimensions[13]/minimum | -90 | None | fix 7 |
| s_towgs84_wkt | towgs84_wkt.json | /after_standardization/dimensions[13]/maximum | 90 | None | fix 7 |
| s_towgs84_wkt | towgs84_wkt.json | /after_standardization/dimensions[13]/average | 0.2165 | None | fix 7 |
| s_towgs84_wkt | towgs84_wkt.json | /after_standardization/dimensions[13]/median | 0 | None | fix 7 |
| s_towgs84_wkt | towgs84_wkt.json | /after_standardization/dimensions[13]/stddev | 52.2209 | None | fix 7 |
| s_towgs84_wkt | towgs84_wkt.json | /after_standardization/dimensions[13]/sumofvals | 10825 | None | fix 7 |
| s_towgs84_wkt | towgs84_wkt.json | /after_standardization/dimensions[13]/sumofsqvals | 136350887 | None | fix 7 |
| s_towgs84_wkt | towgs84_wkt.json | /after_standardization/dimensions[13]/n | 50000 | None | fix 7 |
| s_towgs84_wkt | towgs84_wkt.json | /after_standardization/dimensions[14]/name | UserData | Overlap_flag | fix 7 |
| s_towgs84_wkt | towgs84_wkt.json | /after_standardization/dimensions[14]/distinct | 256 | 1 | fix 7 |
| s_towgs84_wkt | towgs84_wkt.json | /after_standardization/dimensions[14]/minimum | 0 | None | fix 7 |
| s_towgs84_wkt | towgs84_wkt.json | /after_standardization/dimensions[14]/maximum | 255 | None | fix 7 |
| s_towgs84_wkt | towgs84_wkt.json | /after_standardization/dimensions[14]/average | 127.3507 | None | fix 7 |
| s_towgs84_wkt | towgs84_wkt.json | /after_standardization/dimensions[14]/median | 127 | None | fix 7 |
| s_towgs84_wkt | towgs84_wkt.json | /after_standardization/dimensions[14]/stddev | 74.1282 | None | fix 7 |
| s_towgs84_wkt | towgs84_wkt.json | /after_standardization/dimensions[14]/sumofvals | 6367535 | None | fix 7 |
| s_towgs84_wkt | towgs84_wkt.json | /after_standardization/dimensions[14]/sumofsqvals | 1085654011 | None | fix 7 |
| s_towgs84_wkt | towgs84_wkt.json | /after_standardization/dimensions[14]/n | 50000 | None | fix 7 |
| s_towgs84_wkt | towgs84_wkt.json | /after_standardization/dimensions[15]/name | PointSourceID | ScanAngle | fix 7 |
| s_towgs84_wkt | towgs84_wkt.json | /after_standardization/dimensions[15]/distinct | 34989 | 181 | fix 7 |
| s_towgs84_wkt | towgs84_wkt.json | /after_standardization/dimensions[15]/minimum | 1 | -90 | fix 7 |
| s_towgs84_wkt | towgs84_wkt.json | /after_standardization/dimensions[15]/maximum | 65534 | 90 | fix 7 |
| s_towgs84_wkt | towgs84_wkt.json | /after_standardization/dimensions[15]/average | 32776.4312 | 0.2165 | fix 7 |
| s_towgs84_wkt | towgs84_wkt.json | /after_standardization/dimensions[15]/median | 32695 | 0 | fix 7 |
| s_towgs84_wkt | towgs84_wkt.json | /after_standardization/dimensions[15]/stddev | 18986.9323 | 52.2209 | fix 7 |
| s_towgs84_wkt | towgs84_wkt.json | /after_standardization/dimensions[15]/sumofvals | 1638821560 | 10824.7442 | fix 7 |
| s_towgs84_wkt | towgs84_wkt.json | /after_standardization/dimensions[15]/sumofsqvals | 71739541433542 | 136350872.0136 | fix 7 |
| s_towgs84_wkt | towgs84_wkt.laz | header.point_format | 1 | 6 | fix 7 (3DT-2840/1972) |
| s_towgs84_wkt | towgs84_wkt.laz | header.point_record_length | 28 | 30 | fix 7 (3DT-2840/1972) |
| s_towgs84_wkt | towgs84_wkt.laz | header.generating_software | rlas R package | 3Dtrees pc-standard 1.3.0 | fix 7 (3DT-2840/1972) |
| s_towgs84_wkt | towgs84_wkt.laz | header.offset_to_point_data | 965 | 1156 | fix 2 + fix 7 (3DT-2840/1972) |
| s_towgs84_wkt | towgs84_wkt.laz | header.legacy_point_count | 50000 | 0 | fix 7 (3DT-2840/1972) |
| s_towgs84_wkt | towgs84_wkt.laz | header.legacy_by_return | [13358, 11319, 9077, 7173, 4992] | [0, 0, 0, 0, 0] | fix 7 (3DT-2840/1972) |
| s_towgs84_wkt | towgs84_wkt.laz | vlr LASF_Projection/2112 | (0, 'by LAStools of rapidlasso GmbH', b'PROJCS["ETRS89 / UTM zone 32N",GEOGCS["ETRS89",DATUM["European_Terrestrial_Refer | (0, 'OGC WKT coordinate system', b'PROJCS["ETRS89 / UTM zone 32N",GEOGCS["ETRS89",DATUM["European_Terrestrial_Reference_ | fix 2 + fix 7 (3DT-2840/1972) |
| s_towgs84_wkt | towgs84_wkt.laz | points | 50000 x 28 B | 50000 x 30 B | fix 7 (3DT-2840/1972) |
| s_towgs84_wkt | towgs84_wkt.log.jsonl | log messages (excluding las_check diagnostics) | [] | [('WARN', 'CRS repair: Dropped the datum shift (TOWGS84 / BoundCRS) and used its source CRS.'), ('WARN', 'CRS repair: Id | fix 2 + fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap_convex_hull_wgs84.GeoJSON | (file) | absent | present | fix 2 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /before_standardization/crs | {"input":[[null]],"wkt":[[null]]} | {"input":[["unknown"]],"wkt":[["PROJCRS[\"unknown\",\n    BASEGEOGCRS[\"unknown\",\n        DATUM[\"World Geodetic Syste | fix 2 + fix 2 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/bbox/xmin | 0 | 508843.7473 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/bbox/ymin | 0 | 2782974.6935 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/bbox/xmax | 29.9992 | 508873.7465 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/bbox/ymax | 29.9992 | 2783004.6927 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/crs | {"input":[["EPSG:4978"]],"wkt":[["GEODCRS[\"WGS 84\",\n    ENSEMBLE[\"World Geodetic System 1984 ensemble\",\n        ME | {"input":[["unknown"]],"wkt":[["PROJCRS[\"unknown\",\n    BASEGEOGCRS[\"unknown\",\n        DATUM[\"World Geodetic Syste | fix 2 + fix 2 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions (length) | 19 | 21 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[0]/minimum | 0 | 508843.7473 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[0]/maximum | 29.9992 | 508873.7465 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[0]/average | 15.0593 | 508858.8066 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[0]/median | 15.1284 | 508858.8756 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[0]/sumofvals | 752966.2692 | 25442940328.7692 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[0]/sumofsqvals | 15086279.0169 | 12946864255213370 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[1]/minimum | 0 | 2782974.6935 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[1]/maximum | 29.9992 | 2783004.6927 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[1]/average | 14.9757 | 2782989.6692 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[1]/median | 14.957 | 2782989.6505 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[1]/stddev | 8.6664 | 8.6663 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[1]/sumofvals | 748783.44 | 139149483458.44 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[1]/sumofsqvals | 14968785.8443 | 3.872515749387686e+17 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[2]/minimum | 0 | -19.9997 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[2]/maximum | 24.9995 | 4.9997 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[2]/average | 12.5484 | -7.4514 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[2]/median | 12.5634 | -7.4364 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[2]/sumofvals | 627417.6472 | -372569.8528 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[2]/sumofsqvals | 10464933.1895 | 5368041.0115 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[10]/name | Synthetic_flag | ScannerChannel | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[10]/distinct | 2 | 1 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[10]/minimum | None | 0 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[10]/maximum | None | 0 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[10]/average | None | 0 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[10]/median | None | 0 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[10]/stddev | None | 0 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[10]/sumofvals | None | 0 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[10]/sumofsqvals | None | 0 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[10]/n | None | 50000 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[11]/name | Keypoint_flag | Synthetic_flag | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[12]/name | Withheld_flag | Keypoint_flag | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[13]/name | ScanAngleRank | Withheld_flag | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[13]/distinct | 181 | 2 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[13]/minimum | -90 | None | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[13]/maximum | 90 | None | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[13]/average | -0.1481 | None | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[13]/median | -1 | None | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[13]/stddev | 52.3293 | None | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[13]/sumofvals | -7407 | None | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[13]/sumofsqvals | 136916229 | None | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[13]/n | 50000 | None | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[14]/name | UserData | Overlap_flag | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[14]/distinct | 256 | 1 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[14]/minimum | 0 | None | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[14]/maximum | 255 | None | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[14]/average | 128.0167 | None | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[14]/median | 128 | None | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[14]/stddev | 73.9189 | None | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[14]/sumofvals | 6400833 | None | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[14]/sumofsqvals | 1092608099 | None | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[14]/n | 50000 | None | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[15]/name | PointSourceID | ScanAngle | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[15]/distinct | 35090 | 181 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[15]/minimum | 1 | -90 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[15]/maximum | 65533 | 90 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[15]/average | 32843.194 | -0.1481 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[15]/median | 33006.5 | -1.002 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[15]/stddev | 18919.097 | 52.3293 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[15]/sumofvals | 1642159700 | -7407.33 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[15]/sumofsqvals | 71830023161748 | 136916126.6743 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[16]/name | R | UserData | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[16]/distinct | 34988 | 256 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[16]/maximum | 65535 | 255 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[16]/average | 32794.1326 | 128.0167 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[16]/median | 32839 | 128 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[16]/stddev | 18913.267 | 73.9189 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[16]/sumofvals | 1639706632 | 6400833 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[16]/sumofsqvals | 71657982523508 | 1092608099 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[17]/name | G | PointSourceID | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[17]/distinct | 34983 | 35090 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[17]/minimum | 2 | 1 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[17]/maximum | 65535 | 65533 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[17]/average | 32614.5222 | 32843.194 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[17]/median | 32513 | 33006.5 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[17]/stddev | 18962.455 | 18919.097 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[17]/sumofvals | 1630726111 | 1642159700 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[17]/sumofsqvals | 71163728344713 | 71830023161748 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[18]/name | B | R | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[18]/distinct | 35058 | 34988 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[18]/minimum | 2 | 0 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[18]/maximum | 65532 | 65535 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[18]/average | 32785.0321 | 32794.1326 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[18]/median | 32795.5 | 32839 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[18]/stddev | 18934.4705 | 18913.267 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[18]/sumofvals | 1639251606 | 1639706632 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.json | /after_standardization/dimensions[18]/sumofsqvals | 71668266737894 | 71657982523508 | fix 2 + fix 7 |
| s_userdefined_32767_wrap | userdefined_32767_wrap.laz | header.version | 1.2 | 1.4 | fix 2 + fix 7 (3DT-2840/1972) |
| s_userdefined_32767_wrap | userdefined_32767_wrap.laz | header.point_format | 3 | 7 | fix 2 + fix 7 (3DT-2840/1972) |
| s_userdefined_32767_wrap | userdefined_32767_wrap.laz | header.point_record_length | 34 | 36 | fix 2 + fix 7 (3DT-2840/1972) |
| s_userdefined_32767_wrap | userdefined_32767_wrap.laz | header.mins | [np.float64(0.0), np.float64(3221225.472), np.float64(0.0)] | [np.float64(508843.74725), np.float64(2782974.6935), np.float64(-19.99975)] | fix 2 + fix 7 (3DT-2840/1972) |
| s_userdefined_32767_wrap | userdefined_32767_wrap.laz | header.maxs | [np.float64(29.99924999999348), np.float64(3221255.47125), np.float64(24.9995)] | [np.float64(508873.7465), np.float64(2783004.69275), np.float64(4.99975)] | fix 2 + fix 7 (3DT-2840/1972) |
| s_userdefined_32767_wrap | userdefined_32767_wrap.laz | header.number_of_points_by_return | [np.uint64(13231), np.uint64(11201), np.uint64(9235), np.uint64(7099), np.uint64(5057), np.uint64(0), np.uint64(0), np.u | [np.uint64(13231), np.uint64(11201), np.uint64(9235), np.uint64(7099), np.uint64(5057), np.uint64(3071), np.uint64(1106) | fix 2 + fix 7 (3DT-2840/1972) |
| s_userdefined_32767_wrap | userdefined_32767_wrap.laz | header.global_encoding | 0 | 16 | fix 2 + fix 7 (3DT-2840/1972) |
| s_userdefined_32767_wrap | userdefined_32767_wrap.laz | header.generating_software | rlas R package | 3Dtrees pc-standard 1.3.0 | fix 2 + fix 7 (3DT-2840/1972) |
| s_userdefined_32767_wrap | userdefined_32767_wrap.laz | header.offset_to_point_data | 565 | 1057 | fix 2 + fix 7 (3DT-2840/1972) |
| s_userdefined_32767_wrap | userdefined_32767_wrap.laz | header.legacy_point_count | 50000 | 0 | fix 2 + fix 7 (3DT-2840/1972) |
| s_userdefined_32767_wrap | userdefined_32767_wrap.laz | header.legacy_by_return | [13231, 11201, 9235, 7099, 5057] | [0, 0, 0, 0, 0] | fix 2 + fix 7 (3DT-2840/1972) |
| s_userdefined_32767_wrap | userdefined_32767_wrap.laz | vlrs (user_id, record_id) | [('LASF_Projection', 34735), ('LASF_Projection', 34736), ('LASF_Projection', 34737)] | [('LASF_Projection', 2112)] | fix 2 + fix 7 (3DT-2840/1972) |
| s_userdefined_32767_wrap | userdefined_32767_wrap.laz | vlr LASF_Projection/34735 | (0, 'by LAStools of rapidlasso GmbH', b'\x01\x00\x01\x00\x00\x00\x04\x00\x00\x04\x00\x00\x01\x00\x01\x00\x00\x0c\x00\x00 | (0, 'OGC WKT coordinate system', b'PROJCS["unknown",GEOGCS["unknown",DATUM["WGS_1984",SPHEROID["WGS 84",6378137,298.2572 | fix 2 + fix 7 (3DT-2840/1972) |
| s_userdefined_32767_wrap | userdefined_32767_wrap.laz | points | 50000 x 34 B | 50000 x 36 B | fix 2 + fix 7 (3DT-2840/1972) |
| s_userdefined_32767_wrap | userdefined_32767_wrap.log.jsonl | log messages (excluding las_check diagnostics) | [('INFO', 'CRS is not NA: TRUE'), ('WARN', 'CRS is NA'), ('ERROR', 'CRS is not transformable to epsg:4978'), ('WARN', 'R | [('INFO', 'CRS is not NA: FALSE'), ('INFO', 'CRS is transformable to 4978: TRUE'), ('INFO', 'Centroid is within land are | fix 2 + fix 7 |
| s_vlrs_misc | vlrs_misc.json | /after_standardization/dimensions (length) | 16 | 18 | fix 7 |
| s_vlrs_misc | vlrs_misc.json | /after_standardization/dimensions[10]/name | Synthetic_flag | ScannerChannel | fix 7 |
| s_vlrs_misc | vlrs_misc.json | /after_standardization/dimensions[10]/distinct | 2 | 1 | fix 7 |
| s_vlrs_misc | vlrs_misc.json | /after_standardization/dimensions[10]/minimum | None | 0 | fix 7 |
| s_vlrs_misc | vlrs_misc.json | /after_standardization/dimensions[10]/maximum | None | 0 | fix 7 |
| s_vlrs_misc | vlrs_misc.json | /after_standardization/dimensions[10]/average | None | 0 | fix 7 |
| s_vlrs_misc | vlrs_misc.json | /after_standardization/dimensions[10]/median | None | 0 | fix 7 |
| s_vlrs_misc | vlrs_misc.json | /after_standardization/dimensions[10]/stddev | None | 0 | fix 7 |
| s_vlrs_misc | vlrs_misc.json | /after_standardization/dimensions[10]/sumofvals | None | 0 | fix 7 |
| s_vlrs_misc | vlrs_misc.json | /after_standardization/dimensions[10]/sumofsqvals | None | 0 | fix 7 |
| s_vlrs_misc | vlrs_misc.json | /after_standardization/dimensions[10]/n | None | 50000 | fix 7 |
| s_vlrs_misc | vlrs_misc.json | /after_standardization/dimensions[11]/name | Keypoint_flag | Synthetic_flag | fix 7 |
| s_vlrs_misc | vlrs_misc.json | /after_standardization/dimensions[12]/name | Withheld_flag | Keypoint_flag | fix 7 |
| s_vlrs_misc | vlrs_misc.json | /after_standardization/dimensions[13]/name | ScanAngleRank | Withheld_flag | fix 7 |
| s_vlrs_misc | vlrs_misc.json | /after_standardization/dimensions[13]/distinct | 181 | 2 | fix 7 |
| s_vlrs_misc | vlrs_misc.json | /after_standardization/dimensions[13]/minimum | -90 | None | fix 7 |
| s_vlrs_misc | vlrs_misc.json | /after_standardization/dimensions[13]/maximum | 90 | None | fix 7 |
| s_vlrs_misc | vlrs_misc.json | /after_standardization/dimensions[13]/average | -0.0454 | None | fix 7 |
| s_vlrs_misc | vlrs_misc.json | /after_standardization/dimensions[13]/median | 0 | None | fix 7 |
| s_vlrs_misc | vlrs_misc.json | /after_standardization/dimensions[13]/stddev | 52.1924 | None | fix 7 |
| s_vlrs_misc | vlrs_misc.json | /after_standardization/dimensions[13]/sumofvals | -2272 | None | fix 7 |
| s_vlrs_misc | vlrs_misc.json | /after_standardization/dimensions[13]/sumofsqvals | 136199540 | None | fix 7 |
| s_vlrs_misc | vlrs_misc.json | /after_standardization/dimensions[13]/n | 50000 | None | fix 7 |
| s_vlrs_misc | vlrs_misc.json | /after_standardization/dimensions[14]/name | UserData | Overlap_flag | fix 7 |
| s_vlrs_misc | vlrs_misc.json | /after_standardization/dimensions[14]/distinct | 256 | 1 | fix 7 |
| s_vlrs_misc | vlrs_misc.json | /after_standardization/dimensions[14]/minimum | 0 | None | fix 7 |
| s_vlrs_misc | vlrs_misc.json | /after_standardization/dimensions[14]/maximum | 255 | None | fix 7 |
| s_vlrs_misc | vlrs_misc.json | /after_standardization/dimensions[14]/average | 127.6852 | None | fix 7 |
| s_vlrs_misc | vlrs_misc.json | /after_standardization/dimensions[14]/median | 128 | None | fix 7 |
| s_vlrs_misc | vlrs_misc.json | /after_standardization/dimensions[14]/stddev | 73.9023 | None | fix 7 |
| s_vlrs_misc | vlrs_misc.json | /after_standardization/dimensions[14]/sumofvals | 6384258 | None | fix 7 |
| s_vlrs_misc | vlrs_misc.json | /after_standardization/dimensions[14]/sumofsqvals | 1088247358 | None | fix 7 |
| s_vlrs_misc | vlrs_misc.json | /after_standardization/dimensions[14]/n | 50000 | None | fix 7 |
| s_vlrs_misc | vlrs_misc.json | /after_standardization/dimensions[15]/name | PointSourceID | ScanAngle | fix 7 |
| s_vlrs_misc | vlrs_misc.json | /after_standardization/dimensions[15]/distinct | 34923 | 181 | fix 7 |
| s_vlrs_misc | vlrs_misc.json | /after_standardization/dimensions[15]/minimum | 0 | -90 | fix 7 |
| s_vlrs_misc | vlrs_misc.json | /after_standardization/dimensions[15]/maximum | 65524 | 90 | fix 7 |
| s_vlrs_misc | vlrs_misc.json | /after_standardization/dimensions[15]/average | 32771.1683 | -0.0454 | fix 7 |
| s_vlrs_misc | vlrs_misc.json | /after_standardization/dimensions[15]/median | 32788 | 0 | fix 7 |
| s_vlrs_misc | vlrs_misc.json | /after_standardization/dimensions[15]/stddev | 18966.1082 | 52.1924 | fix 7 |
| s_vlrs_misc | vlrs_misc.json | /after_standardization/dimensions[15]/sumofvals | 1638558416 | -2271.9962 | fix 7 |
| s_vlrs_misc | vlrs_misc.json | /after_standardization/dimensions[15]/sumofsqvals | 71682776932852 | 136199481.2383 | fix 7 |
| s_vlrs_misc | vlrs_misc.laz | header.version | 1.2 | 1.4 | fix 7 (3DT-2840/1972) |
| s_vlrs_misc | vlrs_misc.laz | header.point_format | 1 | 6 | fix 7 (3DT-2840/1972) |
| s_vlrs_misc | vlrs_misc.laz | header.point_record_length | 28 | 30 | fix 7 (3DT-2840/1972) |
| s_vlrs_misc | vlrs_misc.laz | header.number_of_points_by_return | [np.uint64(13051), np.uint64(11315), np.uint64(9262), np.uint64(7115), np.uint64(5157), np.uint64(0), np.uint64(0), np.u | [np.uint64(13051), np.uint64(11315), np.uint64(9262), np.uint64(7115), np.uint64(5157), np.uint64(3059), np.uint64(1041) | fix 7 (3DT-2840/1972) |
| s_vlrs_misc | vlrs_misc.laz | header.global_encoding | 0 | 16 | fix 7 (3DT-2840/1972) |
| s_vlrs_misc | vlrs_misc.laz | header.generating_software | rlas R package | 3Dtrees pc-standard 1.3.0 | fix 7 (3DT-2840/1972) |
| s_vlrs_misc | vlrs_misc.laz | header.offset_to_point_data | 507 | 1241 | fix 7 (3DT-2840/1972) |
| s_vlrs_misc | vlrs_misc.laz | header.legacy_point_count | 50000 | 0 | fix 7 (3DT-2840/1972) |
| s_vlrs_misc | vlrs_misc.laz | header.legacy_by_return | [13051, 11315, 9262, 7115, 5157] | [0, 0, 0, 0, 0] | fix 7 (3DT-2840/1972) |
| s_vlrs_misc | vlrs_misc.laz | vlrs (user_id, record_id) | [('LASF_Projection', 34735), ('LASF_Spec', 3)] | [('LASF_Projection', 2112), ('LASF_Spec', 3)] | fix 7 (3DT-2840/1972) |
| s_vlrs_misc | vlrs_misc.laz | vlr LASF_Projection/34735 | (0, 'by LAStools of rapidlasso GmbH', b'\x01\x00\x01\x00\x00\x00\x04\x00\x00\x04\x00\x00\x01\x00\x01\x00\x01\x04\x00\x00 | (0, 'OGC WKT coordinate system', b'PROJCS["ETRS89 / UTM zone 32N",GEOGCS["ETRS89",DATUM["European_Terrestrial_Reference_ | fix 7 (3DT-2840/1972) |
| s_vlrs_misc | vlrs_misc.laz | vlr LASF_Spec/3 | (0, 'Text Area Description', b'hello from the synthetic corpus\x00') | (0, 'Text Area Description', b'hello from the synthetic corpus') | fix 7 (3DT-2840/1972) |
| s_vlrs_misc | vlrs_misc.laz | points | 50000 x 28 B | 50000 x 30 B | fix 7 (3DT-2840/1972) |
| s_vlrs_misc | vlrs_misc.log.jsonl | log messages (excluding las_check diagnostics) | [] | [('WARN', 'Point data format 1 written as 6 (LAS 1.4).'), ('WARN', 'Legacy scan angle ranks (whole degrees) were convert | fix 7 |
| s_wkt_bit_empty_wkt | wkt_bit_empty_wkt_convex_hull_wgs84.GeoJSON | (file) | absent | present | fix 2 |
| s_wkt_bit_empty_wkt | wkt_bit_empty_wkt.json | /before_standardization/crs | {"input":[[null]],"wkt":[[null]]} | {"input":[["EPSG:28356"]],"wkt":[["PROJCRS[\"GDA94 / MGA zone 56\",\n    BASEGEOGCRS[\"GDA94\",\n        DATUM[\"Geocent | fix 2 + fix 2 |
| s_wkt_bit_empty_wkt | wkt_bit_empty_wkt.json | /after_standardization/bbox/xmin | 0 | 257037.598 | fix 2 + fix 7 |
| s_wkt_bit_empty_wkt | wkt_bit_empty_wkt.json | /after_standardization/bbox/ymin | 0 | 6058601.702 | fix 2 + fix 7 |
| s_wkt_bit_empty_wkt | wkt_bit_empty_wkt.json | /after_standardization/bbox/xmax | 30 | 257067.598 | fix 2 + fix 7 |
| s_wkt_bit_empty_wkt | wkt_bit_empty_wkt.json | /after_standardization/bbox/ymax | 29.999 | 6058631.701 | fix 2 + fix 7 |
| s_wkt_bit_empty_wkt | wkt_bit_empty_wkt.json | /after_standardization/crs | {"input":[["EPSG:4978"]],"wkt":[["GEODCRS[\"WGS 84\",\n    ENSEMBLE[\"World Geodetic System 1984 ensemble\",\n        ME | {"input":[["EPSG:28356"]],"wkt":[["PROJCRS[\"GDA94 / MGA zone 56\",\n    BASEGEOGCRS[\"GDA94\",\n        DATUM[\"Geocent | fix 2 + fix 2 |
| s_wkt_bit_empty_wkt | wkt_bit_empty_wkt.json | /after_standardization/dimensions[0]/minimum | 0 | 257037.598 | fix 2 + fix 7 |
| s_wkt_bit_empty_wkt | wkt_bit_empty_wkt.json | /after_standardization/dimensions[0]/maximum | 30 | 257067.598 | fix 2 + fix 7 |
| s_wkt_bit_empty_wkt | wkt_bit_empty_wkt.json | /after_standardization/dimensions[0]/average | 15.0242 | 257052.6222 | fix 2 + fix 7 |
| s_wkt_bit_empty_wkt | wkt_bit_empty_wkt.json | /after_standardization/dimensions[0]/median | 14.9775 | 257052.5755 | fix 2 + fix 7 |
| s_wkt_bit_empty_wkt | wkt_bit_empty_wkt.json | /after_standardization/dimensions[0]/sumofvals | 751209.194 | 12852631109.194 | fix 2 + fix 7 |
| s_wkt_bit_empty_wkt | wkt_bit_empty_wkt.json | /after_standardization/dimensions[0]/sumofsqvals | 15029278.9443 | 3303802532323401.5 | fix 2 + fix 7 |
| s_wkt_bit_empty_wkt | wkt_bit_empty_wkt.json | /after_standardization/dimensions[1]/minimum | 0 | 6058601.702 | fix 2 + fix 7 |
| s_wkt_bit_empty_wkt | wkt_bit_empty_wkt.json | /after_standardization/dimensions[1]/maximum | 29.999 | 6058631.701 | fix 2 + fix 7 |
| s_wkt_bit_empty_wkt | wkt_bit_empty_wkt.json | /after_standardization/dimensions[1]/average | 14.9518 | 6058616.6538 | fix 2 + fix 7 |
| s_wkt_bit_empty_wkt | wkt_bit_empty_wkt.json | /after_standardization/dimensions[1]/median | 14.918 | 6058616.62 | fix 2 + fix 7 |
| s_wkt_bit_empty_wkt | wkt_bit_empty_wkt.json | /after_standardization/dimensions[1]/stddev | 8.637 | 8.6371 | fix 2 + fix 7 |
| s_wkt_bit_empty_wkt | wkt_bit_empty_wkt.json | /after_standardization/dimensions[1]/sumofvals | 747589.329 | 302930832689.329 | fix 2 + fix 7 |
| s_wkt_bit_empty_wkt | wkt_bit_empty_wkt.json | /after_standardization/dimensions[1]/sumofsqvals | 14907601.2952 | 1.8353417878807345e+18 | fix 2 + fix 7 |
| s_wkt_bit_empty_wkt | wkt_bit_empty_wkt.json | /after_standardization/dimensions[2]/minimum | 0 | 0.001 | fix 2 + fix 7 |
| s_wkt_bit_empty_wkt | wkt_bit_empty_wkt.json | /after_standardization/dimensions[2]/maximum | 24.999 | 25 | fix 2 + fix 7 |
| s_wkt_bit_empty_wkt | wkt_bit_empty_wkt.json | /after_standardization/dimensions[2]/average | 12.4835 | 12.4845 | fix 2 + fix 7 |
| s_wkt_bit_empty_wkt | wkt_bit_empty_wkt.json | /after_standardization/dimensions[2]/median | 12.5045 | 12.5055 | fix 2 + fix 7 |
| s_wkt_bit_empty_wkt | wkt_bit_empty_wkt.json | /after_standardization/dimensions[2]/sumofvals | 624175.822 | 624225.822 | fix 2 + fix 7 |
| s_wkt_bit_empty_wkt | wkt_bit_empty_wkt.json | /after_standardization/dimensions[2]/sumofsqvals | 10400286.967 | 10401535.3687 | fix 2 + fix 7 |
| s_wkt_bit_empty_wkt | wkt_bit_empty_wkt.laz | header.mins | [np.float64(0.0), np.float64(4294967.296), np.float64(0.0)] | [np.float64(257037.598), np.float64(6058601.702), np.float64(0.001)] | fix 2 + fix 7 (3DT-2840/1972) |
| s_wkt_bit_empty_wkt | wkt_bit_empty_wkt.laz | header.maxs | [np.float64(30.0), np.float64(4294997.295), np.float64(24.999)] | [np.float64(257067.598), np.float64(6058631.701), np.float64(25.0)] | fix 2 + fix 7 (3DT-2840/1972) |
| s_wkt_bit_empty_wkt | wkt_bit_empty_wkt.laz | header.generating_software | rlas R package | 3Dtrees pc-standard 1.3.0 | fix 2 + fix 7 (3DT-2840/1972) |
| s_wkt_bit_empty_wkt | wkt_bit_empty_wkt.laz | header.offset_to_point_data | 1719 | 1154 | fix 2 + fix 7 (3DT-2840/1972) |
| s_wkt_bit_empty_wkt | wkt_bit_empty_wkt.laz | vlrs (user_id, record_id) | [('LASF_Projection', 34735), ('LASF_Projection', 2112)] | [('LASF_Projection', 2112)] | fix 2 + fix 7 (3DT-2840/1972) |
| s_wkt_bit_empty_wkt | wkt_bit_empty_wkt.laz | vlr LASF_Projection/34735 | (0, 'by LAStools of rapidlasso GmbH', b'\x01\x00\x01\x00\x00\x00\x04\x00\x00\x04\x00\x00\x01\x00\x01\x00\x01\x04\x00\x00 | (0, 'OGC WKT coordinate system', b'PROJCS["GDA94 / MGA zone 56",GEOGCS["GDA94",DATUM["Geocentric_Datum_of_Australia_1994 | fix 2 + fix 7 (3DT-2840/1972) |
| s_wkt_bit_empty_wkt | wkt_bit_empty_wkt.laz | point records |  | 50000 records differ; by dimension: {'X': 50000, 'Y': 50000, 'Z': 50000, 'scan_angle': 24796} | fix 2 + fix 7 (3DT-2840/1972) |
| s_wkt_bit_empty_wkt | wkt_bit_empty_wkt.log.jsonl | log messages (excluding las_check diagnostics) | [('INFO', 'CRS is not NA: TRUE'), ('WARN', 'CRS is NA'), ('ERROR', 'CRS is not transformable to epsg:4978'), ('WARN', 'R | [('INFO', 'CRS is not NA: FALSE'), ('INFO', 'CRS is transformable to 4978: TRUE'), ('INFO', 'Centroid is within land are | fix 2 + fix 7 |
| s_wkt_in_evlr | wkt_in_evlr.json | /before_standardization/crs | {"input":[["PROJCS[\"ETRS89 / UTM zone 32N\",GEOGCS[\"ETRS89\",DATUM[\"European_Terrestrial_Reference_System_1989\",SPHE | {"input":[["EPSG:25832"]],"wkt":[["PROJCRS[\"ETRS89 / UTM zone 32N\",\n    BASEGEOGCRS[\"ETRS89\",\n        DATUM[\"Euro | fix 2 |
| s_wkt_in_evlr | wkt_in_evlr.json | /after_standardization/crs | {"input":[["PROJCS[\"ETRS89 / UTM zone 32N\",GEOGCS[\"ETRS89\",DATUM[\"European_Terrestrial_Reference_System_1989\",SPHE | {"input":[["EPSG:25832"]],"wkt":[["PROJCRS[\"ETRS89 / UTM zone 32N\",\n    BASEGEOGCRS[\"ETRS89\",\n        DATUM[\"Euro | fix 2 |
| s_wkt_in_evlr | wkt_in_evlr.laz | header.generating_software | rlas R package | 3Dtrees pc-standard 1.3.0 | fix 7 (3DT-2840/1972) |
| s_wkt_in_evlr | wkt_in_evlr.laz | header.offset_to_point_data | 469 | 1156 | fix 7 (3DT-2840/1972) |
| s_wkt_in_evlr | wkt_in_evlr.laz | vlrs (user_id, record_id) | [] | [('LASF_Projection', 2112)] | fix 7 (3DT-2840/1972) |
| s_wkt_in_evlr | wkt_in_evlr.laz | evlrs (user_id, record_id) | [('LASF_Projection', 2112)] | [] | fix 7 (3DT-2840/1972) |
| s_wkt_in_evlr | wkt_in_evlr.laz | point records |  | 25099 records differ; by dimension: {'scan_angle': 25099} | fix 7 (3DT-2840/1972) |
| s_wkt_in_evlr | wkt_in_evlr.log.jsonl | log messages (excluding las_check diagnostics) | [] | [('WARN', 'Dropped the EVLR LASF_Projection/2112 ("OGC WKT").')] | fix 7 |
| s_wsl_pf7_bit_unset_compd | wsl_pf7_bit_unset_compd_convex_hull_wgs84.GeoJSON | (file) | absent | present | fix 2 |
| s_wsl_pf7_bit_unset_compd | wsl_pf7_bit_unset_compd.json | /before_standardization/crs | {"input":[[null]],"wkt":[[null]]} | {"input":[["EPSG:25832+7837"]],"wkt":[["COMPOUNDCRS[\"ETRS89 / UTM zone 32N + DHHN2016 height\",\n    PROJCRS[\"ETRS89 / | fix 2 + fix 2 |
| s_wsl_pf7_bit_unset_compd | wsl_pf7_bit_unset_compd.json | /after_standardization/bbox/xmin | 0 | 413000 | fix 2 + fix 7 |
| s_wsl_pf7_bit_unset_compd | wsl_pf7_bit_unset_compd.json | /after_standardization/bbox/ymin | 0 | 5318000.001 | fix 2 + fix 7 |
| s_wsl_pf7_bit_unset_compd | wsl_pf7_bit_unset_compd.json | /after_standardization/bbox/xmax | 29.999 | 413029.999 | fix 2 + fix 7 |
| s_wsl_pf7_bit_unset_compd | wsl_pf7_bit_unset_compd.json | /after_standardization/bbox/ymax | 29.998 | 5318029.999 | fix 2 + fix 7 |
| s_wsl_pf7_bit_unset_compd | wsl_pf7_bit_unset_compd.json | /after_standardization/crs | {"input":[["EPSG:4978"]],"wkt":[["GEODCRS[\"WGS 84\",\n    ENSEMBLE[\"World Geodetic System 1984 ensemble\",\n        ME | {"input":[["EPSG:25832+7837"]],"wkt":[["COMPOUNDCRS[\"ETRS89 / UTM zone 32N + DHHN2016 height\",\n    PROJCRS[\"ETRS89 / | fix 2 + fix 2 |
| s_wsl_pf7_bit_unset_compd | wsl_pf7_bit_unset_compd.json | /after_standardization/dimensions[0]/minimum | 0 | 413000 | fix 2 + fix 7 |
| s_wsl_pf7_bit_unset_compd | wsl_pf7_bit_unset_compd.json | /after_standardization/dimensions[0]/maximum | 29.999 | 413029.999 | fix 2 + fix 7 |
| s_wsl_pf7_bit_unset_compd | wsl_pf7_bit_unset_compd.json | /after_standardization/dimensions[0]/average | 15.0009 | 413015.0009 | fix 2 + fix 7 |
| s_wsl_pf7_bit_unset_compd | wsl_pf7_bit_unset_compd.json | /after_standardization/dimensions[0]/median | 15.0855 | 413015.0855 | fix 2 + fix 7 |
| s_wsl_pf7_bit_unset_compd | wsl_pf7_bit_unset_compd.json | /after_standardization/dimensions[0]/sumofvals | 300017.153 | 8260300017.153 | fix 2 + fix 7 |
| s_wsl_pf7_bit_unset_compd | wsl_pf7_bit_unset_compd.json | /after_standardization/dimensions[0]/sumofsqvals | 5999548.7312 | 3411627820167926.5 | fix 2 + fix 7 |
| s_wsl_pf7_bit_unset_compd | wsl_pf7_bit_unset_compd.json | /after_standardization/dimensions[1]/minimum | 0 | 5318000.001 | fix 2 + fix 7 |
| s_wsl_pf7_bit_unset_compd | wsl_pf7_bit_unset_compd.json | /after_standardization/dimensions[1]/maximum | 29.998 | 5318029.999 | fix 2 + fix 7 |
| s_wsl_pf7_bit_unset_compd | wsl_pf7_bit_unset_compd.json | /after_standardization/dimensions[1]/average | 15.0613 | 5318015.0623 | fix 2 + fix 7 |
| s_wsl_pf7_bit_unset_compd | wsl_pf7_bit_unset_compd.json | /after_standardization/dimensions[1]/median | 15.114 | 5318015.115 | fix 2 + fix 7 |
| s_wsl_pf7_bit_unset_compd | wsl_pf7_bit_unset_compd.json | /after_standardization/dimensions[1]/stddev | 8.6706 | 8.6705 | fix 2 + fix 7 |
| s_wsl_pf7_bit_unset_compd | wsl_pf7_bit_unset_compd.json | /after_standardization/dimensions[1]/sumofvals | 301225.388 | 106360301245.388 | fix 2 + fix 7 |
| s_wsl_pf7_bit_unset_compd | wsl_pf7_bit_unset_compd.json | /after_standardization/dimensions[1]/sumofsqvals | 6040335.4154 | 5.656256840519877e+17 | fix 2 + fix 7 |
| s_wsl_pf7_bit_unset_compd | wsl_pf7_bit_unset_compd.json | /after_standardization/dimensions[2]/minimum | 0 | 250.001 | fix 2 + fix 7 |
| s_wsl_pf7_bit_unset_compd | wsl_pf7_bit_unset_compd.json | /after_standardization/dimensions[2]/maximum | 24.999 | 275 | fix 2 + fix 7 |
| s_wsl_pf7_bit_unset_compd | wsl_pf7_bit_unset_compd.json | /after_standardization/dimensions[2]/average | 12.4976 | 262.4986 | fix 2 + fix 7 |
| s_wsl_pf7_bit_unset_compd | wsl_pf7_bit_unset_compd.json | /after_standardization/dimensions[2]/median | 12.506 | 262.507 | fix 2 + fix 7 |
| s_wsl_pf7_bit_unset_compd | wsl_pf7_bit_unset_compd.json | /after_standardization/dimensions[2]/sumofvals | 249952.161 | 5249972.161 | fix 2 + fix 7 |
| s_wsl_pf7_bit_unset_compd | wsl_pf7_bit_unset_compd.json | /after_standardization/dimensions[2]/sumofsqvals | 4163961.4676 | 1379150541.8919 | fix 2 + fix 7 |
| s_wsl_pf7_bit_unset_compd | wsl_pf7_bit_unset_compd.laz | header.mins | [np.float64(0.0), np.float64(4294967.296), np.float64(0.0)] | [np.float64(413000.0), np.float64(5318000.001), np.float64(250.001)] | fix 2 + fix 7 (3DT-2840/1972) |
| s_wsl_pf7_bit_unset_compd | wsl_pf7_bit_unset_compd.laz | header.maxs | [np.float64(29.99900000001071), np.float64(4294997.294), np.float64(24.998999999999995)] | [np.float64(413029.999), np.float64(5318029.999), np.float64(275.0)] | fix 2 + fix 7 (3DT-2840/1972) |
| s_wsl_pf7_bit_unset_compd | wsl_pf7_bit_unset_compd.laz | header.global_encoding | 0 | 16 | fix 2 + fix 7 (3DT-2840/1972) |
| s_wsl_pf7_bit_unset_compd | wsl_pf7_bit_unset_compd.laz | header.generating_software | rlas R package | 3Dtrees pc-standard 1.3.0 | fix 2 + fix 7 (3DT-2840/1972) |
| s_wsl_pf7_bit_unset_compd | wsl_pf7_bit_unset_compd.laz | header.offset_to_point_data | 1486 | 1416 | fix 2 + fix 7 (3DT-2840/1972) |
| s_wsl_pf7_bit_unset_compd | wsl_pf7_bit_unset_compd.laz | vlrs (user_id, record_id) | [('LASF_Projection', 2112), ('LASF_Projection', 34735)] | [('LASF_Projection', 2112)] | fix 2 + fix 7 (3DT-2840/1972) |
| s_wsl_pf7_bit_unset_compd | wsl_pf7_bit_unset_compd.laz | vlr LASF_Projection/2112 | (0, 'by LAStools of rapidlasso GmbH', b'COMPD_CS["ETRS89 / UTM zone 32N + DHHN2016 height",PROJCS["ETRS89 / UTM zone 32N | (0, 'OGC WKT coordinate system', b'COMPD_CS["ETRS89 / UTM zone 32N + DHHN2016 height",PROJCS["ETRS89 / UTM zone 32N",GEO | fix 2 + fix 7 (3DT-2840/1972) |
| s_wsl_pf7_bit_unset_compd | wsl_pf7_bit_unset_compd.laz | point records |  | 20000 records differ; by dimension: {'X': 20000, 'Y': 20000, 'Z': 20000, 'scan_angle': 10055} | fix 2 + fix 7 (3DT-2840/1972) |
| s_wsl_pf7_bit_unset_compd | wsl_pf7_bit_unset_compd.log.jsonl | log messages (excluding las_check diagnostics) | [('INFO', 'CRS is not NA: TRUE'), ('WARN', 'CRS is NA'), ('ERROR', 'CRS is not transformable to epsg:4978'), ('WARN', 'R | [('INFO', 'CRS is not NA: FALSE'), ('INFO', 'CRS is transformable to 4978: TRUE'), ('INFO', 'Centroid is within land are | fix 2 + fix 2 + fix 7 |
