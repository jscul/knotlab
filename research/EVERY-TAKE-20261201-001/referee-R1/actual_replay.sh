#!/usr/bin/env bash
set -eu

review=research/EVERY-TAKE-20261201-001/referee-R1
inventory=${1:?provide the stored-stage lower inventory}
py=.venv/bin/python
ulimit -v 2097152
ulimit -c 0
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1

"$py" -B "$review/actual_states.py" "$review/actual_raw_small_pilot.json" \
    --raw-only --bank-trials 20 --proposals 32 --conflicts 4096 \
    --case ROUTES,2066,4,6 --case DEV,1248,128,12 --case DEV,1674,108,12
"$py" -B "$review/actual_states.py" "$review/actual_raw_counts.json" \
    --raw-only --bank-trials 20 --proposals 32 --conflicts 4096

"$py" -B "$review/actual_states.py" "$review/actual_rosters_final_pilot.json" \
    --controls --regroup-all --inventory "$inventory" \
    --case DEV,1598,84,12 --case DEV,1248,128,12 --case DEV,1674,152,12
"$py" -B "$review/actual_states.py" "$review/actual_counts.json" \
    --controls --regroup-all --inventory "$inventory"

"$py" -B "$review/actual_anchor.py" "$review/actual_anchor_pilot.json" --inventory "$inventory" \
    --case ROUTES,2066,4,6 --case DEV,1248,128,12 --case DEV,1674,152,12
"$py" -B "$review/actual_anchor.py" "$review/actual_anchor_all.json" --inventory "$inventory"
"$py" -B "$review/actual_anchor.py" "$review/actual_anchor_filler_pilot.json" --inventory "$inventory" \
    --case ROUTES,2066,4,6 --pair-limit 64
"$py" -B "$review/actual_anchor.py" "$review/actual_anchor_routes.json" --inventory "$inventory" \
    --case ROUTES,2066,4,6 --case ROUTES,2066,4,8 --case ROUTES,2066,4,10 --case ROUTES,2066,4,12 --pair-limit 64

"$py" -B "$review/actual_verify.py" "$inventory" "$review/actual_anchor_filler_pilot.json" \
    "$review/actual_verify_pilot.json"
"$py" -B "$review/actual_verify.py" "$inventory" "$review/actual_anchor_routes.json" \
    "$review/actual_verify_counts.json"

PYTHONPATH=tools "$py" -B -m knotlab check --cnf 'a b c; ~a ~b ~c' --loops a b --contact c --json \
    > "$review/actual_control_knot.json"
