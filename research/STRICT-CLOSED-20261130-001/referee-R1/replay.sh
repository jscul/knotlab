#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/../../.."
ref=research/STRICT-CLOSED-20261130-001/referee-R1
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export PYTHONPATH="$PWD/tools"
ulimit -v 2200000

# Each check runs in one process. Time its smaller case with the same settings first.
for study in six_recount six_canonical cover_check cover_crosscheck last_round laws_free laws_uniform laws_extension census_birth closure_local
do
    time .venv/bin/python -B "$ref/$study.py" --pilot
    time .venv/bin/python -B "$ref/$study.py"
done
time .venv/bin/python -B "$ref/growth_recount.py" --pilot --output "$ref/growth_pilot.json"
time .venv/bin/python -B "$ref/growth_recount.py" --output "$ref/growth_recount.json"
time .venv/bin/python -B "$ref/growth_verify.py" --pilot --output "$ref/growth_verify_pilot.json"
time .venv/bin/python -B "$ref/growth_verify.py" --output "$ref/growth_verify.json"
time .venv/bin/python -B "$ref/merge_check.py" --pilot > "$ref/merge_pilot.json"
time .venv/bin/python -B "$ref/merge_check.py" > "$ref/merge_counts.json"
time .venv/bin/python -B "$ref/record_check.py" --pilot
time .venv/bin/python -B "$ref/record_check.py"
