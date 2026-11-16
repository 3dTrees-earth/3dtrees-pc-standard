# LOCAL_CS downstream compatibility (1.3.0 vs the 1.2.1 EPSG:4978 stand-in)

16 Nov 2026, geos.

## Input

- Package B dataset 1214: `FLM10_ScanPos001-SINGLESCANS-220323_125936.las`, a RIEGL TLS scan with 16.0 M points.
- **1.3.0** run with `--source-crs local --source-crs-origin uploader`, so it is treated as truly local:
  - output LAS 1.4 PF7 with `LOCAL_CS["Local coordinates (metres)"]`;
  - coordinates unchanged (X 508 843 … 509 192, Y 2 782 974 … 2 783 323).
- **1.2.1** (`ghcr.io/3dtrees-earth/3dtrees-pc-standard:1.2.1`), the baseline:
  - shifted to 0,0,0;
  - GeoKey 3072 = 4978 added next to the old user-defined keys;
  - Y wrapped to 3 221 225 … 3 221 574.

## Tools and commands

The production images, run with the default command lines of their galaxytools wrappers, `--cpus 8`, as kg281. The script is `downstream/run_downstream.sh` in the work folder.

| tool (image) | command (wrapper defaults) |
|---|---|
| SmartTile 2.4.2 | `run.py --task tile --tile-length 300 --tile-buffer 20 --tiling-threshold 10000 --subsampling-method center-of-mass --tile-outputs 0.1:laz` |
| Potree 1.2.1 | `run.py --encoding BROTLI --method poisson --chunk-method LASZIP -p potree-vis` |
| Overviews 1.2.0 | `run.py --max-total-points 40000000 --section-width 10 --image-width 1024 --image-height 768 --top-views-deg 180 --cmap viridis --camera-distance 35` |
| Metadata 1.0.0 | `run.py --pointcloud … --metadata-layers gadm,ecoregion --reference-data-dir /reference-data` |
| Sidecar 0.1.0 | Only compares CRSs with `laspy … parse_crs()` equality (base vs enriched, viewer members). Checked that call on the LOCAL_CS output. |

## Results

| tool | LOCAL_CS (1.3.0) | 4978 stand-in (1.2.1) | placement / bounds |
|---|---|---|---|
| SmartTile 2.4.2 | passes. Logs "Detected CRS: LOCAL_CS … (Treating as Planar/Metric)" and twice the warning "Could not create transformer from LOCAL_CS … to EPSG:4326". `tile_bounds_tindex.json` gets `geo_extent` = the metric extent, because no lon/lat is possible. | passes. Warns "geocentric CRS with points far inside the Earth; tiling as local metres". Reads a COMPD_CS with `AUTHORITY["EPSG","4978"]` built from the GeoKeys; `geo_extent` is meaningless (1 505 646 … / 19 995 929). | 1.3.0 tiles stay at the original coordinates; 1.2.1 tiles sit at the shifted, wrapped coordinates (Y + 3 221 225 m). |
| Potree 1.2.1 | passes, no CRS message | passes | bounds 508 843.7 … 509 192.4 / 2 782 974.7 … 2 783 323.4 vs 0 … 348.7 / 3 221 225.5 … 3 221 574.2 (the shift and wrap of 1.2.1) |
| Overviews 1.2.0 | passes, no CRS message, the same 4 images | passes | views of the same cloud; the images do not show coordinates |
| Metadata 1.0.0 | **fails** (exit 1): `pointcloud_centroid_from_header` → `Transformer.from_crs(LOCAL_CS, WGS 84)` → `pyproj.exceptions.ProjError: Error creating Transformer from CRS.` | passes but reports nonsense: centroid 89.997° E, 0° N (the 4978 stand-in read as Earth-centred), no GADM/ecoregion match | – |
| Sidecar 0.1.0 | `parse_crs()` returns the LOCAL_CS ("Local coordinates (metres)"), and it compares equal to itself, so the CRS checks pass | – | – |

## Conclusion

- SmartTile, Potree, Overviews and the Sidecar CRS check accept LOCAL_CS and keep the true local coordinates. 1.2.1 fed them shifted and wrapped coordinates.
- **The Metadata tool 1.0.0 must be fixed before 1.3.0 goes live.** It assumes every CRS can be transformed to WGS 84 and crashes on LOCAL_CS. It should skip the location lookups (GADM, ecoregion) when the CRS is local and report "no location". With 1.2.1 it does not crash, but its location for these files is wrong anyway (90° E, 0° N).
- SmartTile writes the metric extent into `geo_extent` when it cannot transform. That is harmless, but misleading for consumers that expect lon/lat; better leave it empty for local CRSs.
