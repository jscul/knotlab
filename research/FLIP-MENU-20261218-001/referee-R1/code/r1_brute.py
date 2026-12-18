"""Referee R1: the count engine (engine.py) against brute force (every word on the available names, every assignment
of the spent names) on the canonical W0/L1 states with at most MAXL available names, under the odd rule and W0:
missing-word counts, the flip menu name pair by name pair, and L1.  usage: python -B r1_brute.py MAXL OUT.json
"""
import sys, os, json, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import *

MAXL = int(sys.argv[1])
O = {1, 3, 5, 7}; W0 = {0, 1, 3, 5, 7, 8}


def brute_allowed(s, W):
    live = sorted(s.live); spent = sorted(n for n in s.holders if n not in s.live)
    L = len(live)
    idx = np.arange(1 << L, dtype=np.int64)
    bits = {n: ((idx >> j) & 1).astype(np.int8) for j, n in enumerate(live)}
    knots = defaultdict(list)
    for n, hs in s.holders.items():
        for k in hs:
            knots[k].append(n)
    ok = np.zeros(1 << L, dtype=bool)
    Wa = np.array([i in W for i in range(9)])
    for a in range(1 << len(spent)):
        sv = {n: (a >> j) & 1 for j, n in enumerate(spent)}
        good = np.ones(1 << L, dtype=bool)
        for k, ns in knots.items():
            cnt = np.zeros(1 << L, dtype=np.int8) + sum(sv[n] for n in ns if n in sv)
            for n in ns:
                if n in bits:
                    cnt = cnt + bits[n]
            good &= Wa[cnt]
        ok |= good
    return live, ok


from collections import defaultdict
states = []


def visit_w0(s, depth=3):
    states.append(s)
    if len(s.pairs) == depth:
        return
    m, _ = Table(s, W0).flip_menu(want_l1=True)
    for x, y in canonical_children(s, lambda i, j: m[(i, j)][1]):
        visit_w0(s.copy().birth(x, y), depth)


visit_w0(St(3))
t0 = time.time()
res = dict(states=0, mismatches=[])
for s in states:
    if len(s.live) > MAXL:
        continue
    res['states'] += 1
    for name, W in (('odd', O), ('W0', W0)):
        live, ok = brute_allowed(s, W)
        idx = np.arange(1 << len(live), dtype=np.int64)
        t = Table(s, W)
        if (1 << len(live)) - int(ok.sum()) != t.missing_count():
            res['mismatches'].append(dict(pairs=s.pairs, rule=name, what='count'))
        m, dep = t.flip_menu(want_l1=True)
        av = s.classes(True)
        pos = {n: j for j, n in enumerate(live)}
        for (i, j), (f, l1) in m.items():
            x = av[i][1][0]; y = av[i][1][1] if i == j else av[j][1][0]
            z = (1 << pos[x]) | (1 << pos[y])
            dbl = np.array_equal(ok, ok[idx ^ z])
            sx = not np.array_equal(ok, ok[idx ^ (1 << pos[x])])
            sy = not np.array_equal(ok, ok[idx ^ (1 << pos[y])])
            bf = dbl and sx and sy
            miss = ~ok
            bl1 = bool(np.any(miss & miss[idx ^ z]))
            if bf != f or bl1 != l1:
                res['mismatches'].append(dict(pairs=s.pairs, rule=name, classes=[av[i][0], av[j][0]], F=[f, bf], L1=[l1, bl1]))
            res[f'{name} class pairs checked'] = res.get(f'{name} class pairs checked', 0) + 1
res['seconds'] = round(time.time() - t0, 1)
json.dump(res, open(sys.argv[2], 'w'), indent=1)
print(json.dumps(res, indent=1))
