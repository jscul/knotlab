"""Factored twin of rlawnp: the missing set is kept as a product of factors on disjoint sets
of groups (each factor a set of weight rows).  A factor is split only when its row count
equals the product of the row counts of the two projections (an exact product test).
A pair across two factors is never legal: with full one-letter erasures in each factor a
change on one name of each would need a one-letter change inside each factor.
Cross-checked against the unfactored law by crosscheck_fact.py."""
import numpy as np
from fractions import Fraction as Q
from itertools import combinations
import rlawnp
from rlawnp import NState, _codes


class FState:
    __slots__ = ("factors", "nxt", "nlab")

    def __init__(self, factors, nxt, nlab):
        self.factors = factors
        self.nxt = nxt
        self.nlab = nlab

    @property
    def empty(self):
        return any(f.empty for f in self.factors)

    def where(self, name):
        for k, f in enumerate(self.factors):
            for g, names in enumerate(f.groups):
                if name in names:
                    return k, g
        raise KeyError(name)

    def names(self):
        return [x for f in self.factors for x in f.names()]

    def group_of(self, name):
        k, g = self.where(name)
        return self.factors[k].groups[g]

    def label_of(self, name):
        k, g = self.where(name)
        return self.factors[k].labels[g]


def seed():
    return FState([rlawnp.seed()], 9, 1)


def _proj_count(W, cols, radix):
    if not cols:
        return 1
    codes, _ = _codes(W[:, cols], radix[cols])
    return np.unique(codes).size


def split(f, maxsize=2):
    """Split a factor into exact product factors, trying blocks of up to maxsize groups."""
    G = len(f.groups)
    if G < 2 or f.empty:
        return [f]
    radix = f.sizes() + 1
    n = f.W.shape[0]
    allc = list(range(G))
    for size in range(1, min(maxsize, G - 1) + 1):
        for S in combinations(allc, size):
            T = [g for g in allc if g not in S]
            S = list(S)
            if _proj_count(f.W, S, radix) * _proj_count(f.W, T, radix) == n:
                out = []
                for cols in (S, T):
                    codes, _ = _codes(f.W[:, cols], radix[cols])
                    _, idx = np.unique(codes, return_index=True)
                    sub = NState(tuple(f.groups[g] for g in cols), tuple(f.labels[g] for g in cols),
                                 f.W[np.sort(idx)][:, cols], f.nxt)
                    out.extend(split(sub, maxsize))
                return out
    return [f]


def pay(st, i, j, do_split=True):
    ki, _ = st.where(i)
    kj, _ = st.where(j)
    if ki != kj:
        bad = NState((), (), np.zeros((0, 0), dtype=np.int64), st.nxt)
        return FState([bad], st.nxt + 6, st.nlab + 1)
    f = st.factors[ki]
    tmp = NState(f.groups, f.labels, f.W, st.nxt)
    nf = rlawnp.pay(tmp, i, j)
    nf = NState(nf.groups, nf.labels[:-1] + (st.nlab,), nf.W, st.nxt + 6)
    parts = split(nf) if do_split else [nf]
    factors = st.factors[:ki] + parts + st.factors[ki + 1:]
    return FState(factors, st.nxt + 6, st.nlab + 1)


def menu(st):
    deg, N, offers, L = {}, 0, 0, {}
    for k, f in enumerate(st.factors):
        d, n, l, o = rlawnp.menu(f)
        deg.update(d); N += n; offers += o
        for (a, b), v in l.items():
            L[(k, a, k, b)] = v
    return deg, N, L, offers


def legal(st, i, j, m):
    ki, a = st.where(i)
    kj, b = st.where(j)
    return ki == kj and m[2][(ki, a, kj, b)]


def price(st, i, j, m=None):
    if m is None:
        m = menu(st)
    deg, N, L, _ = m
    if not legal(st, i, j, m):
        return Q(0)
    return Q(1, N) * (Q(1, deg[i]) + Q(1, deg[j]))


def route(st, pairs):
    prices = []
    for (i, j) in pairs:
        m = menu(st)
        p = price(st, i, j, m)
        prices.append(p)
        nst = pay(st, i, j)
        if nst.empty:
            assert p == 0
            return nst, prices
        assert p > 0, (i, j)
        st = nst
    return st, prices


def odd(st, name):
    k, g = st.where(name)
    return bool((st.factors[k].W[:, g] % 2).any())


def slots(st, i, j):
    a, b = st.group_of(i), st.group_of(j)
    return len(a) * (len(a) - 1) // 2 if a == b else len(a) * len(b)


def factor_names(st):
    return [sorted(f.names()) for f in st.factors]


def expand(st):
    """Unfactored rows over all groups in the order of (factor, group), for cross-checks."""
    groups, rows = [], [()]
    for f in st.factors:
        groups.extend(f.groups)
        fr = [tuple(r) for r in f.W.tolist()]
        rows = [a + b for a in rows for b in fr]
    return groups, set(rows)
