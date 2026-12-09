#!/bin/sh
D=research/FIVE-LEAST-20261209-001
PY=".venv/bin/python -B"
CAP="prlimit --as=8589934592"
( echo "A 2009000 1000"
  j=0; while [ $j -lt 20 ]; do echo "walk $((3000000 + 100 * j)) 100"; j=$((j + 1)); done
) | xargs -P 10 -L 1 sh -c "$CAP $PY $D/sample_rate.py \$0 \$1 \$2 20,40,60 $D/out/sample/\$0_\$1.json > $D/out/sample/\$0_\$1.log 2>&1"
echo "sample done $(date -u)"
