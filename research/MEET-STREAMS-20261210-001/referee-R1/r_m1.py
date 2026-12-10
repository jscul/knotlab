"""Referee R1, point 2: the meeting between arms, brute force over every state. Arms A (A0, A1, x), B (B0, B1, y) in,
C (z, C1, C2) out; x=(p,q,r), y=(p,q2,r2), z=(p2,q2,r2); medium knots (p2,q,r2), (p2,q2,r). Usage: r_m1.py nA nC link"""
import sys, json
from itertools import combinations
import numpy as np

def build(n, m, form):
    names = {}
    def nm(s):
        if s not in names: names[s] = len(names)
        return names[s]
    K = set()
    def knot(*t): K.add(tuple(sorted(nm(s) for s in t)))
    def link(X, Y):
        a, b, c = X; a2, b2, c2 = Y
        if form == 'keep': knot(a, b2, c2); knot(b, a2, c2); knot(c, a2, b2)
        else: knot(b, b2, c2); knot(c, a2, c2); knot(a, a2, b2)
    A = [(f'A{i}0', f'A{i}1', f'A{i}2') for i in range(n - 1)] + [('p', 'q', 'r')]
    B = [(f'B{i}0', f'B{i}1', f'B{i}2') for i in range(n - 1)] + [('p', 'q2', 'r2')]
    C = [('p2', 'q2', 'r2')] + [(f'C{i}0', f'C{i}1', f'C{i}2') for i in range(1, m)]
    for arm in (A, B, C):
        for blk in arm:
            for s in blk: nm(s)
        for i in range(len(arm) - 1): link(arm[i], arm[i + 1])
    knot('p2', 'q', 'r2'); knot('p2', 'q2', 'r')
    tri = lambda b: tuple(sorted(nm(s) for s in b))
    return K, len(names), [tri(b) for b in A], [tri(b) for b in B], [tri(b) for b in C]

def states(K, n):
    S = np.arange(1 << n, dtype=np.int64); ok = np.ones(len(S), dtype=bool)
    for a, b, c in K:
        x = (S >> a) & 1; y = (S >> b) & 1; z = (S >> c) & 1; ok &= ~((x == y) & (y == z))
    return S[ok]

def read(K, n, S):
    implied, lost, notsix = [], [], []
    for t in combinations(range(n), 3):
        w = set(np.unique(((S >> t[0]) & 1) | (((S >> t[1]) & 1) << 1) | (((S >> t[2]) & 1) << 2)).tolist())
        if not {1, 2, 3, 4, 5, 6} <= w: lost.append(t)
        mono = 0 in w or 7 in w
        if t in K and mono: notsix.append(t)
        if t not in K and not mono: implied.append(t)
        if t not in K and mono and not (0 in w and 7 in w): notsix.append(t)
    return implied, lost, notsix

if __name__ == '__main__':
    n, m, form = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    K, N, A, B, C = build(n, m, form); S = states(K, N)
    imp, lost, bad = read(K, N, S)
    out = {'form': form, 'arms': (n, n, m), 'names': N, 'knots': len(K), 'states': len(S), 'faithful': not imp and not lost and not bad, 'runs': {}}
    for lab, seeds in (('A', [A[0]]), ('B', [B[0]]), ('A+B', [A[0], B[0]])):
        K2 = K | set(seeds); S2 = S[np.ones(len(S), bool)]
        for a, b, c in seeds:
            x = (S2 >> a) & 1; y = (S2 >> b) & 1; z = (S2 >> c) & 1; S2 = S2[~((x == y) & (y == z))]
        imp2, lost2, _ = read(K2, N, S2)
        fb = lambda arm: [b in imp2 or b in seeds for b in arm]
        out['runs'][lab] = {'states': len(S2), 'implied': len(imp2), 'lost_words': len(lost2), 'A': fb(A), 'B': fb(B), 'C': fb(C),
                            'implied_non_block': len([t for t in imp2 if t not in A + B + C])}
    print(json.dumps(out))
