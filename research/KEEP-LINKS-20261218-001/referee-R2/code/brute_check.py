"""Claim 1, independent of every engine: brute-force tables from the definition, against allowed_bdd.Engine.

For a history (payments (x, y) in the law's numbering), every knot's eight places are its two spent names and six fresh
ones (the seed: names 1..8).  A living word is allowed when some setting of the spent names puts every knot's count in W.
Also checks: legality (two missing words differ exactly at the pair) == the next missing table is nonempty, per knot pair.
"""
import sys, os, json, random, itertools
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from allowed_bdd import Engine

RULES = [(0,1,3,5,7,8), (0,1,3,5,7), (1,3,5,7,8), (0,2,4,6,7), (0,2,4,6,7,8), (1,2,4,6,8), (0,1,2,4,6,8),
         (1,3,5,7), (0,2,4,6,8), (0,2,3,5,7)]


def brute(W, pays):
    knots = [list(range(1, 9))]
    nxt = 9
    spent = set()
    for (x, y) in pays:
        knots.append([x, y] + list(range(nxt, nxt + 6))); nxt += 6
        spent |= {x, y}
    allnames = list(range(1, nxt))
    living = [z for z in allnames if z not in spent]
    sp = sorted(spent)
    nl, ns = len(living), len(sp)
    pos = {z: ('l', i) for i, z in enumerate(living)}
    pos.update({z: ('s', i) for i, z in enumerate(sp)})
    L = np.arange(2 ** nl, dtype=np.int64)[:, None]
    S = np.arange(2 ** ns, dtype=np.int64)[None, :]
    ok = np.ones((2 ** nl, 2 ** ns), dtype=bool)
    Wm = np.zeros(9, dtype=bool); Wm[list(W)] = True
    for K in knots:
        cnt = np.zeros((2 ** nl, 2 ** ns), dtype=np.int8)
        for z in K:
            t, i = pos[z]
            cnt += ((L >> i) & 1).astype(np.int8) if t == 'l' else ((S >> i) & 1).astype(np.int8)
        ok &= Wm[cnt]
    return living, ok.any(axis=1)


def table_of(E, A, living):
    out = np.zeros(2 ** len(living), dtype=bool)
    idx = {z: i for i, z in enumerate(living)}
    for w in range(2 ** len(living)):
        u = A
        while u >= 2:
            u = E.hi[u] if (w >> idx[E.var[u]]) & 1 else E.lo[u]
        out[w] = bool(u)
    return out


def bdd_state(W, pays):
    E = Engine(W)
    A = E.seed(list(range(1, 9))); nxt = 9
    for x, y in pays:
        A = E.pay(A, x, y, list(range(nxt, nxt + 6))); nxt += 6
    return E, A


def legal_brute(allowed, living, x, y):
    miss = ~allowed
    ix, iy = living.index(x), living.index(y)
    w = np.arange(len(miss))
    rest = w[((w >> ix) & 1 == 0) & ((w >> iy) & 1 == 0)]
    m = lambda bx, by: miss[rest | (bx << ix) | (by << iy)]
    return bool((m(0, 0) & m(1, 1)).any() or (m(0, 1) & m(1, 0)).any())


def random_history(rng, p):
    living = list(range(1, 9)); nxt = 9; pays = []
    for _ in range(p):
        x, y = rng.sample(living, 2)
        pays.append((x, y)); living.remove(x); living.remove(y)
        living += list(range(nxt, nxt + 6)); nxt += 6
    return pays


rng = random.Random(7)
bad_tab = bad_leg = bad_iff = n_tab = n_leg = 0
for W in RULES:
    hist = [[]] + [random_history(rng, 1) for _ in range(4)] + [random_history(rng, 2) for _ in range(6)] + [random_history(rng, 3) for _ in range(1)]
    for pays in hist:
        living, allowed = brute(W, pays)
        E, A = bdd_state(W, pays)
        n_tab += 1
        if not np.array_equal(allowed, table_of(E, A, living)):
            bad_tab += 1
        # legality per pair of living names, and legality == nonempty next missing table
        nxt = 9 + 6 * len(pays)
        for x, y in itertools.combinations(living, 2):
            lb = legal_brute(allowed, living, x, y)
            le = E.legal_pair(A, x, y)
            nonempty = E.pay(A, x, y, list(range(nxt, nxt + 6))) != 1
            n_leg += 1
            bad_leg += (lb != le)
            bad_iff += (lb != nonempty)
    print(json.dumps(dict(W=W, tables=len(hist))), flush=True)
print(json.dumps(dict(tables_checked=n_tab, table_mismatches=bad_tab, pairs_checked=n_leg, legality_mismatches=bad_leg,
                      legal_vs_nonempty_mismatches=bad_iff)))
