#!/usr/bin/env bash
set -eu
here=$(cd "$(dirname "$0")" && pwd)
cd "$here/../../.."
export OMP_NUM_THREADS=1
ulimit -v 2097152
python=.venv/bin/python
localdir=research/ONE-BLOCK-20261201-001/referee-R1

"$python" -B "$here/crossing_patterns.py" "$here/crossing_patterns_pilot.json" --laws 12 --through 6
"$python" -B "$here/crossing_patterns.py" "$here/crossing_patterns.json"
control_args=(--case six --case G5 --case "two G5 sharing a block" --case four)
"$python" -B "$here/crossing_controls.py" "$here/recount_controls.json" "$here/crossing_controls_pilot.json" "${control_args[@]}" --seed-sample 12
"$python" -B "$here/crossing_controls.py" "$here/recount_controls.json" "$here/crossing_four_pilot.json" --case four --seed-sample 384
"$python" -B "$here/crossing_controls.py" "$here/recount_controls.json" "$here/crossing_controls.json" "${control_args[@]}"
"$python" -B "$here/crossing_sets.py" archived "$here/crossing_archived_pilot.json" --pick MN,1598,8 --pick MC-HOLD,1297,12 --pick MN,2639,12
"$python" -B "$here/crossing_sets.py" archived "$here/crossing_archive.json"
"$python" -B "$here/crossing_sets.py" "$localdir/recount_wide.jsonl.gz" "$here/crossing_wide_pilot.json" --pick MN,1565,12
"$python" -B "$here/crossing_sets.py" "$localdir/recount_wide.jsonl.gz" "$here/crossing_wide.json" --wide
"$python" -B "$here/crossing_sets.py" "$localdir/recount_pilot_indexed.jsonl.gz" "$here/crossing_fresh_pilot.json"
"$python" -B "$here/crossing_sets.py" "$localdir/recount_triples.jsonl.gz" "$here/crossing_counts.json" --expect-all --compare-archive "$here/crossing_archive.json"
"$python" -B "$here/crossing_completion.py" "$here/crossing_completion_pilot.json" --inventory "$here/recount_pilot_indexed.jsonl.gz" --pick MN,1565,12 --pick MN,1598,8 --pick MC-HOLD,1297,12
"$python" -B "$here/crossing_completion.py" "$here/crossing_completion.json"
"$python" -B "$here/crossing_completion.py" "$here/crossing_completion.json" --verify-only
