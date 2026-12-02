#!/usr/bin/env bash
# From the repository root. Each computation runs alone.
set -euo pipefail
r=research/PAIR-TOWER-20261202-001/referee-R1
py=.venv/bin/python
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export BLIS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
ulimit -v 2097152

run() {
    "$py" -B "$r/$1.py" "${@:2}"
}
for check in height2 height3_check height3_eight order_audit dependence; do
    run "$check" --pilot
    run "$check"
done

run spare_audit --seeds 50
run spare_audit --seeds 3000 --output "$r/spare_replay.json"
run spare_fixed --max-candidates 2 --alternative-seeds 1
run spare_fixed --max-candidates 10000 --alternative-seeds 10 --output "$r/spare_fixed.json"
run spare_witness --prefix-limit 2 --first-group-count 4
run spare_witness --prefix-limit 40 --first-group-count 512 --output "$r/spare_witness.json"
run witness_words --pilot
run witness_words

run rates_audit archive --output "$r/rates_archive.json"
run rates_audit growth --runs 2 --check-fresh --output "$r/rates_growth_pilot.json"
run rates_audit growth --runs 300 --check-fresh --output "$r/rates_growth.json"
run rates_audit census --runs 1 --check-fresh --output "$r/rates_census_pilot.json"
run rates_audit census --runs 10 --check-fresh --output "$r/rates_census.json"
run rates_reader --runs 300 --max-distinctions 19 --first-per-size 1 --output "$r/rates_reader_pilot.json"
run rates_reader --runs 300 --max-distinctions 19 --output "$r/rates_reader.json"
run rates_reader --point 0.3:0:14 --point 0.3:152:28 --output "$r/rates_reader_sat_pilot.json"
run rates_reader --actual \
    --point 0.6:252:42 --point 0.9:243:49 --point 0.9:145:49 \
    --output "$r/rates_reader_boundary_pilot.json"
run rates_reader --actual \
    --point 0.3:152:28 --point 0.3:240:35 --point 0.6:38:49 --point 0.6:55:49 \
    --point 0.6:62:49 --point 0.6:117:49 --point 0.6:252:42 --point 0.6:252:49 \
    --point 0.9:20:49 --point 0.9:26:49 --point 0.9:60:49 --point 0.9:68:49 \
    --point 0.9:86:49 --point 0.9:116:49 --point 0.9:134:49 --point 0.9:141:49 \
    --point 0.9:145:49 --point 0.9:153:49 --point 0.9:162:49 --point 0.9:185:49 \
    --point 0.9:212:49 --point 0.9:243:49 --point 0.9:249:49 --point 0.9:263:49 \
    --point 0.9:264:49 --point 0.9:277:49 \
    --output "$r/rates_reader_boundary.json"
run rates_control
run witness_rates --pilot-seeds 192
run witness_rates
run between_checkpoints --pilot
run between_checkpoints
run between_checkpoints --two-layer --pilot
run between_checkpoints --two-layer

PYTHONPATH=tools "$py" -B -m knotlab check --cnf 'a b c;~a ~b ~c' --loops a b --contact c --json
for epic in TWO-STACK-20261130-001 OUTSIDE-TAKE-20261201-001 LAY-TWO-20261201-001 GROW-COUNT-20261111-001; do
    "$py" -B scripts/track.py objects --epic "$epic" --limit 3
done
