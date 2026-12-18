#!/usr/bin/env bash
# MEMORY-LIFETIME-20261218-001: the registered continuations, six at a time, each in its own process
# under an 8 GB memory cap.  Run from the repository root.  Then: analyze.py (same cap).
set -u
B=research/MEMORY-LIFETIME-20261218-001/bench
PY=.venv/bin/python
jobs=()
for b in 1 2; do
  for s in $(seq 1 16); do
    jobs+=("--branch $b --seed $s --horizon 2000 --every 50")
  done
  for s in 101 102 103 104; do
    jobs+=("--branch $b --seed $s --horizon 400 --every 50 --weighting uniform-pairs --out $B/out/cont_b${b}_s${s}_uniform.json")
  done
  st=UP2; [ $b = 2 ] && st=UQ2
  for s in 201 202 203 204; do
    jobs+=("--branch $b --seed $s --horizon 1000 --every 50 --start $st --out $B/out/cont_b${b}_s${s}_${st}.json")
  done
done
mkdir -p $B/out/logs
i=0
for a in "${jobs[@]}"; do
  i=$((i+1))
  name=$(echo "$a" | awk '{print "b"$2"_s"$4}')
  systemd-run --user --scope -q -p MemoryMax=8G $PY -B $B/cont.py $a > $B/out/logs/$name.log 2>&1 &
  while [ "$(jobs -rp | wc -l)" -ge 6 ]; do sleep 2; done
done
wait
echo "all continuations done"
