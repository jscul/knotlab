#!/bin/sh
# One series per class: n = 5, 6, ... up to 14, each cell capped at one hour; a series stops at its first cell over the cap.
# Run from the repository root: sh research/PARITY-STAGE-20261208-001/run.sh CLASS
C=$1
for n in 5 6 7 8 9 10 11 12 13 14; do
  timeout 3600 prlimit --as=8589934592 .venv/bin/python -B research/PARITY-STAGE-20261208-001/search.py $C $n research/PARITY-STAGE-20261208-001/out/${C}_n$n.json > research/PARITY-STAGE-20261208-001/out/${C}_n$n.log 2>&1
  if [ $? -ne 0 ]; then echo "$C n=$n over the cap or failed" >> research/PARITY-STAGE-20261208-001/out/${C}_stop.txt; break; fi
done
