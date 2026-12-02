#!/usr/bin/env bash
# Run from any directory. Study inputs are read-only; outputs are local to this referee record.
set -euo pipefail
cd "$(dirname "$0")"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
ulimit -v 3145728
py=(../../../.venv/bin/python -B)
run() { "${py[@]}" "$@"; }

if [[ ${1:-} == math ]]; then
    run proof_checks.py --pilot >/dev/null
    run proof_checks.py >proof_checks.json
    run growth_audit.py --pilot >/dev/null
    run growth_audit.py
    run robust_audit.py pairs --pair-limit 160 >/dev/null
    run robust_audit.py pairs >robust_audit_pairs.json
    run robust_audit.py lemmas --small >/dev/null
    run robust_audit.py lemmas >robust_audit_lemmas.json
    for mode in core h5-3 h5-4; do
        run robust_audit.py "$mode" --query-limit 5 >/dev/null
        case $mode in
            core) file=robust_audit_core.json ;;
            h5-3) file=robust_audit_height5_3.json ;;
            h5-4) file=robust_audit_height5_4.json ;;
        esac
        run robust_audit.py "$mode" >"$file"
    done
    run reading_audit.py controls --case T7:2
    run reading_audit.py controls --output reading_audit_controls.json
    run reading_audit.py growth --case T7:3 --prefix-limit 20
    run reading_audit.py growth --output reading_audit_growth.json
    run reading_audit.py born --history reach_h3_take_knot_bfs_0.json --prefix-limit 20 --depth4-read
    run reading_audit.py born --depth4-read --output reading_audit_born.json
    run subset_audit.py --pilot
    run subset_audit.py --output subset_audit.json
    run subset_audit.py --earlier-stage --pilot
    run subset_audit.py --earlier-stage --output subset_audit_lean.json
    for mode in reader catalogue evidence; do
        run record_audit.py "$mode" --pilot
        run record_audit.py "$mode"
    done
    run registered_comparison.py --pilot
    run registered_comparison.py
    run pair_support.py --pilot
    run pair_support.py
elif [[ ${1:-} == rates ]]; then
    # Only the recorded case identifiers are used to select the two samples.
    for name in replay readings; do
        sample=()
        while IFS= read -r id; do sample+=(--case "$id"); done < <(
            run - "$name" <<'PY'
import json
import sys
from pathlib import Path
kind = sys.argv[1]
rows = json.loads(Path("rates_audit_" + kind + ".json").read_text())
columns = ["b", "run", "arm"] + (["birth"] if kind == "readings" else [])
for row in rows:
    print(",".join(str(row[c]) for c in columns))
PY
        )
        run "rates_audit_$name.py" "${sample[@]:0:2}" --output "rates_audit_${name}_pilot.json"
        run "rates_audit_$name.py" "${sample[@]}" --output "rates_audit_$name.json"
    done
    run rates_audit_census.py --runs 12 --output rates_audit_census_pilot.json
    run rates_audit_census.py --output rates_audit_census.json
    run rates_audit_archive.py --limit 12 --output rates_audit_archive_pilot.json
    run rates_audit_archive.py --census rates_audit_census.json --output rates_audit_final_archive.json
    run rates_audit_final.py --census rates_audit_census.json --pilot --output rates_audit_final_pilot.json
    run rates_audit_final.py --census rates_audit_census.json --output rates_audit_final.json
    final_cases=()
    for birth in 14 21; do
        for arm in take-all refuse-all; do final_cases+=(--case "0.9,24,$arm,$birth"); done
    done
    run rates_audit_readings.py "${final_cases[@]:0:2}" --output rates_audit_final_readings_pilot.json
    run rates_audit_readings.py "${final_cases[@]}" --output rates_audit_final_readings.json
else
    echo "Usage: bash rerun.sh math | rates" >&2
    exit 2
fi
