#!/usr/bin/env bash
# R2 through 1.2.1, all cases through 1.3.0, then SmartTile 2.4.3 on every 1.3.0 output (2 jobs x 4 CPUs).
B=/mnt/ssds/kg281/runs/2026-11-19_std130_crs-cases
bash $B/run121.sh R2
bash $B/run130.sh
ls $B/in | sed 's/\.las$//' | xargs -P 2 -I{} bash $B/run_smarttile.sh {}
echo ALLDONE
