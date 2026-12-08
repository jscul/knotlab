#!/bin/bash
# Black-box reruns of the frozen simulator third_sim.py on 300-birth prefixes (referee R1).
cd /home/jscul/p-vs-np-contact-first
R=research/NEIGHBOUR-THIRD-20261208-001/referee-R1
S=research/NEIGHBOUR-THIRD-20261208-001/third_sim.py
for args in "uniform bare 2" "uniform after_ten 1" "either bare 1" "either after_ten 7"; do
  set -- $args
  /usr/bin/time -f "%e s %M KB" prlimit --as=8589934592 -- timeout 1100 .venv/bin/python -B $S --third $1 --start $2 --seed $3 --births 300 $R/prefix_${1}_${2}_s$3.json
done
