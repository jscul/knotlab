#!/bin/sh
# Grow every history of the frozen seed lists (no reads). Run from the repository root; 18 at a time, 4 GB each.
D=research/LATE-KINDS-20261209-001
xargs -P 18 -L 1 sh -c '
  H='$D'/histories/$0_$1.json.gz
  [ -s $H ] || prlimit --as=4294967296 .venv/bin/python -B '$D'/grow.py $0 $1 $2 $H > '$D'/out/grow_$0_$1.log 2>&1
' < $D/out/grow_jobs.txt
echo "grown $(date -u)" > $D/out/grow_done.txt
