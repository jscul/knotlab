#!/usr/bin/env bash
# Run from the repository root. No study-source module is imported.
set -euo pipefail
ulimit -v 2400000
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export BLIS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
d=research/TWO-STACK-20261130-001/referee-R1
py=.venv/bin/python

# These families print their result. Each comparison ignores elapsed time only.
compare_counts() {
    "$py" -B -c '
import json, sys
from pathlib import Path
actual = json.load(sys.stdin)
wanted = json.loads(Path(sys.argv[1]).read_text())
actual.pop("elapsed_seconds", None)
wanted.pop("elapsed_seconds", None)
assert actual == wanted, sys.argv[1]
' "$1"
}
for family in holders paired_minimum record substitution
do
    time "$py" -B "$d/$family.py" --pilot >/dev/null
    "$py" -B "$d/$family.py" >/dev/null
    echo "$family passed"
done
time "$py" -B "$d/carriers.py" --prefix 16 >/dev/null
"$py" -B "$d/carriers.py" | cmp - "$d/carriers_counts.json"
echo 'Both archived carriers matched.'
for check in 'three_direct --first 2' 'three_paired --first 8' 'three_carrier --c-words 8'
do
    read -r family flag prefix <<< "$check"
    time "$py" -B "$d/$family.py" "$flag" "$prefix" >/dev/null
    "$py" -B "$d/$family.py" | compare_counts "$d/$family.json"
    echo "$family matched"
done
for family in crosscheck_three growth_reach growth_other growth_varied growth_subsets growth_founder
do
    time "$py" -B "$d/$family.py" --pilot >/dev/null
    if [[ "$family" == growth_varied ]]; then
        "$py" -B "$d/$family.py" --cases 1200 >/dev/null
    else
        "$py" -B "$d/$family.py" >/dev/null
    fi
    echo "$family passed"
done

export PYTHONPATH=tools
"$py" -B -m knotlab check --cnf 'A B C; ~A ~B ~C' --loops A B --contact C --json | compare_counts "$d/three_knot.json"
"$py" -B -m knotlab check --cnf 'A B C D; ~A ~B ~C ~D' --loops A B C --contact D --json | "$py" -B -c 'import json,sys; assert json.load(sys.stdin)["is_knot"]'
echo 'Canonical checks passed.'
