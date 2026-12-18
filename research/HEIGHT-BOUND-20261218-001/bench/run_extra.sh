#!/usr/bin/env bash
# HEIGHT-BOUND-20261218-001: the paper's Lemma 5.7 bound on the allowed share along the 16 blind tapes (fast; under a cap).
set -uo pipefail
cd "$(dirname "$0")"
PY=/home/jscul/p-vs-np-contact-first/.venv/bin/python
G=../../THREE-FLIP-20261218-001/bench/out/grow
mkdir -p out/lemma57
for s in $(seq 1 16); do
  systemd-run --user --scope -q -p MemoryMax=8G $PY -B lemma57.py $G/blind_s$s.json.gz out/lemma57/blind_s$s.json 100,400,1600,6400,25600 > out/logs/lemma57_blind_s$s.log 2>&1
  echo "blind_s$s exit $?"
done
