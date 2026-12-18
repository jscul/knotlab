"""Claim 2 recomputed with the referee's engine: predictions 1, 2, 4, 5 (and what 'rule {1} sees each linked pair' could mean)."""
import sys, os, itertools
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from eng import St, SEED, legal, wmask, is_knot, FULL, wset, knot_canon, general_canon

KN = [w for w in range(1, FULL) if is_knot(w)]
print('knot rules', len(KN))
seed_legal = [w for w in KN if legal(~SEED.allowed_direct(w), SEED.l)[0, 0]]
print('with a legal pair at the seed', len(seed_legal), '| without:', [wset(w) for w in KN if w not in seed_legal])
one = SEED.pay(0, 0)
ne = [w for w in KN if (~one.allowed_direct(w)).any()]
two = lambda w: any(b - a == 2 for a in range(9) for b in range(9) if not w >> a & 1 and not w >> b & 1)
print('nonempty after one payment', len(ne), '| equals "two missing counts differ by two":', set(ne) == {w for w in KN if two(w)})
# also: is the one-payment pair legal at the seed for those rules (growth needs both)?
print('nonempty after one AND seed pair legal', len([w for w in ne if w in seed_legal]))
d3 = SEED.pay(0, 0).pay(0, 1).pay(0, 2)       # draw 3: (3,6) (2,12) (18,4)
d4 = SEED.pay(0, 0).pay(1, 1).pay(0, 2)       # draw 4: (4,2) (10,11) (1,16)
print('draw 3', d3.l, d3.links, '| draw 4', d4.l, d4.links)
# relabel draw 4 so that its links read 01 01 02 02 13 23
tgt = sorted([(0, 1), (0, 1), (0, 2), (0, 2), (1, 3), (2, 3)])
for p in itertools.permutations(range(4)):
    if sorted(tuple(sorted((p[a], p[b]))) for a, b in d4.links) == tgt:
        break
D4 = [tuple(d[p.index(i)] for i in range(4)) for d in d4.D.tolist()]
D3 = [tuple(d) for d in d3.D.tolist()]
print('draw 4 relabelled by', p, ': d0+d3 == d1+d2 always:', all(d[0] + d[3] == d[1] + d[2] for d in D4), '| (2,0,2,0) in draw 4:', (2, 0, 2, 0) in D4)
print('draw 3: (1,0,0,1) in D:', (1, 0, 0, 1) in D3, '| (2,0,2,0) in D:', (2, 0, 2, 0) in D3)
# is (2,0,2,0) in draw 3 under any relabelling preserving its living counts?
print('draw 3, any relabelling keeping living counts, contains (2,0,2,0):',
      any(tuple(d[q.index(i)] for i in range(4)) == (2, 0, 2, 0) for q in itertools.permutations(range(4)) if all(d3.l[q[i]] == d3.l[i] for i in range(4)) for d in D3))
for name, ws in (('{1}', [1]), ('{2}', [2]), ('{4}', [4]), ('odd', [1, 3, 5, 7]), ('even', [0, 2, 4, 6, 8]), ('W0', [0, 1, 3, 5, 7, 8])):
    w = wmask(ws)
    m3, m4 = ~d3.allowed_direct(w), ~d4.allowed_direct(w)
    sk = knot_canon(m3, d3.l) != knot_canon(m4, d4.l)
    sg = general_canon(m3, d3.l) != general_canon(m4, d4.l)
    l3, l4 = legal(m3, d3.l), legal(m4, d4.l)
    lk3 = {tuple(sorted(x)) for x in d3.links}; lk4 = {tuple(sorted(x)) for x in d4.links}
    pairs3 = {(a, b) for a in range(4) for b in range(a + 1, 4) if l3[a, b]}
    pairs4 = {(a, b) for a in range(4) for b in range(a + 1, 4) if l4[a, b]}
    print(f'rule {name}: separates (knot renamings) {sk}, (every renaming) {sg} | legal knot pairs d3 {sorted(pairs3)} (linked {sorted(lk3)}) | d4 {sorted(pairs4)} (linked {sorted(lk4)})')
