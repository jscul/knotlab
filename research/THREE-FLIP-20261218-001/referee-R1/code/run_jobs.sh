#!/usr/bin/env bash
# Referee R1: run a jobs file, each job under its own 8 GB cap, P at a time.  usage: bash code/run_jobs.sh JOBS P
cd "$(dirname "$0")/.."
PY=/home/jscul/p-vs-np-contact-first/.venv/bin/python
run_one() {
  line="$1"
  name=$(echo "$line" | tr ' ' '\n' | grep '\.json$' | head -1 | sed 's#.*/##; s#\.json$##')
  systemd-run --user --scope -q -p MemoryMax=8G $PY -B $line > "out/logs/$name.log" 2>&1
  echo "$(date -u +%H:%M:%S) done $name (exit $?)"
}
export -f run_one
export PY
date -u +"start %H:%M:%S"
xargs -a "$1" -P "$2" -I{} bash -c 'run_one "$@"' _ {}
date -u +"end %H:%M:%S"
