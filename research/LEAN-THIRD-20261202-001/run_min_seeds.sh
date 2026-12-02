#!/bin/bash
cd /home/jscul/p-vs-np-contact-first/research/LEAN-THIRD-20261202-001
for s in 1 2 3; do
  for seed in 1 2 3 4 5; do
    echo "out/third3_joint_$s.json $seed"
  done
done | xargs -P 5 -n 2 sh -c 'timeout 1800 ../../.venv/bin/python -B minimize.py "$0" "$1" > out/min_$(basename $0 .json)_$1.log 2>&1'
