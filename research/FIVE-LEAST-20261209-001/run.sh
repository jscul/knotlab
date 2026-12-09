#!/bin/sh
# Run from the repository root: sh research/FIVE-LEAST-20261209-001/run.sh   (each process capped at 8 GB, 16 at a time)
D=research/FIVE-LEAST-20261209-001
PY=".venv/bin/python -B"
CAP="prlimit --as=8589934592"
mkdir -p $D/out/cells $D/out/nolex $D/out/checks $D/out/attach $D/out/sample
# Stage A: the exact cells, the nulls without symmetry clauses, the native sets and the short-history sample
( for j in 0 1 2 3 4 5 6 7 8 9; do echo "sample walk $((3000000 + 1000 * j))"; done
  echo "nolexall eq_same 10"
  for n in 5 6 7 8 9 10 11; do echo "cell eq_same $n"; done
  for c in eq_opp neq; do for n in 5 6 7 8 9 10 11 12; do echo "cell $c $n"; done; done
  echo "nolex eq_same 9"; echo "nolex eq_opp 10"; echo "nolex neq 10"
  echo "native"
  for j in 0 1 2 3 4 5 6 7 8 9; do echo "sample A $((2000000 + 1000 * j))"; done
) | xargs -P 16 -L 1 sh -c '
  case $0 in
    cell) '"$CAP $PY"' '$D'/kind_sat.py $1 $2 '$D'/out/cells/$1_$2.jsonl --all --max-stages 10000 --cap-seconds 1800 > '$D'/out/cells/$1_$2.log 2>&1 ;;
    nolex) '"$CAP $PY"' '$D'/kind_sat.py $1 $2 '$D'/out/nolex/$1_$2.jsonl --nolex > '$D'/out/nolex/$1_$2.log 2>&1 ;;
    nolexall) '"$CAP $PY"' '$D'/kind_sat.py $1 $2 '$D'/out/nolex/$1_$2_all.jsonl --nolex --all --max-stages 60000 --cap-seconds 2400 > '$D'/out/nolex/$1_$2_all.log 2>&1 ;;
    native) '"$CAP $PY"' '$D'/native.py '$D'/out/native.json > '$D'/out/native.log 2>&1 ;;
    sample) '"$CAP $PY"' '$D'/sample_rate.py $1 $2 1000 20,40,60 '$D'/out/sample/$1_$2.json > '$D'/out/sample/$1_$2.log 2>&1 ;;
  esac'
echo "stage A done $(date -u)"
# Stage B: orders, joins, minimality and forced spaces (cells with more than 500 stages in 6 parts)
( for f in $D/out/cells/*.jsonl; do
    m=$($PY -c "import json,sys; print(json.loads(open(sys.argv[1]).readline())['stage_count'])" $f)
    b=$(basename $f .jsonl)
    if [ "$m" -gt 500 ]; then k=6; else k=1; fi
    if [ "$m" -gt 0 ]; then i=0; while [ $i -lt $k ]; do echo "$f $D/out/checks/${b}_p$i.json --part $i/$k"; i=$((i + 1)); done; fi
  done ) | xargs -P 16 -L 1 sh -c "$CAP $PY $D/check.py \"\$@\" >> $D/out/checks/check.log 2>&1" _
echo "stage B done $(date -u)"
# Stage C: attachability of the fewest-knot ordered stages, and the controls
( for f in $D/out/cells/*.jsonl; do b=$(basename $f .jsonl); ls $D/out/checks/${b}_p*.json > /dev/null 2>&1 && echo "$D/out/attach/$b.json $(ls $D/out/checks/${b}_p*.json | tr '\n' ' ')"; done ) | \
  xargs -P 16 -L 1 sh -c "$CAP $PY $D/attach_least.py \"\$@\" >> $D/out/attach/attach.log 2>&1" _
$CAP $PY $D/controls.py $D/out/controls.json $D/out/nolex/eq_same_10_all.jsonl $D/out/cells/eq_same_10.jsonl $D/out/cells/eq_opp_11.jsonl $D/out/cells/neq_11.jsonl > $D/out/controls.log 2>&1
$PY $D/analyze_fl.py > $D/out/analyze.log 2>&1
echo "all done $(date -u)"
