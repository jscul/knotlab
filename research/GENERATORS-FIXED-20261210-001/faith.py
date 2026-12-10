"""Brute-force faithfulness for small stages (n <= 20): NAE knots, states = all assignments every knot allows."""
import numpy as np
from itertools import combinations

def states(K, n):
    S = np.arange(1 << n, dtype=np.int64)
    ok = np.ones(1 << n, dtype=bool)
    for (a, b, c) in K:
        x = (S >> a) & 1; y = (S >> b) & 1; z = (S >> c) & 1
        ok &= ~((x == y) & (y == z))
    return S[ok]

def words(St, t):
    w = np.zeros(len(St), dtype=np.int64)
    for i, v in enumerate(t):
        w |= ((St >> v) & 1) << i
    return set(np.unique(w).tolist())

def faithful(K, n, verbose=False):
    Ks = set(tuple(sorted(k)) for k in K)
    St = states(K, n)
    if len(St) == 0:
        return False, 'no state'
    bad = []
    for t in combinations(range(n), 3):
        w = words(St, t)
        if t in Ks:
            if len(w) != 6: bad.append(('knot', t, len(w)))
        elif len(w) != 8:
            bad.append(('implied' if len(w) == 6 else 'other', t, len(w)))
    return (not bad), bad[:10]

def implied(K, n):
    """Unwritten triples the knots force to six words (made knots)."""
    Ks = set(tuple(sorted(k)) for k in K)
    St = states(K, n)
    return [t for t in combinations(range(n), 3) if t not in Ks and len(words(St, t)) == 6]

def self_implying(K, n):
    """Knots implied by the other knots."""
    out = []
    for k in K:
        rest = [j for j in K if j != k]
        St = states(rest, n)
        if len(words(St, k)) == 6: out.append(tuple(k))
    return out
