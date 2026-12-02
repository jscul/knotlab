#!/usr/bin/env bash
cd /home/jscul/p-vs-np-contact-first/research/COPY-REPAIR-20261202-001
export OMP_NUM_THREADS=1
P=../../.venv/bin/python
run() { $P -B repair.py $1 $2 3 $3 > out/logs/r3_${1/:/}_${2}_s$3.log 2>&1; }
run cls:89 A 8 & run cls:106 A 6 & run cls:106 A 7 & run cls:106 A 8 & run cls:106 A 9 &
run cls:106 B 7 & run cls:106 B 8 & run cls:106 B 9 & run cls:1101 B 4 &
run P6-3 B 3 & run P6-3 B 6 & run Q4 B 1 & run cls:234 A 4 & run cls:234 B 4 & run cls:234 B 8 &
wait
echo done > out/logs/r3.done
