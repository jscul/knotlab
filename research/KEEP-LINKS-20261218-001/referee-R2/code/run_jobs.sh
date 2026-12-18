#!/bin/bash
# one job: W tag seed mode
cd /home/jscul/p-vs-np-contact-first/research/KEEP-LINKS-20261218-001/referee-R2
timeout 1200 systemd-run --user --scope -q -p MemoryMax=8G /home/jscul/p-vs-np-contact-first/.venv/bin/python -B code/grow_r2.py "$1" 100 "$3" "$4" > runs/"$2"_s"$3".jsonl 2> runs/"$2"_s"$3".err
