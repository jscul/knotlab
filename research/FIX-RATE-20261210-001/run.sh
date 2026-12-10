#!/bin/sh
# Run from the repository root: sh research/FIX-RATE-20261210-001/run.sh   (each process capped at 8 GB, 8 at a time)
D=research/FIX-RATE-20261210-001
LK=research/LATE-KINDS-20261209-001
PY=".venv/bin/python -B"
CAP="prlimit --as=8589934592"
mkdir -p $D/out
printf "%s\n" W_8000011 W_8000012 W_8000013 W_8000014 W_8000017 W_8000019 A_7000005 A_7000006 A_7000008 A_7000009 A_7000010 A_7000012 A_7000017 A_7000018 A_7000019 A_7000020 A_7000021 A_7000022 > $D/out/histories.txt
xargs -P 8 -I{} sh -c "$CAP $PY $D/fixrate.py $LK/histories/{}.json.gz $D/out/f_{}.json > $D/out/f_{}.log 2>&1" < $D/out/histories.txt
$PY $D/analyze_fr.py > $D/out/analyze.log 2>&1
echo "all done $(date -u)"
