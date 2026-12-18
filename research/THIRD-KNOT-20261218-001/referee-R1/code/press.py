"""Press on L1 vs L2 and on the draw: (1) L2 menu at the one incomplete tape state (tape 9, birth 4);
(2) count weights w(x,y) = number of pairs of missing words that differ exactly at x and y (a reading finer than the
menu), on equal-hank-data pairs and against d."""
import json, sys
import numpy as np
from math import comb
from eng import history_system
from grow_ref import Hist

def L2_menu(pairs):
    s = history_system(pairs, 3)
    cl = s.classes()
    res = {}
    for A, B in s.class_pairs():
        x, y = (cl[A][0], cl[A][1]) if A == B else (cl[A][0], cl[B][0])
        t = history_system(pairs + [(x, y)], 3)
        R = t.reach(t.full_counts())
        res[(A, B)] = bool(np.any(R & t.missing()))
    return s, res

def weights(s):
    """class pair -> number of unordered pairs of missing words differing exactly at a name of A and a name of B"""
    M = s.missing()
    cl = s.classes()
    out = {}
    for A, B in s.class_pairs():
        cnt = s.full_counts(); cnt[A] -= 1; cnt[B] -= 1
        mult = s.reach(cnt, weighted=True)
        hA, hB = s.hvec(A), s.hvec(B)
        hAB = tuple(a + b for a, b in zip(hA, hB))
        test = (M & s.shifted(M, hAB)).astype(np.int64) + (s.shifted(M, hA) & s.shifted(M, hB)).astype(np.int64)
        out[(A, B)] = int(np.sum(mult * test))
    return out

tape9 = [(1, 2)]
# rebuild tape 9's first three births from the referee replay
pairs = json.load(open('../out/grow_ref_cap3_pairs.json'))['9_blind'][:3]
pairs = [tuple(p) for p in pairs]
s, l2 = L2_menu(pairs)
menu, ill, tot = s.menu()
cl = s.classes()
n_ill_L2 = sum((comb(len(cl[A]), 2) if A == B else len(cl[A]) * len(cl[B])) for (A, B), ok in l2.items() if not ok)
print('tape 9 state', pairs, 'L1 illegal', ill, 'of', tot, '| L2 illegal', n_ill_L2)
print('L1-illegal class pairs and their spends:', [(A, B, (len(A) + 1 >= 3) + (len(B) + 1 >= 3)) for (A, B), ok in menu.items() if not ok])

# count weights on the smallest equal-hank-data pair (reading 1) and on a reading-2 pair
for H1, H2 in [([(1, 2), (3, 4), (5, 1), (3, 5)], [(1, 2), (3, 4), (5, 3), (1, 5)]),
               ([(1, 2), (3, 4), (1, 3), (2, 4)], [(1, 2), (3, 1), (4, 2), (3, 4)])]:
    s1, s2 = history_system(H1, 3), history_system(H2, 3)
    w1, w2 = weights(s1), weights(s2)
    assert set(w1) == set(w2)
    diff = sum(w1[k] != w2[k] for k in w1)
    vals = sorted(set(w1.values()))
    print('equal-hank pair', H1, H2, ': class pairs', len(w1), 'with different weights', diff,
          '| weight range in H1', min(vals), max(vals), 'ratio', round(max(vals) / min(vals), 4))

# weights against d at a growth state (tape 1 after 4 births) and the seed's neighbourhood
for seed, nb in [(1, 4), (2, 4), (10, 3)]:
    pp = [tuple(p) for p in json.load(open('../out/grow_ref_cap3_pairs.json'))[f'{seed}_blind'][:nb]]
    h = Hist(3)
    for x, y in pp: h.birth(x, y)
    s = history_system(pp, 3)
    w = weights(s)
    cl = s.classes()
    byd = {}
    for (A, B), v in w.items():
        x, y = (cl[A][0], cl[A][1]) if A == B else (cl[A][0], cl[B][0])
        d = h.dist(x, y)
        n = comb(len(cl[A]), 2) if A == B else len(cl[A]) * len(cl[B])
        byd.setdefault(d, []).append((v, n))
    tot_pairs = comb(len(s.avail), 2)
    summ = {d: (round(sum(v * n for v, n in L) / sum(n for v, n in L), 1), sum(n for v, n in L)) for d, L in sorted(byd.items())}
    allw = [v for L in byd.values() for v, n in L]
    print(f'tape {seed} after {nb} births: K={s.K} L={len(s.avail)}; mean weight by d (weight, name pairs):', summ,
          '| max/min', round(max(allw) / min(allw), 4))
