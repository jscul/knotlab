#!/bin/sh
# Run from the repository root: sh research/GIVEN-BUSY-20261210-001/run.sh   (each process capped at 8 GB, 8 at a time)
D=research/GIVEN-BUSY-20261210-001
LK=research/LATE-KINDS-20261209-001
PY=".venv/bin/python -B"
CAP="prlimit --as=8589934592"
mkdir -p $D/out
printf "%s\n" W_8000003 W_8000004 W_8000005 W_8000007 A_15 A_16 A_2 A_6 A_7000000 A_7000002 A_7000003 A_7000004 D_15000001 D_15000003 T_14000001 T_14000002 > $D/out/histories.txt
xargs -P 8 -I{} sh -c "$CAP $PY $D/explain.py $LK/histories/{}.json.gz $D/out/x_{}.json > $D/out/x_{}.log 2>&1" < $D/out/histories.txt
$PY $D/analyze_gb.py > $D/out/analyze.log 2>&1
echo "all done $(date -u)"
