#!/usr/bin/env bash
set -euo pipefail
hard_limit=$(ulimit -H -v)
if [[ "$hard_limit" == unlimited || "$hard_limit" -ge 3145728 ]]; then
    ulimit -S -v 3145728
fi
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
root=$(git rev-parse --show-toplevel)
cd "$root"
d=research/OUTSIDE-TAKE-20261201-001/referee-R1
run() { .venv/bin/python -B "$d/$1.py" "${@:2}"; }
run upper_patterns --parts 6 --small 5 --output "$d/upper_patterns_pilot.json"
run upper_patterns --output "$d/upper_patterns.json"
run upper_controls --controls six --archived 1 --output "$d/upper_controls_pilot.json"
run upper_controls --output "$d/upper_controls.json"
run upper_cross --control --output "$d/upper_cross_pilot.json"
run upper_cross --output "$d/upper_cross.json"
run upper_grown --min-pool 27 --limit 4 --output "$d/upper_grown_pilot.json"
run upper_grown --limit 180 --output "$d/upper_grown_ordinary_pilot.json"
run upper_grown --output "$d/upper_grown.json" --details "$d/upper_grown_details.jsonl.gz"
run upper_packing --start 1312 --round 6 --limit 1 --output "$d/upper_packing_pilot.json"
run upper_packing --output "$d/upper_packing.json"
run upper_sample --limit 20 --output "$d/upper_sample_pilot.json"
run upper_sample --output "$d/upper_sample.json"
run upper_complete --start 1312 --round 6 --limit 1 --prefix 100000 --output "$d/upper_complete_pilot.json"
run upper_complete --control --output "$d/upper_complete_controls.json"
run upper_complete --output "$d/upper_complete.json"
