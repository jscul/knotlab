#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/../../.."
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
ulimit -v 2097152

report_dir=research/HOLDER-LAW-20261201-001/referee-R1

run() {
    local stem=$1
    local script=$2
    local prefix=$3
    shift 3
    /usr/bin/time -f "$stem pilot %e s, %M KiB" .venv/bin/python -B "$report_dir/$script.py" "$@" --end "$prefix" >/dev/null
    /usr/bin/time -f "$stem %e s, %M KiB" .venv/bin/python -B "$report_dir/$script.py" "$@" >"$report_dir/$stem.json"
}

run rival_controls rival_check 1 controls
run rival_contrasts rival_check 1 contrasts
run rival_met_prefix rival_check 200 sweep --treatment CANCEL-WAIT --cap 12
run rival_floor1 rival_check 200 sweep --treatment CANCEL-WAIT --ration FLOOR1 --cap 13
run rival_offshoot rival_check 200 sweep --treatment CANCEL-OFFSHOOT --cap 13
run rival_newest rival_check 200 sweep --treatment CANCEL-OFFSHOOT --choice NEWEST --cap 14
run rival_no_offshoot rival_check 200 sweep --treatment CANCEL-WAIT --no-offshoot --cap 14
run rival_replay_met rival_replay_check 200 MET
run rival_replay_q rival_replay_check 200 Q
run rival_canonical rival_replay_check 1 canonical
