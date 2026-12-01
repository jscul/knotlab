#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
d=research/HOLDER-LAW-20261201-001/referee-R1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 TMPDIR="$PWD/$d"
ulimit -v 2097152
py=.venv/bin/python
run() { "$py" -B "$d/$1.py" "${@:2}"; }
timed() { /usr/bin/time -f '%e seconds, %M KiB' "$py" -B "$d/$1.py" "${@:2}"; }

timed growth_replay --limit 12 >/dev/null
run growth_replay --output "$d/growth_counts.json"
timed growth_memory --limit 8 >/dev/null
run growth_memory --output "$d/growth_memory_counts.json"
for check in serial_comparison record_audit census_baseline opportunity projection_audit; do
    timed "$check" --pilot >/dev/null
    run "$check"
done
timed strict_crosscheck --limit 4 >/dev/null
run strict_crosscheck --output "$d/strict_crosscheck.json"
timed strict_recount --limit 20 >/dev/null
run strict_recount --controls --output "$d/strict_controls.json"
run strict_recount --output "$d/strict_counts.json"
timed strict_large --start 133 --round 4 >/dev/null
run strict_large --output "$d/strict_large.json"
timed strict_large --min-size 23 --prefix 12 --summary >/dev/null
run strict_large --min-size 23 --summary --output "$d/strict_large_above_cap.json"
timed strict_opportunities --limit 12 >/dev/null
run strict_opportunities --controls --output "$d/strict_opportunity_controls.json"
run strict_opportunities --output "$d/strict_opportunities.json"
timed fresh_check --pilot >/dev/null
run fresh_check >"$d/fresh_counts.json"
timed fresh_two --count 100 >/dev/null
run fresh_two --count 150000 >"$d/fresh_two_counts.json"
bash "$d/rival_replay.sh"
