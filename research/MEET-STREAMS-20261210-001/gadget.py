"""Meeting gadget pilot: three fuse arms joined by a Pasch half.
Fuse link between consecutive blocks (a,b,c) -> (a',b',c'): knots (b,b',c'), (c,a',c'), (a,a',b'); then
'block i+1 one-colour => block i one-colour', so a knot on block 0's triple forbids one-colour on every later block.
Arm A: blocks A0..A_{n-1}, last block a* = (p,q,r). Arm B: B0..B_{n-1}, last b* = (p,q',r') (shares p with a*).
Gadget: medium knots (p',q,r'), (p',q',r); with a* and b* as knots, {a*, b*, (p',q,r'), (p',q',r)} is a Pasch half,
whose other half holds c0 = (p',q',r'). Arm C starts at c0 and continues by fuse links."""
import sys
from itertools import combinations
import numpy as np

def build(n=3, m=3, keep=False):
    names = {}
    def nm(x):
        if x not in names: names[x] = len(names)
        return names[x]
    K = set()
    def link(B1, B2):
        a, b, c = B1; a2, b2, c2 = B2
        ks = ((a, b2, c2), (b, a2, c2), (c, a2, b2)) if keep else ((b, b2, c2), (c, a2, c2), (a, a2, b2))
        for k in ks: K.add(tuple(sorted(nm(x) for x in k)))
    A = [(f'A{i}a', f'A{i}b', f'A{i}c') for i in range(n - 1)] + [('p', 'q', 'r')]
    B = [(f'B{i}a', f'B{i}b', f'B{i}c') for i in range(n - 1)] + [('p', "q'", "r'")]
    C = [("p'", "q'", "r'")] + [(f'C{i}a', f'C{i}b', f'C{i}c') for i in range(1, m)]
    for arm in (A, B, C):
        for blk in arm:
            for x in blk: nm(x)
        for i in range(len(arm) - 1): link(arm[i], arm[i + 1])
    for k in (("p'", 'q', "r'"), ("p'", "q'", 'r')): K.add(tuple(sorted(nm(x) for x in k)))
    tri = lambda blk: tuple(sorted(nm(x) for x in blk))
    return sorted(K), len(names), [tri(b) for b in A], [tri(b) for b in B], [tri(b) for b in C], names

def states(K, n):
    S = np.arange(1 << n, dtype=np.int64); ok = np.ones(len(S), dtype=bool)
    for a, b, c in K:
        x = (S >> a) & 1; y = (S >> b) & 1; z = (S >> c) & 1
        ok &= ~((x == y) & (y == z))
    return S[ok]

def read(K, n, S=None):
    if S is None: S = states(K, n)
    Ks = set(K); T = list(combinations(range(n), 3))
    implied, lost = [], []
    for t in T:
        w = np.unique(((S >> t[0]) & 1) | (((S >> t[1]) & 1) << 1) | (((S >> t[2]) & 1) << 2))
        ws = set(w.tolist())
        if not {1, 2, 3, 4, 5, 6} <= ws: lost.append(t)
        if t not in Ks and 0 not in ws and 7 not in ws: implied.append(t)
    return implied, lost, len(S)

if __name__ == '__main__':
    n, m = int(sys.argv[1]), int(sys.argv[2]); keep = len(sys.argv) > 3 and sys.argv[3] == 'keep'
    K, N, A, B, C, names = build(n, m, keep)
    print('link:', 'place-keeping (as bounce.py)' if keep else 'rotating (the fuse of GENERATORS-FIXED)')
    print('names', N, 'knots', len(K))
    imp, lost, ns = read(K, N); print('medium: states', ns, 'implied', imp, 'lost words', len(lost))
    for lab, seeds in (('A', [A[0]]), ('B', [B[0]]), ('A+B', [A[0], B[0]])):
        imp, lost, ns = read(K + seeds, N)
        blocks = {'A': [b in imp or b in seeds for b in A], 'B': [b in imp or b in seeds for b in B], 'C': [b in imp for b in C]}
        print(lab, 'states', ns, 'implied', len(imp), 'lost words', len(lost), 'block triples implied:', blocks)
