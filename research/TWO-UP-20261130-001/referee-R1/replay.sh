#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
referee_dir=$PWD
py="$referee_dir/../../../.venv/bin/python"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$referee_dir/../../../tools"
ulimit -v 4194304
# Keep the compiler's temporary files and this invocation's executable local.
scratch=$(mktemp -d "$referee_dir/.replay.XXXXXXXX")
trap 'rm -rf -- "$scratch"' EXIT
export TMPDIR="$scratch"
engine="$scratch/recount_engine"

run() { "$py" -B "$@"; }
c++ -std=c++20 -O3 -Wall -Wextra -pedantic-errors recount.cpp -o "$engine"
run recount.py 8 10 11 --engine "$engine" --anchors 32 --out recount_pilot.json
run recount.py 8 9 10 11 --engine "$engine" --emit-bonds . --out recount.json
run recount.py 12 --engine "$engine" --stress12 --anchors 32 --out recount_stress12_pilot.json
run recount.py 12 --engine "$engine" --stress12 --out recount_stress12.json

run controls.py --pilot >/dev/null
run controls.py --output controls.json >/dev/null
run upper_readings.py --locality --pilot
run upper_readings.py --locality
for check in semantic_pairs overlap nonalternating upper_obstructions; do
    run "$check.py" --pilot
    run "$check.py"
done
run witness9.py --pilot
run witness9.py

run alternative_majority.py --knots 3 --out alternative_majority_pilot.json
run alternative_majority.py --knots 4 --out alternative_majority_four.json
run alternative_majority.py --classify-unsigned --out alternative_majority_unsigned.json
run alternative_signed.py --knots 2 --out alternative_signed_pilot.json
run alternative_signed.py --knots 3 --out alternative_signed_three.json
run alternative_iterate.py --knots 3 --pairs 8 --out alternative_iterate_pilot.json
fixed=(--knots 3 --seed 41953 --fixed-sign --exact-middle --distinct-supports)
run alternative_iterate.py "${fixed[@]}" --pairs 12 --out alternative_fixed_pilot.json
run alternative_iterate.py "${fixed[@]}" --pairs 1000 --out alternative_fixed.json
run alternative_replay.py --knots 3 --out alternative_replay_pilot.json
run alternative_replay.py --knots 8 9 10 11 --out alternative_replay.json
run certificate.py --pilot
run certificate.py

run alt_second.py --limit-masks 120 --limit-pairs 7140 --output alt_second_pilot.json
run alt_second.py --output alt_second.json
run alt_second_verify.py --through 8 --output alt_second_verify_pilot.json
run alt_second_verify.py --through 11 --output alt_second_verified.json
run record_audit.py --pilot
run record_audit.py
