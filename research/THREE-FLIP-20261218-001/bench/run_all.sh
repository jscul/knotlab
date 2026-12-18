#!/usr/bin/env bash
# THREE-FLIP-20261218-001: the frozen runs.  Each job runs under its own memory cap; 16 at a time.
# usage: bash run_all.sh            (from this directory)
set -uo pipefail
cd "$(dirname "$0")"
PY=/home/jscul/p-vs-np-contact-first/.venv/bin/python
mkdir -p out/grow out/grid out/rule out/logs
jobs=out/jobs.txt
: > "$jobs"
# main arms and calibrations, to 25,600 (the stop reads 6,400; 12,800 and 25,600 are the secondary extension)
for arm in FT TF F blind; do
  for s in $(seq 1 16); do
    echo "grow3.py $arm $s 25600 out/grow/${arm}_s$s.json" >> "$jobs"
  done
done
# positive controls
for D in 2 3 4 5; do
  for s in $(seq 1 16); do
    echo "grid_control.py $D $s 25600 out/grid/grid${D}_s$s.json" >> "$jobs"
  done
done
# scaffold arms, to 6,400
for s in $(seq 1 16); do
  echo "grow3.py FTn $s 6400 out/grow/FTn_s$s.json" >> "$jobs"
  echo "grow3.py TnF $s 6400 out/grow/TnF_s$s.json" >> "$jobs"
  echo "grow3.py FT $s 6400 out/grow/FTpair_s$s.json --draw pair" >> "$jobs"
  echo "grow3.py TF $s 6400 out/grow/TFpair_s$s.json --draw pair" >> "$jobs"
  echo "grow3.py FT $s 6400 out/grow/FTw_s$s.json --draw witness" >> "$jobs"
  echo "grow3.py TF $s 6400 out/grow/TFw_s$s.json --draw witness" >> "$jobs"
  echo "grow3.py FT $s 6400 out/grow/FTcap4_s$s.json --cap 4" >> "$jobs"
  echo "grow3.py TF $s 6400 out/grow/TFcap4_s$s.json --cap 4" >> "$jobs"
done
# the odd rule against the even rule, exact tables
for s in 1 2 3 4; do
  echo "rule_check.py out/rule/rule_s$s.json $s" >> "$jobs"
done
run_one() {
  line="$1"
  name=$(echo "$line" | tr ' ' '\n' | grep '\.json$' | head -1 | sed 's#.*/##; s#\.json$##')
  systemd-run --user --scope -q -p MemoryMax=8G $PY -B $line > "out/logs/$name.log" 2>&1
  rc=$?
  echo "$(date -u +%H:%M:%S) done $name (exit $rc)"
}
export -f run_one
export PY
date -u +"start %Y-%m-%dT%H:%M:%SZ"
xargs -a "$jobs" -P 16 -I{} bash -c 'run_one "$@"' _ {}
date -u +"end %Y-%m-%dT%H:%M:%SZ"
