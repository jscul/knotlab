#!/bin/sh
D=research/FIVE-LEAST-20261209-001
PY=".venv/bin/python -B"
CAP="prlimit --as=8589934592"
( for f in $D/out/cells/*.jsonl; do
    m=$($PY -c "import json,sys; print(json.loads(open(sys.argv[1]).readline())['stage_count'])" $f)
    b=$(basename $f .jsonl)
    if [ "$m" -gt 500 ]; then k=6; else k=1; fi
    if [ "$m" -gt 0 ]; then i=0; while [ $i -lt $k ]; do echo "$f $D/out/checks/${b}_p$i.json --part $i/$k"; i=$((i + 1)); done; fi
  done ) | xargs -P 12 -L 1 sh -c "$CAP $PY $D/check.py \"\$@\" >> $D/out/checks/check.log 2>&1" _
echo "stage B done $(date -u)"
( for f in $D/out/cells/*.jsonl; do b=$(basename $f .jsonl); ls $D/out/checks/${b}_p*.json > /dev/null 2>&1 && echo "$D/out/attach/$b.json $(ls $D/out/checks/${b}_p*.json | tr '\n' ' ')"; done ) | \
  xargs -P 12 -L 1 sh -c "$CAP $PY $D/attach_least.py \"\$@\" >> $D/out/attach/attach.log 2>&1" _
$CAP $PY $D/controls.py $D/out/controls.json $D/out/nolex/eq_same_10_all.jsonl $D/out/cells/eq_same_10.jsonl $D/out/cells/eq_opp_11.jsonl $D/out/cells/neq_11.jsonl > $D/out/controls.log 2>&1
echo "stage C done $(date -u)"
