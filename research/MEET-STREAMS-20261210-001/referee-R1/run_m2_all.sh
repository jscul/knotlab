#!/bin/bash
PY=/home/jscul/p-vs-np-contact-first/.venv/bin/python
cd "$(dirname "$0")"
for a in "18 1 0" "18 2 0" "18 3 0" "18 5 0" "20 1 0" "18 1 4" "18 2 4" "18 3 4" "18 5 4" "34 1 4"; do
  set -- $a; prlimit --as=8589934592 timeout 1100 $PY r_m2.py $1 $2 $3 out/m2_$1_$2_m$3.json > out/m2_$1_$2_m$3.log 2>&1
done
prlimit --as=8589934592 timeout 1100 $PY r_m2.py 18 1 0 out/m2_18_1_m0_unbalanced.json unbalanced > out/m2_unbalanced.log 2>&1
prlimit --as=8589934592 timeout 1100 $PY r_m2.py 18 1 0 out/m2_18_1_m0_Hdirect.json Hdirect_DRmiddle > out/m2_Hdirect.log 2>&1
echo done > out/m2_done
