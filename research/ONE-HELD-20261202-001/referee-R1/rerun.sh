#!/usr/bin/env bash
# Run from the repository root. Select a section or run all sections in order.
set -euo pipefail
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
ulimit -v 3145728
d=research/ONE-HELD-20261202-001/referee-R1
py=.venv/bin/python

proofs() {
    "$py" -B "$d/lemma_check.py"
    "$py" -B "$d/obstruction_check.py" --pilot >/dev/null
    "$py" -B "$d/obstruction_check.py" > "$d/obstruction_check.json"
}

growth() {
    "$py" -B "$d/growth_replay.py" probe --output "$d/growth_probe.json"
    for pattern in P6 T7 P6-0 P6-3; do
        for h in 1 2 3; do
            flags=()
            if [[ $pattern == P6-* && $h == 3 ]]; then flags+=(--independent-only); fi
            "$py" -B "$d/growth_replay.py" stage --pattern "$pattern" --height "$h" "${flags[@]}" \
                --output "$d/growth_${pattern}_h${h}.json"
        done
    done
    "$py" -B "$d/growth_replay.py" stage --pattern P6 --height 4 --output "$d/growth_P6_h4.json"
    "$py" -B "$d/growth_replay.py" registered-h4-full --output "$d/growth_registered_h4_full.json"
    "$py" -B "$d/growth_replay.py" stress-h5 --output "$d/growth_stress_h5.json"
    "$py" -B "$d/growth_replay.py" small-controls --output "$d/growth_small_controls.json"
}

orders() {
    "$py" -B "$d/growth_replay.py" orders --height 2 --seed-count 1 >/dev/null
    "$py" -B "$d/growth_replay.py" orders --height 2 --output "$d/growth_orders_h2.json"
    "$py" -B "$d/growth_replay.py" orders --height 3 --seed-count 1 --independent-only >/dev/null
    "$py" -B "$d/growth_replay.py" orders --height 3 --independent-only --output "$d/growth_orders_h3.json"
    (ulimit -v 1500000
     for first in 0 1 5 10 15; do
         count=5
         if [[ $first == 0 ]]; then count=1; elif [[ $first == 1 ]]; then count=4; fi
         "$py" -B "$d/growth_replay.py" orders --height 3 --start-seed "$first" --seed-count "$count" \
             --output "$d/growth_registered_order_${first}.json"
     done)
    "$py" -B "$d/certificates.py" --orders --pilot >/dev/null
    "$py" -B "$d/certificates.py" --orders > "$d/registered_orders.json"
}

census() {
    "$py" -B "$d/census.py" base --sizes 6 7 8 --limit 25000
    "$py" -B "$d/census.py" base --write
    "$py" -B "$d/census.py" towers --limit 3
    "$py" -B "$d/census.py" towers --write
}

bridges() {
    "$py" -B "$d/bridge_checks.py" --height 1 > "$d/bridge_pilot.json"
    "$py" -B "$d/bridge_checks.py" --height 2 --controls > "$d/bridge_height2.json"
    "$py" -B "$d/bridge_checks.py" --height 3 > "$d/bridge_height3.json"
    "$py" -B "$d/certificates.py" --pilot >/dev/null
    "$py" -B "$d/certificates.py" > "$d/certificates.json"
}

weights() {
    "$py" -B "$d/weighting_replay.py" exact --candidate-limit 1800 --pair-limit 6000 --output "$d/weighting_exact_pilot.json"
    "$py" -B "$d/weighting_replay.py" exact --output "$d/weighting_exact.json"
    "$py" -B "$d/weighting_replay.py" sample --samples 1000 --output "$d/weighting_sample_pilot.json"
    "$py" -B "$d/weighting_replay.py" sample --output "$d/weighting_sample.json"
    "$py" -B "$d/weighting_replay.py" forward --history-limit 2500 --output "$d/weighting_forward_pilot.json"
    "$py" -B "$d/weighting_replay.py" forward --output "$d/weighting_forward.json"
    "$py" -B "$d/weighting_seven.py" --stage-limit 25 --output "$d/weighting_seven_pilot.json"
    "$py" -B "$d/weighting_seven.py" --output "$d/weighting_seven.json"
}

case ${1:-all} in
    all) proofs; census; bridges; weights; growth; orders ;;
    proofs|growth|orders|census|bridges|weights) "$1" ;;
    *) echo "Choose all, proofs, growth, orders, census, bridges or weights." >&2; exit 2 ;;
esac
