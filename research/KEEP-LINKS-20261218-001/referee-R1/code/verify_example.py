"""The depth-5 labeled example at word level and in the law itself.
A = seed pairs three times, then (seed, knot 1), then (seed, knot 2);  B = the same with the last two swapped."""
import sys, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from eng import St, SEED, legal, wmask, wset
from words_engine import WState

W0 = wmask([0, 1, 3, 5, 7, 8]); W = wmask([0, 1, 3, 5, 7])
A = [(0, 0), (0, 0), (0, 0), (0, 1), (0, 2)]
B = [(0, 0), (0, 0), (0, 0), (0, 2), (0, 1)]

# 1. the law itself (words.py) for W0: names 1..8 seed, 9..14 knot 1, 15..20 knot 2, 21..26 knot 3, ...
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'COMBINE-AGAIN-20261215-001'))
import words as law
sys.setrecursionlimit(100000)
def law_run(pairs):
    h = law.seed()
    for k, p in enumerate(pairs):
        h = law.pay(h, p[0], p[1], 9 + 6 * k)
        assert h
    return h
hA = law_run([(1, 2), (3, 4), (5, 6), (7, 9), (8, 15)])
hB = law_run([(1, 2), (3, 4), (5, 6), (7, 15), (8, 9)])
print('law W0: living names equal', sorted(law.labels(hA)) == sorted(law.labels(hB)), '| same decision-diagram node:', hA == hB)
adjA = law.menu(hA)[0]; adjB = law.menu(hB)[0]
print('law W0: menus equal', adjA == adjB)

# 2. word level, W0 and W
def word_table(Wm, pairs):
    ws = WState(Wm)
    for a, b in pairs:
        ia = [i for i, (k, _) in enumerate(ws.names) if k == a]
        ib = [i for i, (k, _) in enumerate(ws.names) if k == b]
        x = ia[0]; y = ib[1] if a == b else ib[0]
        ws.pay(x, y)
    order = sorted(range(len(ws.names)), key=lambda i: ws.names[i])
    return [ws.names[i] for i in order], np.ascontiguousarray(np.transpose(ws.A, order))

for name, Wm in (('W0', W0), ('W={0,1,3,5,7}', W)):
    nA, TA = word_table(Wm, A)
    nB, TB = word_table(Wm, B)
    print(name, 'word level: same names', nA == nB, '| tables equal', bool(np.array_equal(TA, TB)),
          '| missing words', int((~TA).sum()), int((~TB).sum()), flush=True)
    del TA, TB

# 3. count level: where the W tables differ, and legal pairs / chances
def st_of(pairs):
    s = SEED
    for a, b in pairs:
        s = s.pay(a, b)
    return s
sA, sB = st_of(A), st_of(B)
print('living', sA.l, sB.l, '| links A', sA.links, '| links B', sB.links)
for name, Wm in (('W0', W0), ('W', W)):
    mA = ~sA.allowed_direct(Wm); mB = ~sB.allowed_direct(Wm)
    diff = np.argwhere(mA != mB)
    print(name, 'count vectors missing', int(mA.sum()), int(mB.sum()), '| differing count vectors', len(diff), diff[:6].tolist())
    for lab, s, m in (('A', sA, mA), ('B', sB, mB)):
        lg = legal(m, s.l)
        R = s.R
        deg = [sum(s.l[b] - (b == a) for b in range(R) if lg[a, b]) for a in range(R)]
        n = sum(s.l[a] for a in range(R) if deg[a] > 0)
        print('   ', lab, 'legal knot pairs', np.argwhere(np.triu(lg)).tolist(), 'partners per name', deg, 'n', n)
