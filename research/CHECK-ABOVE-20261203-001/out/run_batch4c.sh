#!/bin/bash
# CHECK-ABOVE-20261203-001, batch 4c (replaces 4b for k >= 1: there a birth passing the bounded check and refused by
# the gate still struck its lifts; see out/superseded_lifts_struck_on_refusal/): the bounded check with k = 1 to 4.
cd "$(dirname "$0")/.."
PY=../../.venv/bin/python
run() { tag=$1; shift; systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=0 $PY -B grow.py "$@" > out/log_$tag.txt 2>&1 & }
for k in 1 2 3; do run k${k}any any all k$k 1 u f r 15 41$k; done
for k in 1 2 3; do run k${k}pair pair all k$k 1 u f r 30 40$k; done
run k4pair pair all k4 1 u f r 20 404
wait
