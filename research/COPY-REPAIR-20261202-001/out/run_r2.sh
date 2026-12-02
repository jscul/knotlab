#!/usr/bin/env bash
cd /home/jscul/p-vs-np-contact-first/research/COPY-REPAIR-20261202-001
export OMP_NUM_THREADS=1
for g in strict notower least8 founder spare30; do for a in A B; do
  ../../.venv/bin/python -B batch.py $g $a 2 10 8 > out/logs/batch_${g}_${a}_r2.log 2>&1
done; done
echo done > out/logs/r2.done
