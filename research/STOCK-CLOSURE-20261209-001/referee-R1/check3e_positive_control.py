"""Check 3e: positive control for the referee's attachability search (check3_attach.Stage): the parity-attachment study's
12-name full-class stages, whose attachable entrance pairs are known (exactly their held pairs: 32 of 66 and 30 of 66).
Run from the repository root:
  prlimit --as=8589934592 .venv/bin/python -B research/STOCK-CLOSURE-20261209-001/referee-R1/check3e_positive_control.py
"""
from collections import Counter
from itertools import combinations
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rlib as R   # noqa: E402
from check3_attach import Stage   # noqa: E402

stages = json.loads((R.ROOT / 'research/PARITY-ATTACH-20261209-001/out/stages.json').read_text())
known = {s['name']: {tuple(p) for p in s['attachable_pairs']} for s in json.loads((R.ROOT / 'research/PARITY-ATTACH-20261209-001/out/attach.json').read_text())}
for s in stages:
    if s['name'] not in known:
        continue
    st = Stage([tuple(t) for t in s['knots']])
    assert R.faithful(st.K)[0]
    held = sorted({tuple(sorted(p)) for t in st.K for p in combinations(t, 2)})
    mine = set()
    tally = Counter()
    for y, z in combinations(st.names, 2):
        if st.incidence(y, z):
            tally['incidence'] += 1; continue
        g, _ = st.grows(y, z)
        if not g:
            tally['cannot grow'] += 1; continue
        v, n, why = st.attach(y, z, 200000)
        tally[v] += 1
        if v == 'attachable':
            mine.add((y, z))
    print(s['name'], len(st.K), 'knots', len(st.names), 'names; held', len(held), '; own attachable', len(mine),
          '; equals study', mine == known[s['name']], '; equals held', mine == set(held), dict(tally), flush=True)
