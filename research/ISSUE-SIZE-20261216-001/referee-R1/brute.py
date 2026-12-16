"""Referee engine 1: explicit missing-word sets on individually named names.

Written from the law as stated in the brief and the records: a state is a list of
living names and a set H of missing words; paying names i,j issues q fresh names and
(s,y) is missing afterwards iff y is mixed and (s,p) was missing for both payer
fillings p of parity 1+parity(y). A pair is legal iff some word is still missing
afterwards. Used only on small rosters, to validate the faster engines.
"""
from fractions import Fraction as Q
from itertools import combinations


class State:
    def __init__(self, names, missing, nxt):
        self.names = list(names)       # position k <-> bit k of a word
        self.missing = frozenset(missing)
        self.nxt = nxt                 # next fresh name

    def pos(self, x):
        return self.names.index(x)

    def fillings(self, i, j):
        """map s (word with bits i,j removed, as tuple) -> set of payer fillings"""
        a, b = self.pos(i), self.pos(j)
        out = {}
        for w in self.missing:
            pa, pb = (w >> a) & 1, (w >> b) & 1
            s = tuple((w >> k) & 1 for k in range(len(self.names)) if k not in (a, b))
            out.setdefault(s, set()).add((pa, pb))
        return out

    def legal(self, i, j):
        for f in self.fillings(i, j).values():
            if {(0, 0), (1, 1)} <= f or {(0, 1), (1, 0)} <= f:
                return True
        return False

    def pay(self, i, j, q):
        a, b = self.pos(i), self.pos(j)
        rest = [x for k, x in enumerate(self.names) if k not in (a, b)]
        new = list(range(self.nxt, self.nxt + q))
        names = rest + new
        nr = len(rest)
        ys = {0: [], 1: []}
        for y in range(1 << q):
            if 0 < y < (1 << q) - 1:
                ys[bin(y).count('1') % 2].append(y)
        miss = set()
        for s, f in self.fillings(i, j).items():
            sw = sum(bit << k for k, bit in enumerate(s))
            if {(0, 1), (1, 0)} <= f:      # payer parity 1 -> y even
                miss.update(sw | (y << nr) for y in ys[0])
            if {(0, 0), (1, 1)} <= f:      # payer parity 0 -> y odd
                miss.update(sw | (y << nr) for y in ys[1])
        return State(names, miss, self.nxt + q)

    def menu(self):
        legal = {}
        for i, j in combinations(self.names, 2):
            legal[i, j] = legal[j, i] = self.legal(i, j)
        deg = {x: sum(legal[x, y] for y in self.names if y != x) for x in self.names}
        elig = [x for x in self.names if deg[x] > 0]
        return legal, deg, len(elig)

    def price(self, i, j):
        legal, deg, e = self.menu()
        if not legal[i, j]:
            return Q(0)
        return Q(1, e) * (Q(1, deg[i]) + Q(1, deg[j]))


def whole_class(m, b):
    return {w for w in range(1 << m) if bin(w).count('1') % 2 == b}


def start(m, missing):
    return State(range(1, m + 1), missing, m + 1)
