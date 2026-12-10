#!/bin/sh
# Run from the repository root: sh research/LEVEL-LOCAL-20261210-001/run.sh   (each process capped at 8 GB, 8 at a time)
D=research/LEVEL-LOCAL-20261210-001
LK=research/LATE-KINDS-20261209-001
PY=".venv/bin/python -B"
CAP="prlimit --as=8589934592"
mkdir -p $D/out
ls $LK/out/ | sed -n 's/^read_big_\(.*\)\.json$/\1/p' > $D/out/histories.txt
{ for h in $(cat $D/out/histories.txt); do echo "a1 $h"; echo "a2 $h"; echo "a2b $h"; echo "b $h"; done; } > $D/out/jobs.txt
xargs -P 8 -L 1 sh -c 'if [ "$0" = b ]; then '"$CAP $PY"' '$D'/locality.py '$LK'/histories/$1.json.gz '$LK'/out/read_big_$1.json '$D'/out/b_$1.json > '$D'/out/b_$1.log 2>&1; else '"$CAP $PY"' '$D'/levels.py $0 '$LK'/histories/$1.json.gz '$D'/out/$0_$1.json > '$D'/out/$0_$1.log 2>&1; fi' < $D/out/jobs.txt
$PY $D/analyze_ll.py > $D/out/analyze.log 2>&1
echo "all done $(date -u)"
