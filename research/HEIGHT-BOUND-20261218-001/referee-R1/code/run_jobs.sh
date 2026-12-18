#!/bin/bash
# usage: run_jobs.sh JOBFILE PARALLEL ; each line: TAPE ARM OUT PTS
PY=/home/jscul/p-vs-np-contact-first/.venv/bin/python
cd /home/jscul/p-vs-np-contact-first/research/HEIGHT-BOUND-20261218-001/referee-R1
cat "$1" | xargs -P "$2" -L 1 bash -c 'b=$(basename $2 .json); timeout 1500 systemd-run --user --scope -q -p MemoryMax=8G '$PY' -B code/replay.py $0 $1 $2 --pts $3 > out/logs/$b.log 2>&1; echo "$b exit $?"'
