#!/bin/sh
# Run from the repository root under a systemd user unit (MemoryMax 48G): sh research/LATE-KINDS-20261209-001/run.sh
# Each job grows one history (unless already grown) and reads it; 18 at a time, each process capped at 6 GB.
# Big arms grow until 1,201 names (cap 6,000 births); the small law-A arm until 301 names (cap 1,500 births).
# The 32 big law-A histories and 9 walk-law histories were grown before the freeze by grow_all.sh (none read then).
D=research/LATE-KINDS-20261209-001
PY=".venv/bin/python -B"
CAP="prlimit --as=6442450944"
mkdir -p $D/out $D/histories
$PY - <<'PYEOF' > $D/out/jobs.txt
import json
seeds = json.load(open('research/LATE-KINDS-20261209-001/seeds.json'))
jobs = []
for arm, sample, births, target, sizes, two in (('A', 'big', 6000, 1201, '150,300,600,1200', '150,300,600,1200'),
                                                ('W', 'big', 6000, 1201, '150,300,600,1200', '150,300,600,1200'),
                                                ('T', 'big', 6000, 1201, '150,300,600,1200', '150,300,600,1200'),
                                                ('D', 'big', 6000, 1201, '150,300,600,1200', '150,300,600,1200'),
                                                ('A', 'small', 1500, 301, '150,300', '150')):
    for sd in seeds[f'{arm}_{sample}']:
        jobs.append((arm, sample, sd, births, target, sizes, two))
for j in jobs:
    print(*j)
PYEOF
xargs -P 18 -L 1 sh -c '
  H='$D'/histories/$0_$2.json.gz
  [ -s $H ] || '"$CAP $PY"' '$D'/grow.py $0 $2 $3 $H $4 > '$D'/out/grow_$0_$2.log 2>&1
  [ -s '$D'/out/read_$1_$0_$2.json ] || '"$CAP $PY"' '$D'/late_read.py $H '$D'/out/read_$1_$0_$2.json $5 $6 > '$D'/out/read_$1_$0_$2.log 2>&1
' < $D/out/jobs.txt
$CAP $PY $D/known_answers.py > $D/out/known_answers.log 2>&1
$PY $D/analyze_lk.py > $D/out/analyze.log 2>&1
echo "all done $(date -u)" > $D/out/done.txt
