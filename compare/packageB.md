# Package B originals vs 1.3.0

- Runs as is: 58 of 58 files pass.
- Runs with the expected EPSG as uploader CRS: 15 of 15 pass.
- PASS means the CRS that 1.3.0 found (before any conversion) is the expected EPSG.
- ~ marks an EPSG that is expected but not named exactly in the file.

| dataset | file | run | expected EPSG | CRS found | where | plausible | converted | result | note |
|---|---|---|---|---|---|---|---|---|---|
| 223 | 2023-10-06 cfb054 0.020 m.laz | as is | ~32632 | 32632 | file_wkt | yes | no | **PASS** | Identified the CRS as EPSG:32632. |
| 404 | 2026-03-02_Mathisleweiher.laz | as is | ~32632 | 32632 | file_wkt | yes | no | **PASS** | Identified the CRS as EPSG:32632. |
| 1214 | FLM10_ScanPos001-SINGLESCANS-220323_125936.las | as is | ~32617 | 32617 | file_geokeys | yes | no | **PASS** | Rebuilt the user-defined GeoKeys projection from its parameters.; Several EPSG codes fit the definition equally (3449, 32617); chose EPSG:32617, whose area of u |
| 1214 | FLM10_ScanPos001-SINGLESCANS-220323_125936.las | uploader CRS | ~32617 | 32617 | source_crs_uploader | yes | no | **PASS** | The uploader-confirmed source CRS (WGS 84 / UTM zone 17N) overrides the file CRS WGS 84 / UTM zone 17N. |
| 1285 | FLM10_ScanPos001-SINGLESCANS-221017_104539.las | as is | ~32617 | 32617 | file_geokeys | yes | no | **PASS** | Rebuilt the user-defined GeoKeys projection from its parameters.; Several EPSG codes fit the definition equally (3449, 32617); chose EPSG:32617, whose area of u |
| 1285 | FLM10_ScanPos001-SINGLESCANS-221017_104539.las | uploader CRS | ~32617 | 32617 | source_crs_uploader | yes | no | **PASS** | The uploader-confirmed source CRS (WGS 84 / UTM zone 17N) overrides the file CRS WGS 84 / UTM zone 17N. |
| 1290 | FLM10_ScanPos001-SINGLESCANS-230313_104446.las | as is | ~32617 | 32617 | file_geokeys | yes | no | **PASS** | Rebuilt the user-defined GeoKeys projection from its parameters.; Several EPSG codes fit the definition equally (3449, 32617); chose EPSG:32617, whose area of u |
| 1290 | FLM10_ScanPos001-SINGLESCANS-230313_104446.las | uploader CRS | ~32617 | 32617 | source_crs_uploader | yes | no | **PASS** | The uploader-confirmed source CRS (WGS 84 / UTM zone 17N) overrides the file CRS WGS 84 / UTM zone 17N. |
| 1291 | FLM10_ScanPos002-SINGLESCANS-220323_130944.las | as is | ~32617 | 32617 | file_geokeys | yes | no | **PASS** | Rebuilt the user-defined GeoKeys projection from its parameters.; Several EPSG codes fit the definition equally (3449, 32617); chose EPSG:32617, whose area of u |
| 1291 | FLM10_ScanPos002-SINGLESCANS-220323_130944.las | uploader CRS | ~32617 | 32617 | source_crs_uploader | yes | no | **PASS** | The uploader-confirmed source CRS (WGS 84 / UTM zone 17N) overrides the file CRS WGS 84 / UTM zone 17N. |
| 1292 | FLM10_ScanPos002-SINGLESCANS-221017_104719.las | as is | ~32617 | 32617 | file_geokeys | yes | no | **PASS** | Rebuilt the user-defined GeoKeys projection from its parameters.; Several EPSG codes fit the definition equally (3449, 32617); chose EPSG:32617, whose area of u |
| 1292 | FLM10_ScanPos002-SINGLESCANS-221017_104719.las | uploader CRS | ~32617 | 32617 | source_crs_uploader | yes | no | **PASS** | The uploader-confirmed source CRS (WGS 84 / UTM zone 17N) overrides the file CRS WGS 84 / UTM zone 17N. |
| 1368 | 210808_123044_T4B_LAS.las | as is | ~31983 | 31983 | file_wkt | yes | no | **PASS** | The WKT record was used although the global-encoding WKT bit is not set.; Identified the CRS as EPSG:31983. |
| 1368 | 210808_123044_T4B_LAS.las | uploader CRS | ~31983 | 31983 | source_crs_uploader | yes | no | **PASS** | The uploader-confirmed source CRS (SIRGAS 2000 / UTM zone 23S) overrides the file CRS SIRGAS 2000 / UTM zone 23S. |
| 1368 | 210808_153646_T4A_LAS.las | as is | ~31983 | 31983 | file_wkt | yes | no | **PASS** | The WKT record was used although the global-encoding WKT bit is not set.; Identified the CRS as EPSG:31983. |
| 1368 | 210808_153646_T4A_LAS.las | uploader CRS | ~31983 | 31983 | source_crs_uploader | yes | no | **PASS** | The uploader-confirmed source CRS (SIRGAS 2000 / UTM zone 23S) overrides the file CRS SIRGAS 2000 / UTM zone 23S. |
| 1368 | 210809_141112_T1A&T1B_LAS.las | as is | ~31983 | 31983 | file_wkt | yes | no | **PASS** | The WKT record was used although the global-encoding WKT bit is not set.; Identified the CRS as EPSG:31983. |
| 1368 | 210809_141112_T1A&T1B_LAS.las | uploader CRS | ~31983 | 31983 | source_crs_uploader | yes | no | **PASS** | The uploader-confirmed source CRS (SIRGAS 2000 / UTM zone 23S) overrides the file CRS SIRGAS 2000 / UTM zone 23S. |
| 1368 | 210809_141112_T1A_LAS2.las | as is | ~31983 | 31983 | file_wkt | yes | no | **PASS** | The WKT record was used although the global-encoding WKT bit is not set.; Identified the CRS as EPSG:31983. |
| 1368 | 210809_141112_T1A_LAS2.las | uploader CRS | ~31983 | 31983 | source_crs_uploader | yes | no | **PASS** | The uploader-confirmed source CRS (SIRGAS 2000 / UTM zone 23S) overrides the file CRS SIRGAS 2000 / UTM zone 23S. |
| 1368 | 210809_194506_T3_LAS.las | as is | ~31983 | 31983 | file_wkt | yes | no | **PASS** | The WKT record was used although the global-encoding WKT bit is not set.; Identified the CRS as EPSG:31983. |
| 1368 | 210809_194506_T3_LAS.las | uploader CRS | ~31983 | 31983 | source_crs_uploader | yes | no | **PASS** | The uploader-confirmed source CRS (SIRGAS 2000 / UTM zone 23S) overrides the file CRS SIRGAS 2000 / UTM zone 23S. |
| 1368 | 210810_140134_T1B_LAS.las | as is | ~31983 | 31983 | file_wkt | yes | no | **PASS** | The WKT record was used although the global-encoding WKT bit is not set.; Identified the CRS as EPSG:31983. |
| 1368 | 210810_140134_T1B_LAS.las | uploader CRS | ~31983 | 31983 | source_crs_uploader | yes | no | **PASS** | The uploader-confirmed source CRS (SIRGAS 2000 / UTM zone 23S) overrides the file CRS SIRGAS 2000 / UTM zone 23S. |
| 1368 | 210810_182550_T2_LAS.las | as is | ~31983 | 31983 | file_wkt | yes | no | **PASS** | The WKT record was used although the global-encoding WKT bit is not set.; Identified the CRS as EPSG:31983. |
| 1368 | 210810_182550_T2_LAS.las | uploader CRS | ~31983 | 31983 | source_crs_uploader | yes | no | **PASS** | The uploader-confirmed source CRS (SIRGAS 2000 / UTM zone 23S) overrides the file CRS SIRGAS 2000 / UTM zone 23S. |
| 1368 | T3&T4A&T4B_MERGED_LAS-004.las | as is | ~31983 | 31983 | file_wkt | yes | no | **PASS** | The WKT record was used although the global-encoding WKT bit is not set.; Identified the CRS as EPSG:31983. |
| 1368 | T3&T4A&T4B_MERGED_LAS-004.las | uploader CRS | ~31983 | 31983 | source_crs_uploader | yes | no | **PASS** | The uploader-confirmed source CRS (SIRGAS 2000 / UTM zone 23S) overrides the file CRS SIRGAS 2000 / UTM zone 23S. |
| 1796 | 60m.laz | as is | ~32611 | 32611 | file_wkt | yes | no | **PASS** | Identified the CRS as EPSG:32611. |
| 1797 | 60m_Creek.laz | as is | ~32611 | 32611 | file_wkt | yes | no | **PASS** | Identified the CRS as EPSG:32611. |
| 1798 | 120m.laz | as is | ~32611 | 32611 | file_wkt | yes | no | **PASS** | Identified the CRS as EPSG:32611. |
| 1920 | NRCNP003b_01_class_elev_d_orient_trans00_re_z56.laz | as is | 28356 | 28356 | file_geokeys | yes | no | **PASS** | The WKT bit is set but the WKT record is empty or missing; used the GeoKeys. |
| 1938 | NRCNP003b_02_class_elev_d_orient_trans00_re_z56.laz | as is | 28356 | 28356 | file_geokeys | yes | no | **PASS** | The WKT bit is set but the WKT record is empty or missing; used the GeoKeys. |
| 1940 | NRCNP012_01_class_elev_d_orient_trans00_re_z56.laz | as is | 28356 | 28356 | file_geokeys | yes | no | **PASS** | The WKT bit is set but the WKT record is empty or missing; used the GeoKeys. |
| 1942 | NRCSF001a_01_class_elev_d_orient_trans00_re_z56.laz | as is | 28356 | 28356 | file_geokeys | yes | no | **PASS** | The WKT bit is set but the WKT record is empty or missing; used the GeoKeys. |
| 1943 | NRCSF001b_01_class_elev_d_orient_trans00_re_z56.laz | as is | 28356 | 28356 | file_geokeys | yes | no | **PASS** | The WKT bit is set but the WKT record is empty or missing; used the GeoKeys. |
| 1944 | NRCSF001c_01_class_elev_d_orient_trans00_re_z56.laz | as is | 28356 | 28356 | file_geokeys | yes | no | **PASS** | The WKT bit is set but the WKT record is empty or missing; used the GeoKeys. |
| 1945 | NRCSF001d_01_class_elev_d_orient_trans00_re_z56.laz | as is | 28356 | 28356 | file_geokeys | yes | no | **PASS** | The WKT bit is set but the WKT record is empty or missing; used the GeoKeys. |
| 1946 | NRCSF002a_01_class_elev_d_orient_trans00_re_z56.laz | as is | 28356 | 28356 | file_geokeys | yes | no | **PASS** | The WKT bit is set but the WKT record is empty or missing; used the GeoKeys. |
| 1947 | NRCSF002c_01_class_elev_d_orient_trans00_re_z56.laz | as is | 28356 | 28356 | file_geokeys | yes | no | **PASS** | The WKT bit is set but the WKT record is empty or missing; used the GeoKeys. |
| 1948 | NRCSF002d_01_class_elev_d_orient_trans00_re_z56.laz | as is | 28356 | 28356 | file_geokeys | yes | no | **PASS** | The WKT bit is set but the WKT record is empty or missing; used the GeoKeys. |
| 1949 | NRCSF002d_02_class_elev_d_orient_trans00_re_z56.laz | as is | 28356 | 28356 | file_geokeys | yes | no | **PASS** | The WKT bit is set but the WKT record is empty or missing; used the GeoKeys. |
| 1950 | NRCSF004a_01_class_elev_d_orient_trans00_re_z56.laz | as is | 28356 | 28356 | file_geokeys | yes | no | **PASS** | The WKT bit is set but the WKT record is empty or missing; used the GeoKeys. |
| 1951 | NRCSF004c_01_class_elev_d_orient_trans00_re_z56.laz | as is | 28356 | 28356 | file_geokeys | yes | no | **PASS** | The WKT bit is set but the WKT record is empty or missing; used the GeoKeys. |
| 1957 | NRCSF009a_01_class_elev_d_orient_trans00_re_z56.laz | as is | 28356 | 28356 | file_geokeys | yes | no | **PASS** | The WKT bit is set but the WKT record is empty or missing; used the GeoKeys. |
| 1958 | NRCSF010_01_class_elev_d_orient_trans00_re_z56.laz | as is | 28356 | 28356 | file_geokeys | yes | no | **PASS** | The WKT bit is set but the WKT record is empty or missing; used the GeoKeys. |
| 1959 | NRCSF013_01_class_elev_d_orient_trans00_re_z56.laz | as is | 28356 | 28356 | file_geokeys | yes | no | **PASS** | The WKT bit is set but the WKT record is empty or missing; used the GeoKeys. |
| 1961 | NRCSF004d_01_class_elev_d_orient_trans00_re_z56.laz | as is | 28356 | 28356 | file_geokeys | yes | no | **PASS** | The WKT bit is set but the WKT record is empty or missing; used the GeoKeys. |
| 1983 | 1503B_TLS.laz | as is | 32632 | 32632 | file_geokeys | yes | no | **PASS** | The WKT bit is set but the WKT record is empty or missing; used the GeoKeys. |
| 1984 | 1326B_ULS.laz | as is | ~32632 | 32632 | file_wkt | yes | no | **PASS** | Identified the CRS as EPSG:32632. |
| 1985 | 1330O_ULS.laz | as is | ~32632 | 32632 | file_wkt | yes | no | **PASS** | Identified the CRS as EPSG:32632. |
| 1986 | 1364NS_ULS.laz | as is | ~32632 | 32632 | file_wkt | yes | no | **PASS** | Identified the CRS as EPSG:32632. |
| 1987 | 1368B_ULS.laz | as is | ~32632 | 32632 | file_wkt | yes | no | **PASS** | Identified the CRS as EPSG:32632. |
| 1988 | 1399B_ULS.laz | as is | ~32632 | 32632 | file_wkt | yes | no | **PASS** | Identified the CRS as EPSG:32632. |
| 1989 | 1428O_ULS.laz | as is | ~32632 | 32632 | file_wkt | yes | no | **PASS** | Identified the CRS as EPSG:32632. |
| 1990 | 1433NS_ULS.laz | as is | ~32632 | 32632 | file_wkt | yes | no | **PASS** | Identified the CRS as EPSG:32632. |
| 2002 | NRCSF008_01_class_elev_d_orient_trans00_re_z56.laz | as is | 28356 | 28356 | file_geokeys | yes | no | **PASS** | The WKT bit is set but the WKT record is empty or missing; used the GeoKeys. |
| 2003 | NRCSF007b_01_class_elev_d_orient_trans00_re_z56.laz | as is | 28356 | 28356 | file_geokeys | yes | no | **PASS** | The WKT bit is set but the WKT record is empty or missing; used the GeoKeys. |
| 2004 | NRCSF006a_01_class_elev_d_orient_trans00_re_z56.laz | as is | 28356 | 28356 | file_geokeys | yes | no | **PASS** | The WKT bit is set but the WKT record is empty or missing; used the GeoKeys. |
| 2005 | 1326B_TLS.laz | as is | 32632 | 32632 | file_geokeys | yes | no | **PASS** | The WKT bit is set but the WKT record is empty or missing; used the GeoKeys. |
| 2006 | 1452NS_ULS.laz | as is | ~32632 | 32632 | file_wkt | yes | no | **PASS** | Identified the CRS as EPSG:32632. |
| 2007 | 1478B_ULS.laz | as is | ~32632 | 32632 | file_wkt | yes | no | **PASS** | Identified the CRS as EPSG:32632. |
| 2008 | 1479B_ULS.laz | as is | ~32632 | 32632 | file_wkt | yes | no | **PASS** | Identified the CRS as EPSG:32632. |
| 2009 | 1503B_ULS.laz | as is | ~32632 | 32632 | file_wkt | yes | no | **PASS** | Identified the CRS as EPSG:32632. |
| 2351 | VUK__5__Cahnov-Soutok__NA__ULS.laz | as is | ~8353 | 8353 | file_wkt | yes | no | **PASS** | The WKT record was used although the global-encoding WKT bit is not set.; Identified the CRS as EPSG:8353. |
| 2351 | VUK__5__Cahnov-Soutok__NA__ULS.laz | uploader CRS | ~8353 | 8353 | source_crs_uploader | yes | no | **PASS** | The uploader-confirmed source CRS (S-JTSK [JTSK03] / Krovak East North) overrides the file CRS S-JTSK [JTSK03] / Krovak East North. |
| 2577 | point cloud 117.las | as is | ~4326 | 4326 | file_wkt | yes | EPSG:32719 | **PASS** | Dropped the datum shift (TOWGS84 / BoundCRS) and used its source CRS. |
| 3248 | friedhof_leica_swisstop_FlaiAi.laz | as is | 2056 | 2056 | file_wkt | yes | no | **PASS** | The WKT record was used although the global-encoding WKT bit is not set. |
| 3248 | friedhof_leica_swisstop_FlaiAi.laz | uploader CRS | 2056 | 2056 | source_crs_uploader | yes | no | **PASS** | The uploader-confirmed source CRS (CH1903+ / LV95) overrides the file CRS CH1903+ / LV95. |
| 3643 | cloud0.las | as is | 4326 | 4326 | file_geokeys | yes | EPSG:32650 | **PASS** |  |
| 3650 | cloud0.las | as is | 4326 | 4326 | file_geokeys | yes | EPSG:32650 | **PASS** |  |
| 3684 | cloud1.las | as is | 4326 | 4326 | file_geokeys | yes | EPSG:32650 | **PASS** |  |
| 3782 | Example_Platane.laz | as is | ~32632 | 32632 | file_wkt | yes | no | **PASS** | Identified the CRS as EPSG:32632. |
