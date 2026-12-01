#!/usr/bin/env bash
# The W1 and ROUTES arms (EVERY-TAKE-20261201-001): three chunks each.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
for m in W1 ROUTES; do
  for c in 0 1 2; do
    ../../.venv/bin/python -B branch_take.py "$m" "out/run/${m}_${c}.jsonl.gz" --starts out/census_sample.json \
      --histories 5 --read 4,6,8,10,12 --seconds 300 --chunk "$c/3" > "out/run/${m}_${c}.log" 2>&1 &
  done
done
wait
