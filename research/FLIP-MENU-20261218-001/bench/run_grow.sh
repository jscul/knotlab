#!/usr/bin/env bash
# (G) and (G4): sixteen flip-menu tapes at cap 3 and cap 4, odd rule, each under an 8 GB cap.
cd "$(dirname "$0")"
PY=/home/jscul/p-vs-np-contact-first/.venv/bin/python
mkdir -p out/grow
for cap in 3 4; do
  for s in $(seq 1 16); do
    systemd-run --user --scope -q -p MemoryMax=8G env KNOT_W=1,3,5,7 $PY -B grow_flip.py 100 $s $cap 12 \
      > out/grow/cap${cap}_flip_s${s}.jsonl 2> out/grow/cap${cap}_flip_s${s}.err
  done
done
echo done > out/grow/DONE
