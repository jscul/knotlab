"""Definitions check: across divisions that are unions of whole rule groups, compare the rank of (a) the missing
table (exact), (b) the allowed table (exact), (c) the table of witness counts (number of settings of the spent names
that satisfy every rule; rank mod two primes, a lower bound for the rank over Q, capped at 9)."""
import sys, itertools, json, ast
import numpy as np
from rlib import law, replay, living, bitmap, law_net
from divs import full_table, bareiss_rank
from divs_sym import fast_dedupe


def rank_mod(M, p, cap=9):
    A = (M.astype(np.int64) % p).copy()
    r = 0
    R, C = A.shape
    for c in range(C):
        piv = np.nonzero(A[r:, c])[0]
        if len(piv) == 0:
            continue
        i = r + piv[0]
        A[[r, i]] = A[[i, r]]
        A[r] = (A[r] * pow(int(A[r, c]), p - 2, p)) % p
        f = A[:, c].copy(); f[r] = 0
        A = (A - (f[:, None] * A[r][None, :]) % p) % p
        r += 1
        if r > cap or r == R:
            break
    return r


def counts(pairs, h, names):
    n = len(names)
    R = len(pairs) + 1
    members = [list(range(1, 9))] + [[x, y] + list(range(9 + 6 * (k - 1), 15 + 6 * (k - 1))) for k, (x, y) in enumerate(pairs, 1)]
    spent = sorted({z for p in pairs for z in p})
    pos = {x: k for k, x in enumerate(names)}
    W = np.arange(1 << n, dtype=np.int64)
    expw = []
    for v in range(R):
        m = sum(1 << pos[x] for x in members[v] if x in pos)
        expw.append(np.bitwise_count((W & m).astype(np.uint64)).astype(np.int64))
    cnt = np.zeros(1 << n, dtype=np.int64)
    for hv in range(1 << len(spent)):
        val = {z: (hv >> i) & 1 for i, z in enumerate(spent)}
        ok = np.ones(1 << n, dtype=bool)
        for v in range(R):
            wt = expw[v] + sum(val[z] for z in members[v] if z in val)
            ok &= (wt % 2 == 1) | (wt == 0) | (wt == 8)
        cnt += ok
    return cnt


if __name__ == '__main__':
    pairs = ast.literal_eval(sys.argv[1])
    h = replay(pairs); names = living(h); n = len(names)
    bm = bitmap(h, names)
    cnt = counts(pairs, h, names)
    assert ((cnt == 0) == (bm == 1)).all(), 'counts disagree with the missing table'
    net = law_net(pairs, h)
    groups = {v: [names.index(x) for x in net.exposed[v]] for v in range(net.R) if net.exposed[v]}
    rules = sorted(groups)
    out = []
    for r in range(1, len(rules)):
        for G in itertools.combinations(rules, r):
            D = sum(1 << k for v in G for k in groups[v])
            if D >> (n - 1) & 1:
                continue
            rm = bareiss_rank(fast_dedupe(full_table(bm, n, D)), 9)
            ra = bareiss_rank(fast_dedupe(full_table((1 - bm).astype(np.uint8), n, D)), 9)
            C = full_table(cnt, n, D)
            C = np.unique(np.unique(C, axis=0), axis=1)
            rc = max(rank_mod(C, 2147483629), rank_mod(C, 2147483587))
            out.append(dict(rules=list(G), missing=rm, allowed=ra, counts_lower_bound=rc))
    print(json.dumps(dict(pairs=pairs, n=n, max_count=int(cnt.max()), divisions=out)))
