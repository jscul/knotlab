#!/usr/bin/env bash
# (c): sixteen tapes, menu and blind, cap 3 (frozen) and cap 4 (scaffold test); each under an 8 GB cap.
cd "$(dirname "$0")"
PY=/home/jscul/p-vs-np-contact-first/.venv/bin/python
for cap in 3 4; do
  for s in $(seq 1 16); do
    for m in menu blind; do
      systemd-run --user --scope -q -p MemoryMax=8G $PY -B grow2.py 100 $s $m $cap 12 > out/grow/cap${cap}_${m}_s${s}.jsonl 2> out/grow/cap${cap}_${m}_s${s}.err
    done
  done
done
echo done > out/grow/DONE
