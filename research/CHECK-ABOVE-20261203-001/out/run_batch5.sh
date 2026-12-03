#!/bin/bash
# CHECK-ABOVE-20261203-001, batch 5: the second height beneath finished height-2 layers, births on any knot drawn evenly
# over the legal ones, the check at k = 0 (every state of the layer above keeps its lift with every block constant).
cd "$(dirname "$0")/.."
PY=../../.venv/bin/python
run() { tag=$1; shift; systemd-run --user --scope -q -p MemoryMax=6G -p MemorySwapMax=0 $PY -B height3.py "$@" > out/log_$tag.txt 2>&1 & }
run h3_l27_a  out/k2_supplied.json 2 any k0 8 52
run h3_l27_b  out/k2_supplied.json 2 any k0 8 53
run h3_plain_a out/k2_supplied.json 0 any k0 8 54
run h3_plain_b out/k2_supplied.json 0 any k0 8 55
run h3_g7  out/grow_any_all_gate_c1_q0_f_r_203.json 7 any k0 8 56
run h3_g11 out/grow_any_all_gate_c1_q0_f_r_203.json 11 any k0 8 57
wait
