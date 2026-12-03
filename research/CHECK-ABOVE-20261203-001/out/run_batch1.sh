#!/bin/bash
# CHECK-ABOVE-20261203-001, batch 1: growth checked one layer up, the main design and one change of each scaffold.
cd "$(dirname "$0")/.."
PY=../../.venv/bin/python
run() { tag=$1; shift; systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=0 $PY -B grow.py "$@" > out/log_$tag.txt 2>&1 & }
run main   pair all  gate 1 u   f r 30 101
run one    one  all  gate 1 u   f r 15 102
run any    any  all  gate 1 u   f r 15 103
run heldp  pair held gate 1 u   f r 15 104
run nogate pair all  none 1 u   f r 15 105
run cad2   pair all  gate 2 u   f r 15 106
run q01    pair all  gate 1 0.1 f r 15 107
run q05    pair all  gate 1 0.5 f r 15 108
run frand  pair all  gate 1 u   r r 15 109
wait
