#!/usr/bin/env bash
# 1.2.1 image on every case (single_file). 2 jobs x 3 CPUs.
[[ "$(id -u)" == 0 ]] && { echo "refusing root"; exit 1; }
B=/mnt/ssds/kg281/runs/2026-11-19_std130_crs-cases; J=/mnt/ssds/kg281/runs/2026-11-17_smarttile_2.4.3/janusch/raw
p(){ k=$1; O=$B/v121/$k; rm -rf $O; mkdir -p $O
  docker run --rm --name kg281-std121-$k --label owner=kg281 --label created-by=claude-std130-crs-cases --user "$(id -u):$(id -g)" \
    --cpus 3 --memory 12g --network none -v $B/in:/in:ro -v $J:$J:ro -v $O:/out ghcr.io/3dtrees-earth/3dtrees-pc-standard:1.2.1 \
    Rscript /src/run.R --method single_file --dataset-path /in/$k.las --output-dir /out > $O/stdout.txt 2>&1; echo "$k rc=$?"; }
export -f p; export B J
{ [ $# -gt 0 ] && printf "%s\n" "$@" || ls $B/in | sed "s/\.las$//"; } | xargs -P 2 -I{} bash -c 'p {}'
