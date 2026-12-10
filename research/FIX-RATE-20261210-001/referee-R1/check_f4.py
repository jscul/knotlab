"""Referee R1, items 1 and 4: is F4 the top four by exact single-name i among a wide set of names (not only the
sampled candidates), and the flip-pair share, with the referee's own reader on the final 1,200-name stage.
Usage (repository root): .venv/bin/python -B research/FIX-RATE-20261210-001/referee-R1/check_f4.py KEY
Writes referee-R1/f4_<key>.json."""
from math import log2
from pathlib import Path
import json
import random
import sys
import time

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import r1_reader as RR   # noqa: E402

ROOT = HERE.parents[2]
key = sys.argv[1]
t0 = time.time()
h, start, acc = RR.load(ROOT / f'research/LATE-KINDS-20261209-001/histories/{key}.json.gz')
law = RR.names_prefix(start + acc, 1200)
stored = json.loads((HERE.parent / 'out' / f'f_{key}.json').read_text())
F4 = stored['F']['F4']
st = RR.Stage(law)
R = st.R()
names = sorted(st.names - set(RR.S))
old = [v for v in names if v < 200]
rng = random.Random(12345)
young = rng.sample([v for v in names if v >= 200], 60)
ex = {}
for v in old + young:
    Bp, J = st.joint([v])
    nJ = sum(len(x) for x in J.values())
    ex[v] = log2(len(R)) + log2(len(J)) - log2(nJ)
rank = sorted(ex, key=lambda v: (-ex[v], v))
print(key, 'top 12 exact i among', len(ex), 'names:', [(v, round(ex[v], 4)) for v in rank[:12]], round(time.time() - t0, 1), flush=True)
print('stored F4', F4, 'mine', rank[:4], "stored F4'", stored['F']["F4'"], 'mine', rank[4:8], flush=True)
print('young max i', round(max(ex[v] for v in young), 4), flush=True)
# flip pairs with the referee's joint table
Bp, J = st.joint(F4)
st.close()
pos = {}
for c, (b, ws) in enumerate(J.items()):
    for w in ws:
        pos.setdefault(int(w), set()).add(c)
pairs = dis = 0
for w, cs in pos.items():
    for j in range(16):
        u = w ^ (1 << j)
        if u > w and u in pos:
            pairs += 1
            dis += not (cs & pos[u])
print('flip pairs', pairs, 'disjoint', dis, 'stored', stored['flip_pairs'], stored['flip_pairs_disjoint_F4'], round(time.time() - t0, 1), flush=True)
out = {'key': key, 'exact_i': ex, 'rank_top12': rank[:12], 'stored_F4': F4, 'stored_F4p': stored['F']["F4'"],
       'flip_pairs': pairs, 'flip_disjoint': dis}
(HERE / f'f4_{key}.json').write_text(json.dumps(out) + '\n')
