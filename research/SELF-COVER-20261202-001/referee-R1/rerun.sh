#!/usr/bin/env bash
# Run from any directory. Each calculation has one process and a timed prefix.
set -euo pipefail
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
python="$here/../../../.venv/bin/python"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
ulimit -v 2621440
scratch=$(mktemp "$here/.referee-replay-XXXXXX")
trap 'rm -f -- "$scratch"' EXIT
run() { "$python" -B "$here/$1.py" "${@:2}"; }
timed() { time run "$@"; }
capture() {
    timed "$1" > "$scratch"
    mv -f -- "$scratch" "$here/$2.json"
    scratch=$(mktemp "$here/.referee-replay-XXXXXX")
}

case "${1:-all}" in all|records|proof|variants|removals|renamings|growth) ;; *) exit 2 ;; esac
wanted() { [[ ${1} == "${part}" || ${part} == all ]]; }
part=${1:-all}
if wanted records; then
    timed check_records --pilot
    run check_records
    timed check_five_laws --pilot
    run check_five_laws
fi
if wanted proof; then
    timed proof_check --pilot > "$scratch"
    capture proof_check proof_counts
fi
if wanted variants; then
    timed check_variants --pilot > "$scratch"
    capture check_variants variant_counts
fi
if wanted removals; then
    timed check_removals --smoke --output "$scratch"
    timed check_removals
fi
if wanted renamings; then
    timed renaming_check --pilot > "$scratch"
    capture renaming_check renaming_counts
fi
if wanted growth; then
    timed check_growth --smoke
    timed check_growth
fi
