#!/bin/bash
# The frozen runs, each in its own capped unit (run from this directory).
PY=/home/jscul/p-vs-np-contact-first/.venv/bin/python
u() { systemd-run --user --quiet --collect --unit "fed-$1" -p MemoryMax=4G --working-directory="$PWD" /bin/bash -c "$2"; }
mkdir -p runs
u lemma "for rs in '2 3' '2 5' '3 5'; do $PY lemma_check.py \$rs 1048576; done > runs/lemma_2e20.jsonl 2>&1"
u formula "for nm in one_counter_only advisor_dB_2_1 edge_dB_1_2; do $PY formula_check.py \$nm 65536; done > runs/formula_2e16.jsonl 2>&1"
u sat "for nm in pair_2_5 one_counter_only; do $PY sat_check.py \$nm 24; done > runs/sat_24.jsonl 2>&1"
u media "$PY media.py base,one_counter_only,pair_2_5,tripling_pair_3_5,advisor_dB_2_1,edge_dB_1_2,guns_for_counters,no_feedback 4096,16384,65536 > runs/media.txt 2>&1"
u sweep "$PY sweep.py runs/sweep.jsonl > runs/sweep.log 2>&1"
u small "$PY census.py 20261211 100000 512,2048,8192 runs/census_small.jsonl small > runs/census_small.log 2>&1"
u richer "$PY census.py 20261212 30000 512,2048,8192 runs/census_richer.jsonl richer > runs/census_richer.log 2>&1"
