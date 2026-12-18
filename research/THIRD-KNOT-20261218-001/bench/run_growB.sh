#!/usr/bin/env bash
# (c) rerun of the sixteen cap-3 variant tapes with Lemma B added to Lemma A (deviation 2); blind tapes are unchanged.
cd "$(dirname "$0")"
PY=/home/jscul/p-vs-np-contact-first/.venv/bin/python
mkdir -p out/growB
for s in $(seq 1 16); do
  systemd-run --user --scope -q -p MemoryMax=8G $PY -B grow2.py 100 $s menu 3 12 > out/growB/cap3_menu_s${s}.jsonl 2> out/growB/cap3_menu_s${s}.err
done
echo done > out/growB/DONE
