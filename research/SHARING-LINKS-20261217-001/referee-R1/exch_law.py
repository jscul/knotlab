"""Tree-free check of B-iii on the law's tables: the exchange (even delta-matroid) property of the missing table,
read only from words.py.  12 names: every pair of missing words.  Larger: one X per orbit of the within-rule
permutations (the table's invariance under every exchange of two names of one rule is checked first, exactly), every Y."""
import sys, json, time, ast
import numpy as np
from rlib import law, replay, living, bitmap, groups_of, swap_ok
from states import classes


def run(pairs, all_x=False):
    t0 = time.time()
    h = replay(pairs); names = living(h); n = len(names)
    bm = bitmap(h, names).astype(bool)
    g = groups_of(names)
    sym = all(swap_ok(bm.astype(np.uint8), n, ks[0], k) for ks in g.values() for k in ks[1:])
    Hs = np.nonzero(bm)[0].astype(np.int64)
    if all_x:
        reps = Hs
    else:
        assert sym
        seen = {}
        gl = list(g.values())
        for X in Hs:
            key = tuple(sum((int(X) >> k) & 1 for k in ks) for ks in gl)
            if key not in seen:
                seen[key] = int(X)
        reps = np.array(list(seen.values()), dtype=np.int64)
    viol = 0
    for X in reps:
        X = int(X)
        N = np.zeros(n, dtype=np.int64)
        for i in range(n):
            cand = np.array([X ^ (1 << i) ^ (1 << j) for j in range(n) if j != i], dtype=np.int64)
            js = [j for j in range(n) if j != i]
            hit = bm[cand]
            N[i] = sum(1 << j for j, t in zip(js, hit) if t)
        D = Hs ^ X
        for i in range(n):
            viol += int((((D >> i) & 1).astype(bool) & ((D & N[i]) == 0)).sum())
    return dict(pairs=pairs, n=n, words=int(len(Hs)), within_rule_symmetry=sym, reps=int(len(reps)),
                pairs_tested=int(len(reps) * len(Hs)), violations=viol, seconds=round(time.time() - t0, 1))


if __name__ == '__main__':
    d = int(sys.argv[1])
    if d == 1:
        print(json.dumps(run([(1, 2)], all_x=True)), flush=True)
    hs, refused, cl = classes(d)
    for m in cl.values():
        print(json.dumps(run(m[0])), flush=True)
