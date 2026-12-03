#!/bin/bash
# PAIR-GROW-20261203-001: the third height (height 4) beneath the first grown height-3 layer, one layer per arm, each cut
# at one hour (the gate costs about a second a reading there); the log records every unit as it finishes.
cd "$(dirname "$0")/.."
PY=../../.venv/bin/python
K3=out/h3_h2_P6_r0_pair_s_k0_R20_11_r0_pair_s_k0_R20_21.json
run() { tag=$1; shift; systemd-run --user --scope -q -p MemoryMax=12G -p MemorySwapMax=0 timeout 3600 $PY -B pairgrow.py "$@" > out/log_$tag.txt 2>&1 & }
run h4_k0 4 $K3 0 pair s k0 20 1 61
run h4_none 4 $K3 0 pair s none 20 1 62
wait
