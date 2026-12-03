#!/bin/bash
# CHECK-ABOVE-20261203-001, batch 2: crossing knots first (q = 0: a knot off the crossings only when no knot on a
# crossing's blocks is legal), under the three birth rules.
cd "$(dirname "$0")/.."
PY=../../.venv/bin/python
run() { tag=$1; shift; systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=0 $PY -B grow.py "$@" > out/log_$tag.txt 2>&1 & }
run q0pair pair all gate 1 0 f r 15 201
run q0one  one  all gate 1 0 f r 15 202
run q0any  any  all gate 1 0 f r 15 203
wait
