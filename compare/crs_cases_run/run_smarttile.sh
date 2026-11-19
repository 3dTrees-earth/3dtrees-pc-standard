#!/usr/bin/env bash
# SmartTile 2.4.3 as released on one 1.3.0 output: tile (1 cm COPC + 10 cm LAZ) and full-res merged COPC with
# OriginalPointIndex; same commands as janusch/run_smarttile.sh. Usage: run_smarttile.sh CASE
[[ "$(id -u)" == 0 ]] && { echo "refusing root"; exit 1; }
B=/mnt/ssds/kg281/runs/2026-11-19_std130_crs-cases; k=$1; IMG=ghcr.io/3dtrees-earth/3dtrees_smart_tile:2.4.3
IN=$(ls $B/v130/$k/*.laz | grep -v convex | head -1); OUT=$B/smarttile/$k; rm -rf $OUT; mkdir -p $OUT/in $OUT/merged_in
cp $IN $OUT/in/case.laz; cp $IN $OUT/merged_in/case.laz
docker run --rm --name kg281-st243-t-$k --label owner=kg281 --label created-by=claude-std130-crs-cases --user "$(id -u):$(id -g)" --cpus 4 --memory 16g --network none -v $OUT:/w -w /w $IMG \
  python -u /src/run.py --task tile --workers 4 --collection-dir tile_coll --input-dir in --output-dir tile_out --tile-length 300 --tile-buffer 20 --subsampling-method center-of-mass --tile-outputs '0.01:copc.laz,0.1:laz' > $OUT/tile.log 2>&1
echo "exit=$?" >> $OUT/tile.log
docker run --rm --name kg281-st243-m-$k --label owner=kg281 --label created-by=claude-std130-crs-cases --user "$(id -u):$(id -g)" --cpus 4 --memory 16g --network none -v $OUT:/w -w /w $IMG \
  python -u /src/run.py --task create_merged_file --workers 4 --collection-dir merged_coll --original-with-predictions-dir merged_in --output-dir merged_out --merged-resolutions full --original-point-index --merged-output-formats copc.laz > $OUT/merged.log 2>&1
echo "exit=$?" >> $OUT/merged.log
rm -rf $OUT/in $OUT/merged_in $OUT/tile_out $OUT/merged_out
echo "$k $(tail -n1 $OUT/tile.log) $(tail -n1 $OUT/merged.log)"
