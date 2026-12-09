#!/bin/sh
# Run from the repository root: sh research/NEWBORN-FACTS-20261209-001/run.sh   (each process capped at 8 GB, 10 at a time)
# One history per job, so the slow census histories spread over the processes; the scaffold arm's jobs go last.
D=research/NEWBORN-FACTS-20261209-001
PY=".venv/bin/python -B"
CAP="prlimit --as=8589934592"
mkdir -p $D/out
{
  for law in A walk; do
    tr ',' '\n' < research/LAYER-SCALE-20261209-001/seeds_$law.txt | grep -v '^$' | sed "s#.*#$law & $D/out/nb_${law}_&.json#"
  done
  for c in 0.8 0.9 w0.9; do
    seq 7100000 7100015 | sed "s#.*#arm $c & $D/out/arm_${c}_&.json#"
  done
} > $D/out/jobs.txt
xargs -P 10 -L 1 sh -c 'L=$(eval echo \${$(($#))}); '"$CAP $PY"' '$D'/newborns.py "$0" "$@" > ${L%.json}.log 2>&1' < $D/out/jobs.txt
$PY $D/analyze_nb.py > $D/out/analyze.log 2>&1
echo "all done $(date -u)"
