"""Referee engine 4: the full missing table on individually named names as a numpy
boolean array (one axis per name, no group symmetry assumed). Feasible to ~24 names.
Used to check the seed-control finding of claim 7 independently."""
import numpy as np
import sys


class S:
    def __init__(self, names, M, nxt, q):
        self.names, self.M, self.nxt, self.q = list(names), M, nxt, q

    def cof(self, i, j):
        a, b = self.names.index(i), self.names.index(j)
        h = {}
        for pa in (0, 1):
            for pb in (0, 1):
                idx = [slice(None)] * len(self.names)
                idx[a], idx[b] = pa, pb
                h[pa, pb] = self.M[tuple(idx)]
        return h

    def legal(self, i, j):
        h = self.cof(i, j)
        return bool((h[0, 1] & h[1, 0]).any() or (h[0, 0] & h[1, 1]).any())

    def pay(self, i, j):
        q = self.q
        h = self.cof(i, j)
        ge, go = h[0, 1] & h[1, 0], h[0, 0] & h[1, 1]
        w = np.indices((2,) * q).sum(axis=0)
        ue = (w % 2 == 0) & (w > 0) & (w < q)
        uo = (w % 2 == 1)
        ex = (Ellipsis,) + (None,) * q
        M = (ge[ex] & ue) | (go[ex] & uo)
        names = [x for x in self.names if x not in (i, j)] + list(range(self.nxt, self.nxt + q))
        return S(names, M, self.nxt + q, q)


def seed(m, weights, q):
    w = np.indices((2,) * m).sum(axis=0)
    return S(range(1, m + 1), np.isin(w, list(weights)), m + 1, q)


if __name__ == '__main__':
    for path in ([(1, 2), (3, 4), (5, 6)], [(1, 2), (3, 4), (5, 9), (6, 21)]):
        s = seed(8, {2, 4, 6}, 6)
        for x, y in path:
            assert s.legal(x, y)
            s = s.pay(x, y)
        partners7 = [z for z in s.names if z not in (7,) and s.legal(7, z)]
        print(f'after {path}: {len(s.names)} names; name 7 has {len(partners7)} legal partners; '
              f'(7,8) legal: {s.legal(7, 8)}; 7 with a newer name, e.g. {partners7[-1]}: {s.legal(7, partners7[-1])}')
