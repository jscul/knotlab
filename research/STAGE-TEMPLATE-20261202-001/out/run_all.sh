#!/usr/bin/env bash
cd /home/jscul/p-vs-np-contact-first/research/STAGE-TEMPLATE-20261202-001
export OMP_NUM_THREADS=1
P=../../.venv/bin/python
r() { $P -B template.py "$@" > out/logs/$(echo "$@" | tr ' ' '_').log 2>&1; }
# the no-template baseline in the same code, then the strict templates, then the controls
for p in P6 F5; do for a in G B; do r $p 2 $a own 500 10 --empty; done; done
for p in P6 S6 F5 C7; do for a in G B; do r $p 2 $a own 500 10; done; done
for p in P6-3 P6+ T7 N7; do for a in G B; do r $p 2 $a own 200 10; done; done
# scaffolds: the kept law, the template's height
for p in P6 F5; do for k in zero none; do r $p 2 G $k 200 10; done; done
r P6 3 G own 40 10
r F5 3 G own 40 10
# added after the first summary: the no-template runs for the other patterns, N7's kept-law variants, the hub check
for p in S6 C7; do for a in G B; do r $p 2 $a own 500 10 --empty; done; done
for p in N7 T7; do for a in G B; do r $p 2 $a own 200 10 --empty; done; done
for k in zero none; do r N7 2 G $k 200 10; done
$P -B out/n7_hub.py > out/logs/n7_hub.log 2>&1
echo done > out/logs/all.done
