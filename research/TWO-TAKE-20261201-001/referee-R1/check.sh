#!/usr/bin/env bash
set -euo pipefail

here=$(cd -- "$(dirname -- "$0")" && pwd)
root=$(cd -- "$here/../../.." && pwd)
py="$root/.venv/bin/python"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
ulimit -v 1900000
cd -- "$here"

# Each driver processes its timed prefix with the same interpreter and limits.
# Keep the last complete count file available while its replacement runs.
scratch=$(mktemp "$here/.rerun.XXXXXXXX")
trap 'rm -f -- "$scratch"' EXIT
for check in engine_cases control_coverage replay_check plan_space target_check; do
    case "$check" in
        control_coverage) pilot=(--limit 8) ;;
        replay_check) pilot=(--limit 1) ;;
        *) pilot=(--pilot) ;;
    esac
    time "$py" -B "$check.py" "${pilot[@]}" > /dev/null
    if [[ "$check" == target_check ]]; then
        time "$py" -B "$check.py" --out "$scratch"
    else
        time "$py" -B "$check.py" > "$scratch"
    fi
    "$py" -B - "$check" "$scratch" <<'PY'
import json
import sys

with open(sys.argv[2]) as result_file:
    result = json.load(result_file)
if sys.argv[1] == "target_check":
    assert result["tested_cells"] == 304 and result["untested_cells"] == 0
    assert not result["unresolved_cells"] and not result["status_discrepancies"]
if sys.argv[1] == "plan_space":
    targets = result["targets"]
    assert len(targets) == 19 and all(t["remaining"] == "unsat" for t in targets.values())
    counts = [group for t in targets.values() for group in t.get("suppliers_by_chronology", [])]
    assert len(counts) == 4
    assert all(g["fixed_rounds_search"] == {"supplier_assignments": 64, "remaining": "unsat"}
               and g["supplier_assignments"] == 64 for g in counts)
PY
    mv -- "$scratch" "$check.json"
done

# These two checks time their own prefixes and write their count tables.
"$py" -B record_check.py
"$py" -B census_starts.py
