#!/usr/bin/env bash
# From the repository root, reproduce the counts inside this referee folder.
set -euo pipefail
ref=$(cd "$(dirname "$0")" && pwd)
root=$(cd "$ref/../../.." && pwd)
cd "$root"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
ulimit -v 1900000
scratch=$(mktemp -d "$ref/replay.XXXXXX")
export TMPDIR="$scratch"
trap 'rm -f "$scratch"/kind-pilot.json "$scratch"/history.json; rmdir "$scratch" 2>/dev/null || true' EXIT
py="$root/.venv/bin/python"
run() { local script=$1; shift; time "$py" -B "$ref/$script" "$@"; }

run law_replay.py --starts 12
run law_replay.py
bash "$ref/first_layer_replay.sh"
run first_layer_controls.py --pilot
run first_layer_controls.py
for check in archive_audit.py projection_audit.py carrier_witness.py paired_projection.py direct_check.py lower_controls.py; do
    run "$check" --pilot
    run "$check"
done

run law_controls.py --pilot
run law_controls.py
run law_matched.py --starts 20
run law_matched.py
run law_sign.py --starts 20
run law_sign.py
run law_sign_witness.py --pairs 1
run law_sign_witness.py
run kind_audit.py --limit 100 --recount "$ref/first_layer_stages.jsonl.gz" --output "$scratch/kind-pilot.json"
run kind_audit.py --recount "$ref/first_layer_stages.jsonl.gz" --output "$ref/kind_counts.json"
run kind_chain.py --lengths 7 17 30 --named-controls
run kind_chain.py --named-controls --output "$ref/kind_chain_counts.json"
bash "$ref/upper_replay.sh"

run history.py --pilot
run history.py > "$scratch/history.json"
mv "$scratch/history.json" "$ref/history.json"
PYTHONPATH=tools "$py" -B -m knotlab check --cnf 'A B C;~A ~B ~C' --loops A B --contact C --json
