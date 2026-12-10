#!/bin/sh
# Referee: forward A2 on several histories, then B1. Run from the repository root.
D=research/LEVEL-LOCAL-20261210-001/referee-R1
PY=".venv/bin/python -B"
for h in A_10 A_15 A_7000003 A_7000017 A_8; do $PY $D/a2_forward.py $D/a2_$h.json $h 100 300 1200 600; done
for h in A_0 A_10 A_7000017; do $PY $D/a2_forward.py $D/a2b_$h.json $h 150 600 1200 848; done
for h in W_8000000 W_8000003; do $PY $D/a2_forward.py $D/a2_$h.json $h 100 300 1200 600; done
$PY $D/b1.py A_0 A_10 A_7000017 W_8000000 W_8000003 > $D/b1_out.jsonl
echo done
