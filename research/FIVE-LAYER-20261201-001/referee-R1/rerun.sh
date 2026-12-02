#!/usr/bin/env bash
# Run from the repository root or from the review directory.
set -euo pipefail
cd -- "$(dirname -- "$0")"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
ulimit -v 2097152
py=../../../.venv/bin/python
mode=${1:-all}
case "$mode" in counts|growth|all) ;; *) exit 2 ;; esac

if [[ $mode != growth ]]; then
    export TMPDIR="$PWD"
    "$py" -B record_check.py --pilot
    "$py" -B record_check.py
    "$py" -B verify_covers.py --pilot
    "$py" -B verify_covers.py
    "$py" -B stage_check.py --limit 20
    "$py" -B stage_check.py --write
    c++ -std=c++20 -O3 enumerate.cpp -o enumerate-bin
    "$py" -B enumerate_replay.py --search --prefix 1
    "$py" -B enumerate_replay.py --search --prefix 4
    "$py" -B enumerate_replay.py --search
    "$py" -B enumerate_replay.py --analysis-prefix 1000
    "$py" -B enumerate_replay.py
    "$py" -B seed_orders.py --archive --limit 64
    "$py" -B seed_orders.py --output seed_counts.json
    "$py" -B orbit_count.py --limit 1000 --output orbit_pilot.json --representatives orbit_pilot_reps.json
    "$py" -B orbit_audit.py --limit 1000 --expected orbit_pilot.json --output orbit_audit_pilot.json
    "$py" -B orbit_count.py --output orbit_counts.json --representatives orbit_survivor_reps.json
    "$py" -B orbit_audit.py --expected orbit_counts.json --output orbit_audit.json
    rm -f -- enumerate-bin enumerate_pilot_01_rows.bin enumerate_pilot_04_rows.bin \
        enumerate_pilot_01_stats.json enumerate_pilot_04_stats.json enumerate_stats.json \
        enumerate_rows.bin orbit_pilot.json orbit_pilot_reps.json orbit_audit_pilot.json
fi

if [[ $mode != counts ]]; then
    export TMPDIR="$PWD"
    profiles=(registered later_dealing later_dealing_same_age two_takes without_parent_exclusions)
    check=("$py" -B growth_check.py --representatives orbit_survivor_reps.json --profiles "${profiles[@]}")
    "${check[@]}" --limit 5 --rep-limit 12
    "${check[@]}" --output growth_counts.json
fi
