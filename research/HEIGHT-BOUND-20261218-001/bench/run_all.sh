#!/usr/bin/env bash
# HEIGHT-BOUND-20261218-001: every run of the study.  Each job under its own memory cap (8 GB); 12 at a time.
# Phase 1 regrows THREE-FLIP's 32 pair-draw tapes from 6,400 to 25,600 births (same seeds, same random calls; the stored
# births are checked).  Phase 2 replays every stored tape (and the regrown pair tapes) and measures.
# usage: bash run_all.sh   (from this directory)
set -uo pipefail
cd "$(dirname "$0")"
PY=/home/jscul/p-vs-np-contact-first/.venv/bin/python
G=../../THREE-FLIP-20261218-001/bench/out/grow
mkdir -p out/regrow out/tape out/logs
run_one() {
  name="$1"; shift
  systemd-run --user --scope -q -p MemoryMax=8G $PY -B "$@" > "out/logs/$name.log" 2>&1
  echo "$(date -u +%H:%M:%S) done $name (exit $?)"
}
export -f run_one
export PY
date -u +"start %Y-%m-%dT%H:%M:%SZ"
: > out/jobs1.txt
for arm in FTpair TFpair; do
  for s in $(seq 1 16); do
    echo "regrow_${arm}_s$s regrow.py $G/${arm}_s$s.json.gz 25600 out/regrow/${arm}_s$s.json.gz" >> out/jobs1.txt
  done
done
xargs -a out/jobs1.txt -P 12 -L 1 bash -c 'run_one "$@"' _
: > out/jobs2.txt
# the largest jobs first
for arm in FT TF; do for s in $(seq 1 16); do echo "${arm}_s$s hb_tape.py $G/${arm}_s$s.json.gz out/tape/${arm}_s$s.json" >> out/jobs2.txt; done; done
for arm in FTpair TFpair; do for s in $(seq 1 16); do echo "${arm}_s$s hb_tape.py out/regrow/${arm}_s$s.json.gz out/tape/${arm}_s$s.json --arm $arm" >> out/jobs2.txt; done; done
for arm in F blind FTw TFw FTcap4 TFcap4 FTn TnF; do for s in $(seq 1 16); do echo "${arm}_s$s hb_tape.py $G/${arm}_s$s.json.gz out/tape/${arm}_s$s.json" >> out/jobs2.txt; done; done
xargs -a out/jobs2.txt -P 12 -L 1 bash -c 'run_one "$@"' _
date -u +"end %Y-%m-%dT%H:%M:%SZ"
