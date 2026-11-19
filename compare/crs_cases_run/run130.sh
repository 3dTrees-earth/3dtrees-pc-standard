#!/usr/bin/env bash
# 1.3.0 (std-1.3.0 working tree) on every case. Usage: run130.sh OUTSUBDIR
B=/mnt/ssds/kg281/runs/2026-11-19_std130_crs-cases; O=$B/${1:-v130}
p(){ k=$1; rm -rf $O/$k; mkdir -p $O/$k; GALAXY_SLOTS=2 GALAXY_MEMORY_MB=4000 PYTHONPATH=/mnt/ssds/kg281/std130-port/repo \
  /mnt/ssds/kg281/std130-port/.venv/bin/python -m pc_standard --dataset-path $B/in/$k.las --output-dir $O/$k > $O/$k/stdout.txt 2>&1; echo "$k rc=$?"; }
export -f p; export B O
ls $B/in | sed 's/\.las$//' | xargs -P 5 -I{} bash -c 'p {}'
