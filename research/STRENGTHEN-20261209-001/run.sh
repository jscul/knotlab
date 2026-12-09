#!/bin/sh
# Run from the repository root: sh research/STRENGTHEN-20261209-001/run.sh   (each process capped at 8 GB, 12 at a time)
D=research/STRENGTHEN-20261209-001
PY=".venv/bin/python -B"
CAP="prlimit --as=8589934592"
mkdir -p $D/out
$PY - <<'PYEOF' > $D/out/jobs.txt
import json, glob
for law in ('A', 'walk'):
    seeds = open(f'research/LAYER-SCALE-20261209-001/seeds_{law}.txt').read().strip().split(',')
    k = 8 if law == 'A' else 3
    for j in range(k):
        part = seeds[j::k]
        print('kinds', law, j, ','.join(part))
        print('sample', law, j, ','.join(part))
    fw = sorted({str(r['seed']) for f in glob.glob(f'research/LAYER-SCALE-20261209-001/out/census_{law}_*.json')
                 for r in json.load(open(f)) if r['sets']})
    if fw:
        print('forward', law, 0, ','.join(fw))
PYEOF
xargs -P 12 -L 1 sh -c ''"$CAP $PY"' '$D'/trajectory.py $0 $1 $3 '$D'/out/$0_$1_$2.json > '$D'/out/$0_$1_$2.log 2>&1' < $D/out/jobs.txt
$PY $D/analyze_st.py > $D/out/analyze.log 2>&1
echo "all done $(date -u)"
