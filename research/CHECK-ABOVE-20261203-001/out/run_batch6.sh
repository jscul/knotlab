#!/bin/bash
# CHECK-ABOVE-20261203-001, batch 6: the bounded check from k = 1 to 6 under held-pair births drawn evenly (more runs).
cd "$(dirname "$0")/.."
PY=../../.venv/bin/python
run() { tag=$1; shift; systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=0 $PY -B grow.py "$@" > out/log_$tag.txt 2>&1 & }
for k in 1 2 3 4 5 6; do run k${k}pair_b pair all k$k 1 u f r 30 50$k; done
wait
