#!/bin/bash
PY=/home/jscul/p-vs-np-contact-first/.venv/bin/python
cd "$(dirname "$0")"
for a in "8 300 101 bounce rays" "10 200 102 bounce rays" "8 300 103 bounce all" "10 200 104 bounce all" "8 200 105 Hdirect_DRmiddle rays" "8 200 106 Hdirect_DRmiddle all" "8 200 107 D12 rays" "8 200 108 D21 rays" "8 200 109 unbalanced rays" "12 60 110 bounce rays"; do
  set -- $a; prlimit --as=8589934592 timeout 1100 $PY r_c2.py $1 $2 $3 $4 $5 out/c2_$1_$4_$5.json > out/c2_$1_$4_$5.log 2>&1
done
echo done > out/c2_done
