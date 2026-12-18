"""Referee R1's own engine for FLIP-MENU-20261218-001.

Written independently: it imports nothing from the study's bench/ or from THIRD-KNOT's variant.py.

The variant law: knot 0 (the seed) holds names 1..8; birth k on available (x, y) makes knot k holding x, y and the fresh
names 9+6(k-1) .. 9+6(k-1)+5.  A name is available while it has fewer than CAP holders, spent at CAP.  Every knot allows
a row whose number of ones lies in the rule W.  A word on the available names is allowed when some assignment of the
spent names satisfies every knot; the table is the set of missing (not allowed) words.

Count engine (exact for any symmetric rule W, no linear algebra): allowed(u) depends only on p(u), the vector of per-knot
counts of ones among the available names, so the table is a boolean array G over the grid prod_v [0 .. n_v] (n_v the
available names of knot v):  G(p) = exists t (a spent-name contribution) with p + t in W^K.
Flips: flipping x and y keeps the table iff for every assignment p' of the other available names (the achievable set P'),
G(p') = G(p' + h_x + h_y) and G(p' + h_x) = G(p' + h_y), where h_x is x's holder indicator.  Flipping x alone keeps it iff
G(p'') = G(p'' + h_x) on the achievable set P'' of the names other than x.

Syndrome rule by spans (no basis of checks): x, y equal syndromes iff chi(H(x)) + chi(H(y)) lies in the span of the spent
names' holder indicators; s(x) = 0 iff chi(H(x)) lies in it.  (The linear algebra is my own: echelon basis keyed by the
lowest bit; canonical remainder with no pivot bit.)
"""
from collections import defaultdict, deque
from math import comb
import numpy as np


class St:
    def __init__(self, cap=3):
        self.cap = cap
        self.K = 1
        self.holders = {n: (0,) for n in range(1, 9)}
        self.live = set(range(1, 9))
        self.pairs = []

    def copy(self):
        s = St.__new__(St)
        s.cap = self.cap; s.K = self.K; s.holders = dict(self.holders); s.live = set(self.live)
        s.pairs = list(self.pairs)
        return s

    def birth(self, x, y):
        assert x != y and x in self.live and y in self.live, (x, y)
        k = self.K
        for v in (x, y):
            self.holders[v] = self.holders[v] + (k,)
            if len(self.holders[v]) >= self.cap:
                self.live.discard(v)
        first = 9 + 6 * (k - 1)
        for f in range(first, first + 6):
            self.holders[f] = (k,)
            self.live.add(f)
        self.K = k + 1
        self.pairs.append((x, y))
        return self

    def classes(self, live=True):
        by = defaultdict(list)
        for n, hs in self.holders.items():
            if (n in self.live) == live:
                by[hs].append(n)
        return sorted((h, sorted(ns)) for h, ns in by.items())


def replay(pairs, cap=3):
    s = St(cap)
    for x, y in pairs:
        s.birth(x, y)
    return s


# ------------------------------------------------------------------------------------------------- count engine

def _hvec(h, K):
    v = [0] * K
    for k in h:
        v[k] += 1
    return v


def _or_back(A, h, m):
    """out(q) = OR_{n=0..m} A(q + n h), out of range counts as False."""
    out = A.copy()
    for n in range(1, m + 1):
        if any(A.shape[i] - n * h[i] <= 0 for i in range(len(h))):
            break
        dst = tuple(slice(0, A.shape[i] - n * h[i]) for i in range(len(h)))
        src = tuple(slice(n * h[i], A.shape[i]) for i in range(len(h)))
        out[dst] |= A[src]
    return out


def _or_fwd(A, h, m):
    """out(p) = OR_{n=0..m} A(p - n h)."""
    out = A.copy()
    for n in range(1, m + 1):
        if any(A.shape[i] - n * h[i] <= 0 for i in range(len(h))):
            break
        dst = tuple(slice(n * h[i], A.shape[i]) for i in range(len(h)))
        src = tuple(slice(0, A.shape[i] - n * h[i]) for i in range(len(h)))
        out[dst] |= A[src]
    return out


