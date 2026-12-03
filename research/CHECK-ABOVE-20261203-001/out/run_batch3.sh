#!/bin/bash
# CHECK-ABOVE-20261203-001, batch 3: larger samples of the main design and of crossing knots first, and the control
# with no check from above.
cd "$(dirname "$0")/.."
PY=../../.venv/bin/python
run() { tag=$1; shift; systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=0 $PY -B grow.py "$@" > out/log_$tag.txt 2>&1 & }
for s in 111 112 113 114; do run main_$s pair all gate 1 u f r 20 $s; done
for s in 211 212 213 214; do run q0pair_$s pair all gate 1 0 f r 15 $s; done
for s in 221 222; do run q0one_$s one all gate 1 0 f r 15 $s; done
for s in 231 232; do run q0any_$s any all gate 1 0 f r 15 $s; done
for s in 241 242; do run ctlq0_$s pair all gateonly 1 0 f r 15 $s; done
run ctlu_243 pair all gateonly 1 u f r 15 243
wait
