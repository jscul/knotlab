#!/bin/sh
# Run from the repository root: sh research/LAYER-SCALE-20261209-001/run.sh   (each process capped at 8 GB, 12 at a time)
D=research/LAYER-SCALE-20261209-001
PY=".venv/bin/python -B"
CAP="prlimit --as=8589934592"
mkdir -p $D/out
$PY - <<'PYEOF' > $D/out/jobs.txt
for law in ('A', 'walk'):
    seeds = open(f'research/LAYER-SCALE-20261209-001/seeds_{law}.txt').read().strip().split(',')
    k = 18 if law == 'A' else 6
    for j in range(k):
        part = seeds[j::k]
        if part:
            print('census', law, j, ','.join(part))
for h, r in (('A_s0', 200), ('A_s2', 200)):
    print('known', h, r)
for part in ('positive', 'explicit'):
    print('control', part, 'x')
for part in ('matched_holding', 'matched_none'):
    for law in ('A', 'walk'):
        print('control', part, law)
for h in ('A_s0', 'A_s2', 'A_s6', 'A_s8', 'A_s9', 'A_s10', 'A_s15', 'A_s16', 'W_s1', 'W_s3', 'W_s4', 'W_s6', 'W_s7', 'W_s8', 'W_s9', 'W_s10'):
    print('first', h)
PYEOF
xargs -P 12 -L 1 sh -c '
  case $0 in
    census) '"$CAP $PY"' '$D'/layer_census.py $1 $3 '$D'/out/census_$1_$2.json > '$D'/out/census_$1_$2.log 2>&1 ;;
    known) '"$CAP $PY"' '$D'/known_answers.py $1 $2 '$D'/out/known_$1_$2.json > '$D'/out/known_$1_$2.log 2>&1 ;;
    first) '"$CAP $PY"' '$D'/first_names.py $1 '$D'/out/first_$1.json > '$D'/out/first_$1.log 2>&1 ;;
    control) '"$CAP $PY"' '$D'/controls.py $1 '$D'/out/control_$1_$2.json $2 > '$D'/out/control_$1_$2.log 2>&1 ;;
  esac' < $D/out/jobs.txt
$PY $D/analyze_ls.py > $D/out/analyze.log 2>&1
echo "all done $(date -u)"
