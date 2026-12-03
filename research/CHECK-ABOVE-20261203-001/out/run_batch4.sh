#!/bin/bash
# CHECK-ABOVE-20261203-001, batch 4: the check read with bounded lifts (a state counts as realised only by a lower
# state with at most k blocks not constant), births drawn evenly over the legal ones, no steering by kind.
cd "$(dirname "$0")/.."
PY=../../.venv/bin/python
run() { tag=$1; shift; systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=0 $PY -B grow.py "$@" > out/log_$tag.txt 2>&1 & }
for k in 0 1 2 3; do
  run k${k}pair pair all k$k 1 u f r 15 40$k
  run k${k}any  any  all k$k 1 u f r 15 41$k
done
wait
