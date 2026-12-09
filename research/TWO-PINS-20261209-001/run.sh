#!/bin/sh
# Run from the repository root: sh research/TWO-PINS-20261209-001/run.sh   (each process capped at 8 GB)
D=research/TWO-PINS-20261209-001
PY=".venv/bin/python -B"
CAP="prlimit --as=8589934592"
mkdir -p $D/out
( echo build; echo plant
  for h in A_s0 A_s2 A_s6 A_s8 A_s9 A_s10 A_s15 A_s16 W_s1 W_s3 W_s4 W_s6 W_s7 W_s8 W_s9 W_s10; do echo "native $h"; done
) | xargs -P 12 -L 1 sh -c '
  case $0 in
    build) '"$CAP $PY"' '$D'/build.py '$D'/out/build.json > '$D'/out/build.log 2>&1 ;;
    plant) '"$CAP $PY"' '$D'/plant.py '$D'/out/plant.json > '$D'/out/plant.log 2>&1 ;;
    native) '"$CAP $PY"' '$D'/two_native.py $1 '$D'/out/native_$1.json > '$D'/out/native_$1.log 2>&1 ;;
  esac'
$PY $D/analyze_tp.py > $D/out/analyze.log 2>&1
echo "all done $(date -u)"
