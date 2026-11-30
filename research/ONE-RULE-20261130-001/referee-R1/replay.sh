#!/usr/bin/env bash
# Run from the repository root. Every generated file is local to this review.
set -euo pipefail
referee_dir=$(cd "$(dirname "$0")" && pwd)
python_bin="$PWD/.venv/bin/python"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$PWD/tools" TMPDIR="$referee_dir"
ulimit -v 2097152

run() {
    /usr/bin/time -f 'elapsed %e s, peak %M KiB' "$python_bin" -B "$@"
}

run "$referee_dir/record.py" --pilot
run "$referee_dir/record.py"
run "$referee_dir/inheritance.py" --pilot
run "$referee_dir/inheritance.py"

run "$referee_dir/first_replay.py" --pilot > /dev/null
run "$referee_dir/first_replay.py" > "$referee_dir/first_replay.json"

scratch=$(mktemp "$referee_dir/.recount.XXXXXX.json")
trap 'rm -f -- "$referee_dir/census_scan.so" "$scratch"' EXIT
g++ -O3 -Wall -Wextra -Wpedantic -std=c++17 -fPIC -shared "$referee_dir/census_scan.cpp" -o "$referee_dir/census_scan.so"
run "$referee_dir/census.py" --workers 3 --pilot --output "$referee_dir/census_pilot.json"
run "$referee_dir/census.py" --workers 3 --output "$referee_dir/census_results.json"
for part in pilot full; do
    flags=()
    reference="$referee_dir/census_results.json"
    checked="$referee_dir/census_verification.json"
    if [[ $part == pilot ]]; then
        flags=(--pilot)
        reference="$referee_dir/census_pilot.json"
        checked="$referee_dir/census_verify_pilot.json"
    fi
    run "$referee_dir/census.py" --workers 3 "${flags[@]}" --witness-seed 7739 --output "$scratch"
    run "$referee_dir/census_verify.py" --census "$reference" --replay "$scratch" --output "$checked"
done
for script in local_controls local_catalogue local_strict local_unread local_unread_verify local_crosscheck; do
    run "$referee_dir/$script.py" --pilot
    run "$referee_dir/$script.py"
done

run "$referee_dir/parity_control.py" --first > /dev/null
run "$referee_dir/parity_control.py" --output "$referee_dir/parity_controls.json"
run "$referee_dir/parity_two_holders.py" --laws 4 > /dev/null
run "$referee_dir/parity_two_holders.py" --output "$referee_dir/parity_two_holders.json"

run "$referee_dir/verify.py" --pilot
run "$referee_dir/verify.py"
