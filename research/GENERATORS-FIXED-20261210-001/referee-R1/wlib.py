"""W(H): each name x a part of s names, each knot (x,y,z) all s^3 triples across its parts. Own code."""
from itertools import combinations, product
import numpy as np

def states(K, n):
    S = np.arange(1 << n, dtype=np.int64); ok = np.ones(len(S), bool)
    for a, b, c in K:
        x = (S >> a) & 1; y = (S >> b) & 1; z = (S >> c) & 1; ok &= ~((x == y) & (y == z))
    return S[ok]

def faithful(K, n):
    Ks = {tuple(sorted(k)) for k in K}; S = states(sorted(Ks), n)
    if len(S) == 0: return False
    for t in combinations(range(n), 3):
        w = ((S >> t[0]) & 1) | (((S >> t[1]) & 1) << 1) | (((S >> t[2]) & 1) << 2)
        u = np.unique(w)
        if t in Ks:
            if len(u) != 6 or 0 in u or 7 in u: return False
        elif len(u) != 8: return False
    return True

def W(K, n, s=2):
    WK = set()
    for a, b, c in K:
        for x, y, z in product(range(s), repeat=3):
            WK.add(tuple(sorted((a * s + x, b * s + y, c * s + z))))
    return sorted(WK), n * s

def three_part(K, n):
    for col in product(range(3), repeat=n - 1):
        col = (0,) + col
        if all(len({col[v] for v in k}) == 3 for k in K): return True
    return False

def can_free(K, n, x):
    """C(x): an assignment of the names other than x with every knot avoiding x not-all-equal and, for each knot
    (x, y, z), y != z."""
    for a in range(1 << n):
        if a >> x & 1: continue
        ok = True
        for k in K:
            if x in k:
                y, z = [v for v in k if v != x]
                if (a >> y & 1) == (a >> z & 1): ok = False; break
            else:
                p, q, r = k
                if (a >> p & 1) == (a >> q & 1) == (a >> r & 1): ok = False; break
        if ok: return True
    return False
