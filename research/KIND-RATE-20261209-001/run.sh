#!/bin/sh
# Run from the repository root: sh research/KIND-RATE-20261209-001/run.sh   (each process capped at 8 GB, 12 at a time)
D=research/KIND-RATE-20261209-001
PY=".venv/bin/python -B"
CAP="prlimit --as=8589934592"
mkdir -p $D/out
( echo "native"
  for h in A_s0 A_s2 A_s6 A_s8 A_s9 A_s10 A_s15 A_s16 W_s1 W_s3 W_s4 W_s6 W_s7 W_s8 W_s9 W_s10; do echo "control $h"; done
  j=0; while [ $j -lt 24 ]; do echo "rate A $((7000000 + 15 * j))"; echo "rate walk $((8000000 + 15 * j))"; j=$((j + 1)); done
) | xargs -P 12 -L 1 sh -c '
  case $0 in
    control) '"$CAP $PY"' '$D'/control_native.py $1 '$D'/out/control_$1.json > '$D'/out/control_$1.log 2>&1 ;;
    native) '"$CAP $PY"' '$D'/native_last.py '$D'/out/native_last.json > '$D'/out/native_last.log 2>&1 ;;
    rate) '"$CAP $PY"' '$D'/rate_by_size.py $1 $2 15 40,70,100,150 '$D'/out/rate_$1_$2.json --maxbirths 650 > '$D'/out/rate_$1_$2.log 2>&1 ;;
  esac'
$PY $D/analyze_kr.py > $D/out/analyze.log 2>&1
echo "all done $(date -u)"
