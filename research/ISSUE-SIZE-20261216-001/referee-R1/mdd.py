"""Referee engine 3: the missing table as a reduced ordered multi-valued decision diagram
over group weights (one level per group, ordered by birth; a node at level A has one
child per weight 0..size_A). Hash-consed, so equal functions are equal node ids.
Written from the law in the brief; validated against wt.py (validate_mdd.py).
"""
from fractions import Fraction as Q
from math import comb
import sys

sys.setrecursionlimit(100000)
INF = float('inf')


class M:
    def __init__(self):
        self.nodes = [(INF, ()), (INF, ())]   # 0 = FALSE, 1 = TRUE
        self.unique = {}
        self.m_and, self.m_or, self.m_shift, self.m_meet = {}, {}, {}, {}

    def lev(self, f):
        return self.nodes[f][0]

    def mk(self, lev, ch):
        c0 = ch[0]
        if all(c == c0 for c in ch):
            return c0
        key = (lev, ch)
        r = self.unique.get(key)
        if r is None:
            r = len(self.nodes)
            self.nodes.append(key)
            self.unique[key] = r
        return r

    def AND(self, f, g):
        if f == 0 or g == 0:
            return 0
        if f == 1:
            return g
        if g == 1 or f == g:
            return f
        if f > g:
            f, g = g, f
        k = (f, g)
        r = self.m_and.get(k)
        if r is not None:
            return r
        lf, cf = self.nodes[f]
        lg, cg = self.nodes[g]
        if lf == lg:
            assert len(cf) == len(cg)
            r = self.mk(lf, tuple(self.AND(a, b) for a, b in zip(cf, cg)))
        elif lf < lg:
            r = self.mk(lf, tuple(self.AND(a, g) for a in cf))
        else:
            r = self.mk(lg, tuple(self.AND(f, b) for b in cg))
        self.m_and[k] = r
        return r

    def OR(self, f, g):
        if f == 1 or g == 1:
            return 1
        if f == 0:
            return g
        if g == 0 or f == g:
            return f
        if f > g:
            f, g = g, f
        k = (f, g)
        r = self.m_or.get(k)
        if r is not None:
            return r
        lf, cf = self.nodes[f]
        lg, cg = self.nodes[g]
        if lf == lg:
            assert len(cf) == len(cg)
            r = self.mk(lf, tuple(self.OR(a, b) for a, b in zip(cf, cg)))
        elif lf < lg:
            r = self.mk(lf, tuple(self.OR(a, g) for a in cf))
        else:
            r = self.mk(lg, tuple(self.OR(f, b) for b in cg))
        self.m_or[k] = r
        return r

    def meet(self, f, g):
        """is AND(f,g) nonempty"""
        if f == 0 or g == 0:
            return False
        if f == 1 or g == 1 or f == g:
            return True
        if f > g:
            f, g = g, f
        k = (f, g)
        r = self.m_meet.get(k)
        if r is not None:
            return r
        lf, cf = self.nodes[f]
        lg, cg = self.nodes[g]
        if lf == lg:
            r = any(self.meet(a, b) for a, b in zip(cf, cg))
        elif lf < lg:
            r = any(self.meet(a, g) for a in cf)
        else:
            r = any(self.meet(f, b) for b in cg)
        self.m_meet[k] = r
        return r

    def shift(self, f, A, d, newlen):
        """substitute w_A := w + d for w in 0..newlen-1"""
        if f <= 1:
            return f
        lf, cf = self.nodes[f]
        if lf > A:
            return f
        k = (f, A, d, newlen)
        r = self.m_shift.get(k)
        if r is not None:
            return r
        if lf == A:
            r = self.mk(A, tuple(cf[w + d] for w in range(newlen)))
        else:
            r = self.mk(lf, tuple(self.shift(c, A, d, newlen) for c in cf))
        self.m_shift[k] = r
        return r

    def clear(self):
        self.m_and.clear(); self.m_or.clear(); self.m_shift.clear(); self.m_meet.clear()

    def count(self, f, levels, sizes):
        """number of named words in f, levels = sorted group ids with sizes"""
        memo = {}

        def rec(f, i):
            if f == 0:
                return 0
            if i == len(levels):
                return 1
            key = (f, i)
            if key in memo:
                return memo[key]
            A, n = levels[i], sizes[levels[i]]
            if self.lev(f) == A:
                ch = self.nodes[f][1]
                r = sum(comb(n, w) * rec(ch[w], i + 1) for w in range(n + 1))
            else:
                r = (1 << n) * rec(f, i + 1)
            memo[key] = r
            return r
        return rec(f, 0)


