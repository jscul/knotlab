"""Vectorized twin of rlaw.py (same definitions, weight rows in an integer array).
Cross-checked against rlaw.py by crosscheck_np.py."""
import numpy as np
from fractions import Fraction as Q
from itertools import combinations


class NState:
    __slots__ = ("groups", "labels", "W", "nxt")

    def __init__(self, groups, labels, W, nxt):
        self.groups = groups
        self.labels = labels
        self.W = W            # int64 array (rows, G): weight rows of the missing set
        self.nxt = nxt

    @property
    def empty(self):
        return self.W.shape[0] == 0

    def where(self, name):
        for g, names in enumerate(self.groups):
            if name in names:
                return g
        raise KeyError(name)

    def names(self):
        return [x for g in self.groups for x in g]

    def sizes(self):
        return np.array([len(g) for g in self.groups], dtype=np.int64)


def seed(n=8, missing=(2, 4, 6)):
    return NState((tuple(range(1, n + 1)),), (0,), np.array([[k] for k in missing], dtype=np.int64), n + 1)


def _codes(W, radix):
    base = np.ones(len(radix), dtype=np.int64)
    for g in range(len(radix) - 2, -1, -1):
        base[g] = base[g + 1] * radix[g + 1]
    return W @ base, base


def pay(st, i, j):
    a, b = st.where(i), st.where(j)
    sz = st.sizes()
    W = st.W
    radix = sz + 1
    codes, base = _codes(W, radix)

    def red(pa, pb):
        R = W.copy()
        if a != b:
            R[:, a] -= pa; R[:, b] -= pb
            ok = (R[:, a] >= 0) & (R[:, a] <= sz[a] - 1) & (R[:, b] >= 0) & (R[:, b] <= sz[b] - 1)
        else:
            R[:, a] -= pa + pb
            ok = (R[:, a] >= 0) & (R[:, a] <= sz[a] - 2)
        return np.unique((R[ok] @ base))

    c0 = np.intersect1d(red(0, 0), red(1, 1), assume_unique=True)
    c1 = np.intersect1d(red(0, 1), red(1, 0), assume_unique=True)
    assert np.intersect1d(c0, c1).size == 0, "K2 violated"
    # decode reduced codes
    def dec(c):
        out = np.zeros((c.size, len(radix)), dtype=np.int64)
        r = c.copy()
        for g in range(len(radix)):
            out[:, g] = r // base[g]
            r = r % base[g]
        return out
    R0, R1 = dec(c0), dec(c1)
    parts = []
    for R, fres in ((R0, (1, 3, 5)), (R1, (2, 4))):
        for f in fres:
            parts.append(np.hstack([R, np.full((R.shape[0], 1), f, dtype=np.int64)]))
    NW = np.vstack(parts) if parts else np.zeros((0, len(radix) + 1), dtype=np.int64)
    groups = [list(g) for g in st.groups]
    groups[a].remove(i)
    groups[b].remove(j)
    keep = [g for g in range(len(groups)) if groups[g]]
    cols = keep + [len(groups)]
    NW = NW[:, cols]
    fresh = tuple(range(st.nxt, st.nxt + 6))
    ngroups = tuple(tuple(groups[g]) for g in keep) + (fresh,)
    nlabels = tuple(st.labels[g] for g in keep) + (max(st.labels) + 1,)
    return NState(ngroups, nlabels, NW, st.nxt + 6)


def k2(st):
    sz = st.sizes()
    codes, base = _codes(st.W, sz + 1)
    S = codes
    for a in range(len(sz)):
        ok = st.W[:, a] + 1 <= sz[a]
        if np.isin(codes[ok] + base[a], S).any():
            return False
    return True


def _member_any(x, S):
    """Is any entry of x in the sorted array S?"""
    if x.size == 0 or S.size == 0:
        return False
    idx = np.searchsorted(S, x)
    idx[idx == S.size] = S.size - 1
    return bool((S[idx] == x).any())


def legal_groups(st, a, b, cache=None):
    sz = st.sizes()
    W = st.W
    if cache is None:
        codes, base = _codes(W, sz + 1)
        S = np.sort(codes)
    else:
        codes, base, S = cache
    if a == b:
        if sz[a] < 2:
            return False
        if ((W[:, a] >= 1) & (W[:, a] <= sz[a] - 1)).any():
            return True
        ok = W[:, a] + 2 <= sz[a]
        return _member_any(codes[ok] + 2 * base[a], S)
    for da in (1, -1):
        for db in (1, -1):
            va = W[:, a] + da; vb = W[:, b] + db
            ok = (va >= 0) & (va <= sz[a]) & (vb >= 0) & (vb <= sz[b])
            if _member_any(codes[ok] + da * base[a] + db * base[b], S):
                return True
    return False


def menu(st):
    G = len(st.groups)
    sz = st.sizes()
    codes, base = _codes(st.W, sz + 1)
    cache = (codes, base, np.sort(codes))
    L = {}
    for a in range(G):
        for b in range(a, G):
            L[(a, b)] = L[(b, a)] = legal_groups(st, a, b, cache)
    deg = {}
    for a in range(G):
        d = int(sum(sz[b] - (1 if a == b else 0) for b in range(G) if L[(a, b)]))
        for x in st.groups[a]:
            deg[x] = d
    N = sum(1 for x in deg if deg[x] > 0)
    offers = 0
    for a in range(G):
        for b in range(a, G):
            if L[(a, b)]:
                offers += int(sz[a] * (sz[a] - 1) // 2 if a == b else sz[a] * sz[b])
    return deg, N, L, offers


def price(st, i, j, m=None):
    if m is None:
        m = menu(st)
    deg, N, L, _ = m
    a, b = st.where(i), st.where(j)
    if not L[(a, b)]:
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


def nwords(st):
    from math import comb
    sz = [len(g) for g in st.groups]
    tot = 0
    for row in st.W:
        p = 1
        for s, k in zip(sz, row):
            p *= comb(s, int(k))
        tot += p
    return tot
