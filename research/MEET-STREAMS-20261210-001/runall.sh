#!/bin/bash
# The frozen runs, in one capped unit. Outputs in runs/.
PY=/home/jscul/p-vs-np-contact-first/.venv/bin/python
cd "$(dirname "$0")"
$PY local_check.py > runs/local_check.txt 2>&1
$PY closure_check.py 8 100 11 runs/c2_8_bounce.json bounce > runs/c2.log 2>&1
$PY closure_check.py 10 100 12 runs/c2_10_bounce.json bounce >> runs/c2.log 2>&1
$PY closure_check.py 8 100 13 runs/c2_8_Hdirect.json Hdirect_DRmiddle >> runs/c2.log 2>&1
for a in "18 1 0" "20 1 0" "18 2 0" "18 3 0" "18 5 0" "18 1 4" "18 2 4" "18 3 4" "18 5 4" "34 1 4"; do
  set -- $a; $PY run_m2.py bounce $1 $2 runs/m2_$1_$2_m$3.json $3 > runs/m2_$1_$2_m$3.log 2>&1
done
$PY run_m2.py bounce_unbalanced 18 1 runs/m4_unbalanced_18_1.json 0 > runs/m4_unbalanced_18_1.log 2>&1
$PY gadget.py 3 3 > runs/m1_3_3_rotating.txt 2>&1
$PY gadget.py 3 3 keep > runs/m1_3_3_keep.txt 2>&1
$PY directions.py > runs/directions.txt 2>&1
echo done > runs/done
