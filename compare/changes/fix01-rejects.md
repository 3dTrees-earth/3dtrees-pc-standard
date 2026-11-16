44 changed outputs in 67 cases, 0 unexplained.

| reason | cases |
|---|---|
| fix 1 (3DT-2048/2585): unusable input rejected, nothing written | 8: s_reject_not_las, s_reject_offset_nan, s_reject_scale_nan, s_reject_scale_negative, s_reject_scale_zero, s_reject_truncated, s_reject_version_15, s_reject_zero_points |
| fix 1: odd but valid scale factors are read (1.2.1 stopped) | 3: s_dji_degrees_1e-8, s_scale_0002, s_scale_0003_nondecimal |

| case | output | key | 1.2.1 port | 1.3.0 | reason |
|---|---|---|---|---|---|
| s_dji_degrees_1e-8 | exit status | rc | 1 | 0 | fix 1: odd but valid scale factors are read (1.2.1 stopped) |
| s_dji_degrees_1e-8 | exit status | error | Error: Invalid header: X scale factors should be factor ten of 0.1 or 0.5 or 0.25 not 1e-08 | None | fix 1: odd but valid scale factors are read (1.2.1 stopped) |
| s_dji_degrees_1e-8 | dji_degrees_1e-8.json | (file) | absent | present | fix 1: odd but valid scale factors are read (1.2.1 stopped) |
| s_dji_degrees_1e-8 | dji_degrees_1e-8.laz | (file) | absent | present | fix 1: odd but valid scale factors are read (1.2.1 stopped) |
| s_dji_degrees_1e-8 | dji_degrees_1e-8.log.jsonl | log messages (excluding las_check diagnostics) | [] | [('INFO', 'File dji_degrees_1e-8 is valid and has been written to dji_degrees_1e-8.laz.'), ('INFO', 'Writing Lasinfo for | fix 1: odd but valid scale factors are read (1.2.1 stopped) |
| s_reject_not_las | exit status | error | None | Error: The input is not a LAS/LAZ file (the LASF signature is missing). | fix 1 (3DT-2048/2585): unusable input rejected, nothing written |
| s_reject_not_las | reject_not_las.log.jsonl | (file) | present | absent | fix 1 (3DT-2048/2585): unusable input rejected, nothing written |
| s_reject_offset_nan | exit status | rc | 0 | 1 | fix 1 (3DT-2048/2585): unusable input rejected, nothing written |
| s_reject_offset_nan | exit status | error | None | Error: The X offset in the header is nan; it must be a finite number. | fix 1 (3DT-2048/2585): unusable input rejected, nothing written |
| s_reject_offset_nan | reject_offset_nan.json | (file) | present | absent | fix 1 (3DT-2048/2585): unusable input rejected, nothing written |
| s_reject_offset_nan | reject_offset_nan.laz | (file) | present | absent | fix 1 (3DT-2048/2585): unusable input rejected, nothing written |
| s_reject_offset_nan | reject_offset_nan.log.jsonl | (file) | present | absent | fix 1 (3DT-2048/2585): unusable input rejected, nothing written |
| s_reject_scale_nan | exit status | error | Error: Invalid header: Y scale factors should be factor ten of 0.1 or 0.5 or 0.25 not NaN | Error: The Y scale factor in the header is nan; it must be a positive finite number. | fix 1 (3DT-2048/2585): unusable input rejected, nothing written |
| s_reject_scale_nan | reject_scale_nan.log.jsonl | (file) | present | absent | fix 1 (3DT-2048/2585): unusable input rejected, nothing written |
| s_reject_scale_negative | exit status | error | Error: Invalid header: Z scale factors should be factor ten of 0.1 or 0.5 or 0.25 not -0.001 | Error: The Z scale factor in the header is -0.001; it must be a positive finite number. | fix 1 (3DT-2048/2585): unusable input rejected, nothing written |
| s_reject_scale_negative | reject_scale_negative.log.jsonl | (file) | present | absent | fix 1 (3DT-2048/2585): unusable input rejected, nothing written |
| s_reject_scale_zero | exit status | error | Error: Invalid header: X scale factors should be factor ten of 0.1 or 0.5 or 0.25 not 0 | Error: The X scale factor in the header is 0.0; it must be a positive finite number. | fix 1 (3DT-2048/2585): unusable input rejected, nothing written |
| s_reject_scale_zero | reject_scale_zero.log.jsonl | (file) | present | absent | fix 1 (3DT-2048/2585): unusable input rejected, nothing written |
| s_reject_truncated | exit status | rc | 0 | 1 | fix 1 (3DT-2048/2585): unusable input rejected, nothing written |
| s_reject_truncated | exit status | error | None | Error: The file is truncated: the header announces 20000 points, but the file holds only 9994. | fix 1 (3DT-2048/2585): unusable input rejected, nothing written |
| s_reject_truncated | reject_truncated.json | (file) | present | absent | fix 1 (3DT-2048/2585): unusable input rejected, nothing written |
| s_reject_truncated | reject_truncated.laz | (file) | present | absent | fix 1 (3DT-2048/2585): unusable input rejected, nothing written |
| s_reject_truncated | reject_truncated.log.jsonl | (file) | present | absent | fix 1 (3DT-2048/2585): unusable input rejected, nothing written |
| s_reject_truncated | reject_truncated_convex_hull_wgs84.GeoJSON | (file) | present | absent | fix 1 (3DT-2048/2585): unusable input rejected, nothing written |
| s_reject_version_15 | exit status | rc | 0 | 1 | fix 1 (3DT-2048/2585): unusable input rejected, nothing written |
| s_reject_version_15 | exit status | error | None | Error: LAS version 1.5 is not supported; only LAS 1.0 to 1.4 can be standardized. | fix 1 (3DT-2048/2585): unusable input rejected, nothing written |
| s_reject_version_15 | reject_version_15.json | (file) | present | absent | fix 1 (3DT-2048/2585): unusable input rejected, nothing written |
| s_reject_version_15 | reject_version_15.laz | (file) | present | absent | fix 1 (3DT-2048/2585): unusable input rejected, nothing written |
| s_reject_version_15 | reject_version_15.log.jsonl | (file) | present | absent | fix 1 (3DT-2048/2585): unusable input rejected, nothing written |
| s_reject_version_15 | reject_version_15_convex_hull_wgs84.GeoJSON | (file) | present | absent | fix 1 (3DT-2048/2585): unusable input rejected, nothing written |
| s_reject_zero_points | exit status | error | Error: Cannot write a file with 0 point | Error: The file contains no points. | fix 1 (3DT-2048/2585): unusable input rejected, nothing written |
| s_reject_zero_points | reject_zero_points.log.jsonl | (file) | present | absent | fix 1 (3DT-2048/2585): unusable input rejected, nothing written |
| s_scale_0002 | exit status | rc | 1 | 0 | fix 1: odd but valid scale factors are read (1.2.1 stopped) |
| s_scale_0002 | exit status | error | Error: Invalid header: X scale factors should be factor ten of 0.1 or 0.5 or 0.25 not 0.002 | None | fix 1: odd but valid scale factors are read (1.2.1 stopped) |
| s_scale_0002 | scale_0002.json | (file) | absent | present | fix 1: odd but valid scale factors are read (1.2.1 stopped) |
| s_scale_0002 | scale_0002.laz | (file) | absent | present | fix 1: odd but valid scale factors are read (1.2.1 stopped) |
| s_scale_0002 | scale_0002_convex_hull_wgs84.GeoJSON | (file) | absent | present | fix 1: odd but valid scale factors are read (1.2.1 stopped) |
| s_scale_0002 | scale_0002.log.jsonl | log messages (excluding las_check diagnostics) | [] | [('INFO', 'CRS is valid and transformable and the convex hull was written to convex_hull_wgs84.GeoJSON'), ('INFO', 'File | fix 1: odd but valid scale factors are read (1.2.1 stopped) |
| s_scale_0003_nondecimal | exit status | rc | 1 | 0 | fix 1: odd but valid scale factors are read (1.2.1 stopped) |
| s_scale_0003_nondecimal | exit status | error | Error: Invalid header: X scale factors should be factor ten of 0.1 or 0.5 or 0.25 not 0.0003 | None | fix 1: odd but valid scale factors are read (1.2.1 stopped) |
| s_scale_0003_nondecimal | scale_0003_nondecimal.json | (file) | absent | present | fix 1: odd but valid scale factors are read (1.2.1 stopped) |
| s_scale_0003_nondecimal | scale_0003_nondecimal.laz | (file) | absent | present | fix 1: odd but valid scale factors are read (1.2.1 stopped) |
| s_scale_0003_nondecimal | scale_0003_nondecimal_convex_hull_wgs84.GeoJSON | (file) | absent | present | fix 1: odd but valid scale factors are read (1.2.1 stopped) |
| s_scale_0003_nondecimal | scale_0003_nondecimal.log.jsonl | log messages (excluding las_check diagnostics) | [] | [('INFO', 'CRS is valid and transformable and the convex hull was written to convex_hull_wgs84.GeoJSON'), ('INFO', 'File | fix 1: odd but valid scale factors are read (1.2.1 stopped) |
