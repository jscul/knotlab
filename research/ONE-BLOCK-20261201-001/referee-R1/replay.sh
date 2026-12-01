#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
ref=research/ONE-BLOCK-20261201-001/referee-R1
py=.venv/bin/python
export OMP_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1
export PYTHONDONTWRITEBYTECODE=1
ulimit -v 4194304

# The stage runner can resume an interrupted replay from its per-case records.
run="$ref/recount_replay"
"$py" -B "$ref/panel.py" --pilot
"$py" -B "$ref/panel.py"
"$py" -B "$ref/history.py" --pilot
"$py" -B "$ref/history.py"
c++ -std=c++20 -O3 -march=native -DNDEBUG -fPIC -shared "$ref/recount_decisions.cpp" -o "$ref/recount_decisions.so"
"$py" -B "$ref/recount.py" "$ref/recount_pilot_indexed.jsonl.gz" \
    --pick MN:0:7 --pick MN:0:12 --pick MN:1565:12 --pick MN:1598:8 \
    --pick MN:2669:12 --pick MC-HOLD:1297:6 --pick MC-HOLD:1297:12
if [[ ! -e "$run/job.json" ]]; then
    "$py" -B scripts/longrun.py launch "$ref/recount_job.py" --out "$run" \
        --unit one-block-recount-replay --workers 2 --case-timeout 180 \
        --case-mem 1536M --mem-max 4G --max-cases-per-worker 80 \
        --retry timeout,memory,crashed --prepare-only
fi
"$py" -B scripts/longrun.py run --out "$run" --foreground --limit 20
"$py" -B scripts/longrun.py run --out "$run" --foreground
"$py" -B "$ref/recount_compare.py" --run "$run/results.jsonl"
"$py" -B "$ref/recount.py" "$ref/recount_controls.json" --controls --with-four
"$py" -B "$ref/recount_validate.py"
"$py" -B "$ref/release_pair.py" --pilot
"$py" -B "$ref/release_pair.py"
bash "$ref/anatomy_replay.sh"
bash "$ref/crossing_replay.sh"
bash "$ref/pattern_replay.sh"
bash "$ref/actual_replay.sh"
"$py" -B "$ref/births.py" --pilot
"$py" -B "$ref/births.py"
"$py" -B "$ref/whole_stages.py" --full-inventory --pilot
"$py" -B "$ref/whole_stages.py" --full-inventory
"$py" -B "$ref/fillers.py" --limit 1 "$ref/fillers_pilot.json"
"$py" -B "$ref/fillers.py" "$ref/fillers_stage.json"
"$py" -B "$ref/fillers.py" --control "$ref/fillers_control.json"
"$py" -B "$ref/fillers.py" --start 1565 --limit 1 "$ref/fillers_wide_pilot.json"
"$py" -B "$ref/fillers.py" --start 1991 --limit 1 "$ref/fillers_middle_pilot.json"
"$py" -B "$ref/fillers.py" --all-first --limit 1 "$ref/fillers_first.json"
