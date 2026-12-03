#!/bin/bash
# CHECK-ABOVE-20261203-001, batch 7: second choices for the bounded check at k = 0 with births on any knot: two births
# per reading, and a founder drawn per run.
cd "$(dirname "$0")/.."
PY=../../.venv/bin/python
run() { tag=$1; shift; systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=0 $PY -B grow.py "$@" > out/log_$tag.txt 2>&1 & }
run k0any_c2 any all k0 2 u f r 15 421
run k0any_fr any all k0 1 u r r 15 422
wait
