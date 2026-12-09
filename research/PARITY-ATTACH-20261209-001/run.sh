#!/bin/sh
# Run from the repository root: sh research/PARITY-ATTACH-20261209-001/run.sh
D=research/PARITY-ATTACH-20261209-001
mkdir -p $D/out/sample $D/out/plant
# Part 3 (the longest): 400,000 histories per law at 150 births, eight chunks per law
for law in A walk; do for c in 0 1 2 3 4 5 6 7; do echo "$law $((c*50000)) 50000 150 $D/out/sample/${law}_$c.json"; done; done | \
  xargs -P 14 -L 1 sh -c 'prlimit --as=4294967296 .venv/bin/python -B research/PARITY-ATTACH-20261209-001/sample.py "$0" "$1" "$2" "$3" "$4" > "${4%.json}.log" 2>&1' &
# Part 1: the stages, each enumeration mode capped at 45 minutes, then attachability
.venv/bin/python -B $D/stages.py base $D/out/stages_base.json > $D/out/stages_base.log 2>&1
for m in lex lexout n13; do timeout 2700 prlimit --as=8589934592 .venv/bin/python -B $D/stages.py $m $D/out/stages_$m.json > $D/out/stages_$m.log 2>&1 & done
.venv/bin/python -B $D/attach.py $D/out/stages_base.json $D/out/attach.json > $D/out/attach.log 2>&1
# Part 2 on the base stages while the enumerations run
.venv/bin/python -B $D/plants.py > $D/out/plants.log 2>&1
wait
.venv/bin/python -B $D/stages.py merge $D/out/stages.json $D/out/stages_base.json $D/out/stages_lex.json $D/out/stages_lexout.json $D/out/stages_n13.json > $D/out/stages_merge.log 2>&1
.venv/bin/python -B $D/attach.py $D/out/stages.json $D/out/attach_all.json > $D/out/attach_all.log 2>&1
echo all done
