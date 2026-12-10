#!/bin/sh
# Run from the repository root: sh research/EMERGENT-RATE-20261210-001/run.sh   (each process capped at 8 GB, 8 at a time)
D=research/EMERGENT-RATE-20261210-001
PY=".venv/bin/python -B"
CAP="prlimit --as=8589934592"
mkdir -p $D/out
ls research/LATE-KINDS-20261209-001/out/ | sed -n 's/^read_big_\(.*\)\.json$/\1/p' > $D/out/jobs.txt
xargs -P 8 -I{} sh -c "$CAP $PY $D/windows.py research/LATE-KINDS-20261209-001/histories/{}.json.gz $D/out/win_{}.json > $D/out/win_{}.log 2>&1" < $D/out/jobs.txt
$PY $D/analyze_er.py > $D/out/analyze.log 2>&1
echo "all done $(date -u)"
