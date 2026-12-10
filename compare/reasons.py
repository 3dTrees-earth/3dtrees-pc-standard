"""Reasons for changed outputs between the faithful 1.2.1 port and 1.3.0.

(case regex, "<file> <key>" regex, reason). First match wins; anything unmatched is a bug.
"""
REASONS = [
    # fix 1: rejects and odd scales
    (r"^s_reject_", r"exit status|\(file\)", "fix 1 (3DT-2048/2585): unusable input rejected, nothing written"),
    (r"^s_(scale_0002|scale_0003_nondecimal|dji_degrees_1e-8)$", r".", "fix 1: odd but valid scale factors are read (1.2.1 stopped)"),
]
# fix 2: CRS reader
NEWCRS = (r"^(r_uls_on_39M_pf1|r_uls_off_52M_pf1|c_br01_uls|s_p1368_las12_wkt_geokeys32767|s_riegl_userdefined_utm17n|"
          r"s_wkt_bit_empty_wkt|s_wsl_pf7_bit_unset_compd|s_userdefined_32767_wrap|s_dji_degrees_1e-8)$")
REASONS += [
    (NEWCRS, r".", "fix 2: CRS found where 1.2.1 found none (WKT with bit unset, empty WKT + GeoKeys, user-defined "
                   "GeoKeys); no 0,0,0 shift, coordinates unchanged, hull written, CRS written to the header"),
    (r".", r"(/crs(/input|/wkt)?|first_crs/(input|wkt)|crs_epsg_values)$",
     "fix 2: CRS read by the 1.3.0 reader; crs fields name the identified EPSG code"),
    (r"^s_(towgs84_wkt|riegl_meter_angle_32630|geokey_2048_only)$", r"vlr LASF_Projection|offset_to_point_data|log messages",
     "fix 2: repaired/found CRS written into the header and logged"),
    (r"^s_(towgs84_wkt|riegl_meter_angle_32630|wsl_pf7_bit_unset_compd|geokey_2048_only)$", r"log messages",
     "fix 2: CRS repairs logged"),
]
REASONS += [
    (r"^s_epsg4326_utm_coords$", r".", "fix 2: no s2 crash for a geographic CRS over projected coordinates; the hull "
                                       "check marks the CRS implausible and the file is processed (fallback)"),
    (r"^s_riegl_meter_angle_32630$", r".", "fix 2: \"Meter\" angle unit repaired to EPSG:32630; the hull is now in "
                                           "the right place and the CRS is written to the header"),
]
# fix 3: plausibility
REASONS += [
    (r"^s_(ocean_32631|p1939_25832_on_local)$", r".",
     "fix 3: CRS fails the plausibility test (at sea / local coordinates outside the area of use) and is treated as "
     "no usable CRS (no hull; 1.2.1 fallback until fix 5)"),
    (r"^m_mikro_invalid_crs$", r"log messages", "fix 3: the engineering CRS \"bad\" is reported as not usable by the plausibility test"),
]
# fix 4: --source-crs
REASONS += [
    (r"^s_srccrs_", r".", "fix 4 (3DT-2611): new --source-crs/--source-crs-origin options (1.2.1 rejects them)"),
]
# fix 5: local CRS instead of the shift + EPSG:4978 (applies before the earlier rules)
LOCAL = (r"^(m_mikro2_no_crs|m_mikro_invalid_crs|m_mikro_no_crs|s_epsg4326_utm_coords|"
         r"s_geokey_2048_only|s_local_nocrs|s_ocean_32631|s_p1939_25832_on_local)$")
REASONS.insert(0, (LOCAL, r"\.(laz|json|jsonl|GeoJSON) ",
                   "fix 5 (3DT-663/1293/1262): no usable CRS (none in the file, or it failed the plausibility test "
                   "of fix 3) -> coordinates kept, LOCAL_CS written; no 0,0,0 shift and no EPSG:4978"))
# fix 6: conversion to UTM
REASONS.insert(0, (r"^s_ecef_nocrs$", r".", "fix 6: Earth-centred coordinates without any CRS stop the run and ask for "
                                             "--source-crs (1.2.1 shifted them to 0,0,0)"))
REASONS += [
    (r"^s_(ecef_4978|etrs89_degrees_4258|feet_2272|geographic_4326)$", r".",
     "fix 6 (3DT-2288/1563): converted to UTM (ECEF/WGS 84 -> 32632, ETRS89 -> 25832, US feet -> NAD83 UTM 18N "
     "26918), 1 mm scale; JSON statistics of X/Y/Z describe the converted coordinates"),
]
# fix 7: LAS 1.4 writer
REASONS += [
    (r".", r"\.laz (header\.|vlr|evlr|point records|points$|\(compare)", "fix 7 (3DT-2840/1972): written as LAS 1.4 (PF 6/7/8), "
     "one WKT record with the WKT bit, GeoKeys/other VLRs dropped, exact scan angles/flags/uint32 extra bytes, "
     "legacy scan angle ranks in 0.006 degree units, GPS bit by content"),
    (r".", r"after_standardization/(dimensions|bbox)|\(keys\)|\(length\)",
     "fix 7: after_standardization statistics now describe the written LAS 1.4 file (PF 6/7/8 columns: "
     "ScanAngle instead of ScanAngleRank, Overlap_flag, ScannerChannel, gpstime; no NIRe)"),
    (r".", r"log messages", "fix 7: writer notes logged (format change, dropped VLRs, clamped returns)"),
    (r"^s_(pf4_utm|pf5_utm|pf9_utm|pf10_utm|eb_remove_eb)$", r".",
     "fix 7: waveform formats are written (packets dropped, recorded); removing an extra-bytes attribute works "
     "(1.2.1 stopped)"),
]
# fix 8: exact statistics
REASONS += [
    (r".", r"/(dimensions|attribute_stats)\[\d+\]/(median|distinct)$|\(keys\)|global_attribute_stats",
     "fix 8 (3DT-2438/1962): exact median/distinct at any point count (1.2.1: null above 1e7), new keys q05, q95, "
     "statistics_method; collection statistics with min/max/median/q05/q95/distinct"),
    (r".", r"crs_epsg_values", "fix 8: crs_epsg_values are integers, null for none (1.2.1: strings when one file had no CRS)"),
]
# fix 9: collection gate
REASONS += [
    (r"^c_", r"/collection/gate|\(keys\)", "fix 9 (3DT-2273/1737): collection gate result added (passed, errors, warnings, tiles far from others)"),
    (r"^c_(micro|std_mixed)$", r"exit status|\(file\)|.", "fix 9: the gate rejects the collection (different CRSs or local and georeferenced tiles mixed) and names the files"),
    (r"^c_", r"homogeneous_crs|concave_hull_crs|multipolygon_|centroid|tiles_any_overlap|tiles_all_disjoint",
     "fix 9: CRS homogeneity by PROJ equality of the 1.3.0 CRSs"),
]
# fix 10: metadata blocks
REASONS += [
    (r".", r"^\S+\.json \(keys\)$|/(tool_version|crs|repairs|conversion|resources|steps)",
     "fix 10: new top-level metadata keys tool_version, crs, repairs, conversion, resources, steps (old keys kept)"),
]
