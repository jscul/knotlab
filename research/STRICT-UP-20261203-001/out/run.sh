#!/bin/bash
# STRICT-UP-20261203-001: height 3 grown pair by pair beneath layers above of different kinds (each job cut at one hour).
cd "$(dirname "$0")/.."
PY=../../.venv/bin/python
run() { tag=$1; shift; systemd-run --user --scope -q -p MemoryMax=6G -p MemorySwapMax=0 -E OMP_NUM_THREADS=1 timeout 3600 $PY -B strictup.py "$@" > out/log_$tag.txt 2>&1 & }
run p6_k0_a plain:P6 k0 4 1; run p6_k0_b plain:P6 k0 4 2; run p6_none_a plain:P6 none 2 3; run p6_none_b plain:P6 none 2 4
run s6_k0 plain:S6 k0 4 5; run s6_none plain:S6 none 2 6
run f5_k0 plain:F5 k0 4 7; run f5_none plain:F5 none 2 8
run c7_k0 plain:C7 k0 2 9
run l27_k0 least27 k0 4 10; run l27_none least27 none 2 11
wait
