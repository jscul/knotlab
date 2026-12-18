import sys, time, random
sys.path.insert(0, '.')
from reflib import *
# 1. the four forcing cases and the empty cases, from the knot table alone (all (l, d, mask) with l + sum m = 8)
print('l d mask -> allowed y rows (forced bits)')
for l in range(0, 4):
    for d in range(1, 5):
        for mask in itertools.product((0, 1), repeat=d):
            if (l + sum(mask)) % 2:          # sum m = 8 - l, so |mask| has parity of l
                continue
            if 8 - l < d:
                continue
            tab = ktable(l, mask)
            rows = sorted(tab)
            forced = [(p, rows[0][p]) for p in range(d) if rows and len({r[p] for r in rows}) == 1]
            if len(rows) < 2 ** d:
                print(l, d, mask, 'rows', len(rows), 'of', 2 ** d, 'EMPTY' if not rows else '', 'forced', forced)
# 2. sum-product vs brute force on random small knot networks
rng = random.Random(7)
bad = 0; n = 0
for t in range(3000):
    K = rng.randint(1, 7)
    living = [8]; kp = []
    ok = True
    for k in range(1, K + 1):
        cand = [v for v in range(k) if living[v] > 0]
        a = rng.choice(cand); living[a] -= 1
        cand = [v for v in range(k) if living[v] > 0]
        if not cand: ok = False; break
        b = rng.choice(cand); living[b] -= 1
        living.append(6); kp.append((a, b))
    if not ok: continue
    lv, links = knot_net(kp)
    T = Tree(lv, links)
    if len(T.inc) > 16: continue
    a = exact_count(T); b = brute_count(T)
    c, dom, info = gac(T)
    n += 1; bad += (a != b) + ((a > 0) != c)
print('sum-product vs brute, gac vs exact on', n, 'random small networks: bad', bad)