class State:
    """one missing table with its groups"""

    def __init__(self, mgr, groups, H, nxt, q, gid=None):
        self.m = mgr
        self.groups = groups          # gid -> tuple of living names (exchangeable)
        self.H = H
        self.nxt = nxt                # next fresh name
        self.q = q
        self.gid = gid if gid is not None else (max(groups) + 1 if groups else 0)
        self.where = {x: g for g, xs in groups.items() for x in xs}

    def size(self, A):
        return len(self.groups[A])

    def cof(self, A, B):
        m, H = self.m, self.H
        nA = self.size(A)
        if A != B:
            nB = self.size(B)
            h = {}
            for pa in (0, 1):
                ha = m.shift(H, A, pa, nA)
                for pb in (0, 1):
                    h[pa, pb] = m.shift(ha, B, pb, nB)
            return (h[0, 1], h[1, 0]), (h[0, 0], h[1, 1])
        t = [m.shift(H, A, k, nA - 1) for k in (0, 1, 2)]
        return (t[1], t[1]), (t[0], t[2])

    def legal_groups(self, A, B):
        if A == B and self.size(A) < 2:
            return False
        (a1, a2), (b1, b2) = self.cof(A, B)
        return self.m.meet(a1, a2) or self.m.meet(b1, b2)

    def legal(self, x, y):
        return self.legal_groups(self.where[x], self.where[y])

    def pay(self, x, y):
        A, B = self.where[x], self.where[y]
        (a1, a2), (b1, b2) = self.cof(A, B)
        m, q = self.m, self.q
        ge, go = m.AND(a1, a2), m.AND(b1, b2)
        U = self.gid
        ue = m.mk(U, tuple(int(0 < w < q and w % 2 == 0) for w in range(q + 1)))
        uo = m.mk(U, tuple(int(w % 2 == 1) for w in range(q + 1)))
        H = m.OR(m.AND(ge, ue), m.AND(go, uo))
        groups = dict(self.groups)
        for g, z in ((A, x), (B, y)):
            groups[g] = tuple(v for v in groups[g] if v != z)
        for g in {A, B}:
            if not groups[g]:
                del groups[g]
        new = tuple(range(self.nxt, self.nxt + q))
        groups[U] = new
        return State(m, groups, H, self.nxt + q, q, U + 1)

    def menu(self):
        gs = sorted(self.groups)
        L = {}
        for i, A in enumerate(gs):
            for B in gs[i:]:
                L[A, B] = L[B, A] = self.legal_groups(A, B)
        deg = {A: sum(L[A, B] * (self.size(B) - (A == B)) for B in gs) for A in gs}
        e = sum(self.size(A) for A in gs if deg[A] > 0)
        return L, deg, e

    def parts(self, L=None):
        if L is None:
            L = self.menu()[0]
        gs = sorted(self.groups)
        par = {A: A for A in gs}

        def f(a):
            while par[a] != a:
                a = par[a]
            return a
        for A in gs:
            for B in gs:
                if A < B and L[A, B]:
                    par[f(A)] = f(B)
        comp = {}
        for A in gs:
            comp.setdefault(f(A), []).append(A)
        return [sorted(x for A in c for x in self.groups[A]) for c in comp.values()]

    def restrict(self, A, w):
        return self.m.shift(self.H, A, w, 1)

    def separate(self, A):
        """(weights at which group A's restriction is nonempty, whether all nonempty
        restrictions are the same exterior table)"""
        rs = [self.restrict(A, w) for w in range(self.size(A) + 1)]
        ws = [w for w, r in enumerate(rs) if r]
        return ws, len({rs[w] for w in ws}) == 1


def seed_state(mgr, m, weights, q, first_name=1):
    """one symmetric group of m names missing the given weights"""
    H = mgr.mk(0, tuple(int(w in weights) for w in range(m + 1)))
    return State(mgr, {0: tuple(range(first_name, first_name + m))}, H, first_name + m, q, 1)


def named_state(mgr, m, missing, q):
    """m singleton groups, missing words given as ints (bit k = name k+1)"""
    f = 0
    for w in missing:
        g = 1
        for k in reversed(range(m)):
            b = (w >> k) & 1
            g = mgr.mk(k, (g, 0) if b == 0 else (0, g))
        f = mgr.OR(f, g)
    return State(mgr, {k: (k + 1,) for k in range(m)}, f, m + 1, q, m)


def exists(m, f, levset, memo=None):
    """existential projection: OR out every level in levset"""
    if memo is None:
        memo = {}
    if f <= 1:
        return f
    if f in memo:
        return memo[f]
    lev, ch = m.nodes[f]
    if lev in levset:
        r = 0
        for c in ch:
            r = m.OR(r, exists(m, c, levset, memo))
    else:
        r = m.mk(lev, tuple(exists(m, c, levset, memo) for c in ch))
    memo[f] = r
    return r


def parity(m, sizes, c):
    """[sum of group weights = c mod 2] over groups with the given sizes (dict gid->size)"""
    nodes = {0: 1, 1: 0}   # after all levels: need residual 0
    for g in sorted(sizes, reverse=True):
        n = sizes[g]
        nodes = {r: m.mk(g, tuple(nodes[(r - w) % 2] for w in range(n + 1))) for r in (0, 1)}
    return nodes[c % 2]


def mixed(m, g, n):
    return m.mk(g, tuple(int(0 < w < n) for w in range(n + 1)))


def compact(st):
    """copy a state's table into a fresh manager (drops all intermediate nodes)"""
    old, new = st.m, M()
    memo = {0: 0, 1: 1}

    def cp(f):
        if f in memo:
            return memo[f]
        lev, ch = old.nodes[f]
        r = new.mk(lev, tuple(cp(c) for c in ch))
        memo[f] = r
        return r
    return State(new, dict(st.groups), cp(st.H), st.nxt, st.q, st.gid)
