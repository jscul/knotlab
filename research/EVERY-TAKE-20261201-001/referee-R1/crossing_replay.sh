#!/usr/bin/env bash
set -eu
here=$(cd "$(dirname "$0")" && pwd)
cd "$here/../../.."
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
ulimit -v 2097152
python=.venv/bin/python
if [ "$#" -eq 0 ]; then
    set -- "$here/recount_sign.jsonl.gz"
fi
"$python" -B "$here/crossing_controls.py" --pilot --output "$here/crossing_control_pilot.json"
"$python" -B "$here/crossing_controls.py" --output "$here/crossing_control_counts.json"
"$python" -B "$here/crossing_run.py" "$@" --limit 1 --select stored --output "$here/crossing_pilot.json"
"$python" -B "$here/crossing_run.py" "$@" --select stored --output "$here/crossing_stored_counts.json" --details "$here/crossing_stored_stages.jsonl.gz"
"$python" -B "$here/crossing_run.py" "$@" --output "$here/crossing_counts.json" --details "$here/crossing_stage_counts.jsonl.gz"
"$python" -B "$here/crossing_inputs.py" "$@" --output "$here/crossing_stored_inventory.jsonl.gz"
"$python" -B "$here/crossing_witness.py" "$here/crossing_stored_inventory.jsonl.gz" "$here/crossing_stored_stages.jsonl.gz" --output "$here/crossing_witness.json"
"$python" -B "$here/top_joint.py" "$here/crossing_stored_inventory.jsonl.gz" --output "$here/top_joint_counts.json"
