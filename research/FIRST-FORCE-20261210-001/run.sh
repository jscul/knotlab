#!/bin/sh
# Run from the repository root: sh research/FIRST-FORCE-20261210-001/run.sh   (each process capped at 8 GB, 6 at a time)
D=research/FIRST-FORCE-20261210-001
PY=".venv/bin/python -B"
CAP="prlimit --as=8589934592"
mkdir -p $D/out
for law in A walk; do
  tr ',' '\n' < research/LAYER-SCALE-20261209-001/seeds_$law.txt | grep -v '^$' | sed "s#.*#$law &#"
done > $D/out/jobs.txt
xargs -P 6 -L 1 sh -c ''"$CAP $PY"' '$D'/firstforce.py $0 $1 '$D'/out/ff_$0_$1.json > '$D'/out/ff_$0_$1.log 2>&1' < $D/out/jobs.txt
$PY $D/analyze_ff.py > $D/out/analyze.log 2>&1
echo "all done $(date -u)"
