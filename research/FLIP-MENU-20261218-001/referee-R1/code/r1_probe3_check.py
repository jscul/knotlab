"""Referee R1: check of the probe's rule T against the exact table (count engine, odd rule): on the first births of
two F-or-T tapes, for every triple of available holder classes (one name each), flipping the three names keeps the
table exactly when s(x) + s(y) + s(z) = 0 (spans).  usage: python -B r1_probe3_check.py
"""
import sys, os, json, random
from itertools import combinations_with_replacement, product
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import *
from engine import _chi
from r1_probe3 import menus

O = {1, 3, 5, 7}


def triple_keeps(t, i, j, k):
    hs = [t.av[a][2] for a in (i, j, k)]
    minus = {}
    for a in (i, j, k):
        minus[a] = minus.get(a, 0) + 1
    if any(len(t.av[a][1]) < m for a, m in minus.items()):
        return None
    tot = [sum(h[q] for h in hs) for q in range(t.K)]
    region = [t.n[q] + 1 - tot[q] for q in range(t.K)]
    P = t.achievable(minus)[tuple(slice(0, r) for r in region)]
    for bits in product((0, 1), repeat=3):
        off = [sum(b * h[q] for b, h in zip(bits, hs)) for q in range(t.K)]
        off2 = [sum((1 - b) * h[q] for b, h in zip(bits, hs)) for q in range(t.K)]
        if np.any(P & (t._view(off, region) ^ t._view(off2, region))):
            return False
    return True


agree = bad = 0
for seed in (1, 2):
    rng = random.Random(seed)
    s = St(3)
    for k in range(6):
        t = Table(s, O)
        sp = Span(s)
        key = [sp.canon(_chi(h)) for h, ns, hv in t.av]
        for i, j, l in combinations_with_replacement(range(len(t.av)), 3):
            r = triple_keeps(t, i, j, l)
            if r is None:
                continue
            if r == ((key[i] ^ key[j] ^ key[l]) == 0):
                agree += 1
            else:
                bad += 1
        F, T = menus(s)
        adj = {n: F[n] | T[n] for n in s.live}
        elig = [n for n in sorted(s.live) if adj[n]]
        x = rng.choice(elig); y = rng.choice(sorted(adj[x]))
        s.birth(x, y)
print(json.dumps(dict(class_triples_agree=agree, disagree=bad)))
