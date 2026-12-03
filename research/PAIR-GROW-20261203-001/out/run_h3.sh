#!/bin/bash
# PAIR-GROW-20261203-001: the second height (height 3) grown unit by unit beneath grown height-2 layers.
cd "$(dirname "$0")/.."
PY=../../.venv/bin/python
run() { tag=$1; shift; systemd-run --user --scope -q -p MemoryMax=6G -p MemorySwapMax=0 $PY -B pairgrow.py "$@" > out/log_$tag.txt 2>&1 & }
K0=out/h2_P6_r0_pair_s_k0_R20_11.json; FULL=out/h2_P6_r0_pair_s_full_R20_13.json
for r in 0 1 2; do run h3_k0_r$r 3 $K0 $r pair s k0 20 2 3$r; run h3_none_r$r 3 $K0 $r pair s none 20 2 4$r; done
run h3_full_r0 3 $K0 0 pair s full 20 2 50
run h3_cross_r0 3 $K0 0 cross s k0 20 2 51
run h3_k0_fullK2_r0 3 $FULL 0 pair s k0 20 2 52
wait
