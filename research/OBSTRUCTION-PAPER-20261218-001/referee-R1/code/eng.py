"""Referee R1's own brute-force engine for OBSTRUCTION-PAPER-20261218-001.

Nothing is imported from the draft's replay.py or variant.py.  A system is a list of knots (each a tuple of distinct
names), a rule per knot (a set of allowed rows, each row a bitmask over the knot's places), and a set of spent names.
The allowed words on the available names are computed exactly by enumerating every assignment of the spent names and
testing every knot on every word (numpy over all 2^L words).
"""
import numpy as np


def count_rule(n, W):
    """Rows of an n-place knot whose number of ones lies in W."""
    return frozenset(r for r in range(1 << n) if bin(r).count('1') in W)


class System:
    def __init__(self, knots, rules, spent):
        self.knots = [tuple(k) for k in knots]
        for k in self.knots:
            assert len(set(k)) == len(k)
        self.rules = list(rules)
        names = sorted({n for k in self.knots for n in k})
        self.spent = sorted(set(spent) & set(names))
        self.avail = [n for n in names if n not in set(self.spent)]
        self.L, self.S = len(self.avail), len(self.spent)
        self.ai = {n: i for i, n in enumerate(self.avail)}
        self.si = {n: i for i, n in enumerate(self.spent)}
        self._allowed = None

    def holders(self, n):
        return [v for v, k in enumerate(self.knots) if n in k]

    def allowed(self):
        if self._allowed is not None:
            return self._allowed
        L, S = self.L, self.S
        assert L <= 24 and S <= 14, (L, S)
        idx = np.arange(1 << L, dtype=np.int64)
        rowA, luts, spos = [], [], []
        for v, k in enumerate(self.knots):
            r = np.zeros(1 << L, dtype=np.int32)
            sp = []
            for p, n in enumerate(k):
                if n in self.ai:
                    r |= (((idx >> self.ai[n]) & 1) << p).astype(np.int32)
                else:
                    sp.append((p, self.si[n]))
            rowA.append(r)
            lut = np.zeros(1 << len(k), dtype=bool)
            for row in self.rules[v]:
                lut[row] = True
            luts.append(lut)
            spos.append(sp)
        out = np.zeros(1 << L, dtype=bool)
        for s in range(1 << S):
            m = np.ones(1 << L, dtype=bool)
            for v in range(len(self.knots)):
                rs = 0
                for p, j in spos[v]:
                    rs |= ((s >> j) & 1) << p
                m &= luts[v][rowA[v] | rs]
                if not m.any():
                    break
            out |= m
        self._allowed = out
        return out

    def share(self):
        return self.allowed().mean()

    def missing(self):
        return ~self.allowed()

    def l1(self, x, y):
        """Two missing words differ exactly at x and y."""
        miss = self.missing()
        e = (1 << self.ai[x]) | (1 << self.ai[y])
        idx = np.arange(1 << self.L, dtype=np.int64)
        return bool((miss & miss[idx ^ e]).any())

    def flip_keeps(self, Z):
        miss = self.missing()
        e = 0
        for z in Z:
            e |= 1 << self.ai[z]
        idx = np.arange(1 << self.L, dtype=np.int64)
        return bool((miss == miss[idx ^ e]).all())

    def menu(self):
        return {(x, y) for i, x in enumerate(self.avail) for y in self.avail[i + 1:] if self.l1(x, y)}


# ---------------------------------------------------------------------------------------------------------------
# Linear algebra over the two-element field (bitmask vectors).
# ---------------------------------------------------------------------------------------------------------------

def rank2(vecs):
    basis = {}
    for v in vecs:
        while v:
            h = v.bit_length() - 1
            if h in basis:
                v ^= basis[h]
            else:
                basis[h] = v
                break
    return len(basis)


def in_span(v, vecs):
    return rank2(list(vecs) + [v]) == rank2(vecs)
