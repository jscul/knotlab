#!/usr/bin/env bash
# Run sequentially from any directory. Use "literal" for the slower registered comparisons.
set -euo pipefail
refdir=$(cd -- "$(dirname -- "$0")" && pwd)
cd -- "$refdir/../../.."
py=.venv/bin/python
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
ulimit -v 2097152
run() { local entry=$1; shift; "$py" -B "$refdir/$entry" "$@"; }
# Each program has an exact-configuration pilot. Outputs here replace only this review's tables.
case "${1:-exact}" in
exact)
    run prefix_all.py --pilot > "$refdir/prefix_all_pilot.json"
    run prefix_all.py > "$refdir/prefix_all.json"
    run readings.py headline --write "$refdir/readings_headline.json"
    run readings.py all --write "$refdir/readings_results.json"
    for step in groups images prefixes; do
        run boundary.py "$step" --pilot
        run boundary.py "$step"
    done
    for part in removal removal_order; do
        run "$part.py" --pilot --output "$refdir/${part}_pilot.json"
        run "$part.py" --output "$refdir/$part.json"
    done
    for part in ancillary ancillary_endpoint search_constraints; do
        run "$part.py" --pilot > /dev/null
        run "$part.py" > "$refdir/$part.json"
    done
    run search_recount.py --census-ref 1895b95c29 --pilot > /dev/null
    run search_recount.py --census-ref 1895b95c29 > "$refdir/search_recount.json"
    run prefix_replay.py controls --pilot > /dev/null
    run prefix_replay.py controls > "$refdir/prefix_controls.json"
    ;;
literal)
    run prefix_replay.py headline --pilot --registered > /dev/null
    for span in '1 64' '65 128' '129 190'; do
        read -r lower upper <<< "$span"
        run prefix_replay.py headline --literal-span "$lower" "$upper" > "$refdir/prefix_headline_literal_${lower}_${upper}.json"
    done
    run prefix_replay.py controls --pilot --registered > /dev/null
    run prefix_replay.py controls --registered > "$refdir/prefix_controls_registered.json"
    for part in verified sample; do
        run prefix_replay.py "$part" --pilot --registered > /dev/null
        run prefix_replay.py "$part" --registered > "$refdir/prefix_${part}_registered_spots.json"
    done
    ;;
*) echo 'Use exact or literal.' >&2; exit 2 ;;
esac
