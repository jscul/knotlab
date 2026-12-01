#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname -- "$0")/../../.."
out=research/ONE-BLOCK-20261201-001/referee-R1
export OMP_NUM_THREADS=1
ulimit -v 2097152
.venv/bin/python -B "$out/pattern.py" --pilot --output "$out/pattern_pilot.json"
.venv/bin/python -B "$out/pattern.py" --output "$out/pattern_counts.json"
.venv/bin/python -B "$out/pattern_uniform.py" --pilot --output "$out/pattern_uniform_pilot.json"
.venv/bin/python -B "$out/pattern_uniform.py" --output "$out/pattern_uniform.json"
.venv/bin/python -B "$out/pattern_isolated.py" --pilot --output "$out/pattern_isolated_pilot.json"
.venv/bin/python -B "$out/pattern_isolated.py" --output "$out/pattern_isolated.json"
.venv/bin/python -B "$out/pattern_compare.py" --pilot --output "$out/pattern_compare_pilot.json"
.venv/bin/python -B "$out/pattern_compare.py" --output "$out/pattern_compare.json"
audit_binary=$(mktemp "$out/pattern_audit_binary.XXXXXX")
proof_binary=$(mktemp "$out/pattern_proof_binary.XXXXXX")
trap 'rm -f -- "$audit_binary" "$proof_binary"' EXIT
.venv/bin/python -B "$out/pattern_fourth_check.py" --through 3 --output "$out/pattern_fourth_pilot.json"
.venv/bin/python -B "$out/pattern_fourth_check.py" --output "$out/pattern_fourth_result.json"
c++ -O2 -std=c++20 "$out/pattern_fourth_language.cpp" -o "$proof_binary"
.venv/bin/python -B "$out/pattern_cpp_compare.py" --binary "$proof_binary" --reference "$out/pattern_fourth_pilot.json" --pilot --output "$out/pattern_cpp_pilot.json"
.venv/bin/python -B "$out/pattern_cpp_compare.py" --binary "$proof_binary" --reference "$out/pattern_fourth_result.json" --output "$out/pattern_cpp.json"
c++ -O2 -std=c++20 "$out/pattern_audit.cpp" -o "$audit_binary"
.venv/bin/python -B "$out/pattern_audit.py" --binary "$audit_binary" --pilot --output "$out/pattern_audit_pilot.json"
.venv/bin/python -B "$out/pattern_audit.py" --binary "$audit_binary" --output "$out/pattern_audit.json"
PYTHONPATH=tools .venv/bin/python -B -m knotlab check --cnf 'A B C; ~A ~B ~C' --loops A B --contact C --json > "$out/pattern_relation.json"
