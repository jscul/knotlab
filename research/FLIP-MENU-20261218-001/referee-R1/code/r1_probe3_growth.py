"""Referee R1: exploratory (no frozen design).  Steps apart in the knot graph (knots joined when they share a name with
two or more holders) along F-or-T tapes and blind tapes, cap 3: mean steps apart over all knot pairs and the largest,
at 25, 50, 100, 200 births; seeds 1..4.  usage: python -B r1_probe3_growth.py OUT.json
"""
import sys, os, json, random
from collections import deque
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import *
from r1_probe3 import menus


def apart(s):
    g = knot_graph(s)
    tot = cnt = mx = 0
    for a in range(s.K):
        d = {a: 0}; q = deque([a])
        while q:
            u = q.popleft()
            for w in g[u]:
                if w not in d:
                    d[w] = d[u] + 1; q.append(w)
        for b, v in d.items():
            if b > a:
                tot += v; cnt += 1; mx = max(mx, v)
    return round(tot / cnt, 3), mx, cnt == s.K * (s.K - 1) // 2


marks = {25, 50, 100, 200}
res = {}
for seed in range(1, 5):
    for mode in ('FT', 'blind'):
        rng = random.Random(seed)
        s = St(3)
        row = {}
        for k in range(1, 201):
            if mode == 'FT':
                F, T = menus(s)
                adj = {n: F[n] | T[n] for n in s.live}
                elig = [n for n in sorted(s.live) if adj[n]]
                x = rng.choice(elig); y = rng.choice(sorted(adj[x]))
            else:
                live = sorted(s.live)
                x = rng.choice(live); y = rng.choice([v for v in live if v != x])
            s.birth(x, y)
            if k in marks:
                row[k] = apart(s)
        res[f'{mode} seed {seed}'] = row
        print(mode, seed, row, flush=True)
json.dump(res, open(sys.argv[1], 'w'), indent=1)
