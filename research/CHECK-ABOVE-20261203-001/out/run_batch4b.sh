#!/bin/bash
# CHECK-ABOVE-20261203-001, batch 4b (replaces batches 4 and 6 for k >= 1, whose bounded check did not read the
# founder; see out/superseded_founder_unread/): the bounded check with k = 1 to 6, births drawn evenly.
cd "$(dirname "$0")/.."
PY=../../.venv/bin/python
run() { tag=$1; shift; systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=0 $PY -B grow.py "$@" > out/log_$tag.txt 2>&1 & }
for k in 1 2 3; do run k${k}any any all k$k 1 u f r 15 41$k; done
for k in 1 2 3; do run k${k}pair pair all k$k 1 u f r 30 40$k; done
for k in 4 5 6; do run k${k}pair pair all k$k 1 u f r 20 40$k; done
wait