class Table:
    """The exact table of a state under rule W, by per-knot counts."""

    def __init__(self, st, W):
        self.st = st
        K = st.K
        self.K = K
        self.W = frozenset(W)
        self.av = [(h, ns, _hvec(h, K)) for h, ns in st.classes(True)]
        self.sp = [(h, ns, _hvec(h, K)) for h, ns in st.classes(False)]
        self.n = [0] * K
        for h, ns, hv in self.av:
            for k in range(K):
                self.n[k] += hv[k] * len(ns)
        ind = np.array([i in self.W for i in range(9)], dtype=bool)
        J = np.ones((9,) * K, dtype=bool)
        for k in range(K):
            shape = [1] * K; shape[k] = 9
            J &= ind.reshape(shape)
        for h, ns, hv in self.sp:
            J = _or_back(J, hv, len(ns))
        self.G = np.ascontiguousarray(J[tuple(slice(0, self.n[k] + 1) for k in range(K))])
        self.L = sum(len(ns) for _, ns, _ in self.av)

    def achievable(self, minus):
        """Achievable p over the available names, class i's multiplicity reduced by minus.get(i, 0)."""
        P = np.zeros(self.G.shape, dtype=bool)
        P[(0,) * self.K] = True
        for i, (h, ns, hv) in enumerate(self.av):
            m = len(ns) - minus.get(i, 0)
            assert m >= 0
            if m:
                P = _or_fwd(P, hv, m)
        return P

    def _view(self, off, region):
        return self.G[tuple(slice(off[k], off[k] + region[k]) for k in range(self.K))]

    def depends(self, i):
        """Does flipping one name of available class i change the table?"""
        hv = self.av[i][2]
        region = [self.n[k] + 1 - hv[k] for k in range(self.K)]
        P = self.achievable({i: 1})[tuple(slice(0, r) for r in region)]
        return bool(np.any(P & (self._view([0] * self.K, region) ^ self._view(hv, region))))

    def pair(self, i, j, want_l1=False):
        """(double flip keeps the table, L1: two missing words differ exactly at the two names) for one name of class i
        and one of class j (i == j: two names of class i)."""
        ha, hb = self.av[i][2], self.av[j][2]
        minus = {i: 2} if i == j else {i: 1, j: 1}
        hab = [ha[k] + hb[k] for k in range(self.K)]
        region = [self.n[k] + 1 - hab[k] for k in range(self.K)]
        P = self.achievable(minus)[tuple(slice(0, r) for r in region)]
        z = [0] * self.K
        g00 = self._view(z, region); g11 = self._view(hab, region)
        g10 = self._view(ha, region); g01 = self._view(hb, region)
        keeps = not np.any(P & ((g00 ^ g11) | (g10 ^ g01)))
        l1 = None
        if want_l1:
            l1 = bool(np.any(P & ((~g00 & ~g11) | (~g10 & ~g01))))
        return keeps, l1

    def flip_menu(self, want_l1=False):
        """Class-level exact flip menu F (and L1 if asked): dict (i, j) -> (F legal, L1 legal), i <= j."""
        dep = [self.depends(i) for i in range(len(self.av))]
        out = {}
        for i in range(len(self.av)):
            for j in range(i, len(self.av)):
                if i == j and len(self.av[i][1]) < 2:
                    continue
                keeps, l1 = self.pair(i, j, want_l1)
                out[(i, j)] = (keeps and dep[i] and dep[j], l1)
        return out, dep

    def missing_count(self):
        N = np.zeros(self.G.shape, dtype=np.int64)
        N[(0,) * self.K] = 1
        for h, ns, hv in self.av:
            m = len(ns)
            out = N.copy()
            for t in range(1, m + 1):
                dst = tuple(slice(t * hv[k], N.shape[k]) for k in range(self.K))
                src = tuple(slice(0, N.shape[k] - t * hv[k]) for k in range(self.K))
                out[dst] += comb(m, t) * N[src]
            N = out
        allowed = int(N[self.G].sum())
        return (1 << self.L) - allowed


# ------------------------------------------------------------------------------------------------- spans (rule S)

def _chi(h):
    m = 0
    for k in h:
        m ^= 1 << k
    return m


class Span:
    def __init__(self, st):
        self.basis = {}
        for h, ns in st.classes(False):
            c = _chi(h)
            while c:
                lb = c & -c
                if lb in self.basis:
                    c ^= self.basis[lb]
                else:
                    self.basis[lb] = c
                    break
        self.piv = sorted(self.basis)

    def canon(self, c):
        for lb in self.piv:
            if c & lb:
                c ^= self.basis[lb]
        return c

    def rank(self):
        return len(self.basis)


def s_menu_classes(st):
    """Class-level rule S: (i, j) -> legal, i <= j, by canonical remainders."""
    sp = Span(st)
    av = st.classes(True)
    key = [sp.canon(_chi(h)) for h, ns in av]
    out = {}
    for i in range(len(av)):
        for j in range(i, len(av)):
            if i == j and len(av[i][1]) < 2:
                continue
            out[(i, j)] = key[i] != 0 and key[i] == key[j]
    return out, key


# ------------------------------------------------------------------------------------------------- steps apart

def knot_graph(st):
    adj = [set() for _ in range(st.K)]
    for n, hs in st.holders.items():
        if len(hs) >= 2:
            for a in hs:
                for b in hs:
                    if a != b:
                        adj[a].add(b)
    return adj


def dist(adj, A, B):
    A = set(A); B = set(B)
    if A & B:
        return 0
    seen = {a: 0 for a in A}
    q = deque(A)
    while q:
        u = q.popleft()
        for w in adj[u]:
            if w not in seen:
                seen[w] = seen[u] + 1
                if w in B:
                    return seen[w]
                q.append(w)
    return -1


def class_pair_count(av, i, j):
    a = len(av[i][1])
    return a * (a - 1) // 2 if i == j else a * len(av[j][1])


def canonical_children(st, legal_fn):
    """THIRD-KNOT's canonical enumeration: one child per pair of holder classes (lowest names), if legal."""
    av = st.classes(True)
    out = []
    for i in range(len(av)):
        for j in range(i, len(av)):
            if i == j:
                if len(av[i][1]) < 2:
                    continue
                x, y = av[i][1][0], av[i][1][1]
            else:
                x, y = av[i][1][0], av[j][1][0]
            if legal_fn(i, j):
                out.append((x, y))
    return out


def norm(pairs):
    return tuple(tuple(sorted(p)) for p in pairs)
