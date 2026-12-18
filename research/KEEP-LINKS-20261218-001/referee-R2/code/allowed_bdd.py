"""Referee R2's own engine: a reduced ordered decision diagram of the ALLOWED words (not the missing ones).

Independent of bench/words_w.py and of words.py: standard reduction (a node whose two branches agree is skipped),
generic apply / restrict, and the payment written as an existential projection of the new knot's rule:
    A'(rest, fresh) = OR over (bx, by) of  A|x=bx,y=by (rest)  AND  [count(fresh) + bx + by in W].
Order: a larger name sits nearer the root (fresh names are the largest).  Terminals 0 (false) and 1 (true).
Legality of a pair (x, y): two MISSING words differ exactly at x and y, i.e. some rest r has
    (r,00) and (r,11) both missing, or (r,01) and (r,10) both missing,
i.e.  (A|00 OR A|11) is not identically true, or (A|01 OR A|10) is not identically true.
"""
import sys
sys.setrecursionlimit(1000000)


class Engine:
    def __init__(self, W):
        self.W = frozenset(W)
        self.var = [-1, -1]
        self.lo = [0, 1]
        self.hi = [0, 1]
        self.unique = {}
        self.memo_or = {}
        self.memo_and = {}

    def mk(self, v, l, h):
        if l == h:
            return l
        key = (v, l, h)
        r = self.unique.get(key)
        if r is None:
            r = len(self.var)
            self.var.append(v); self.lo.append(l); self.hi.append(h)
            self.unique[key] = r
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
        key = (f, g)
        r = self.memo_or.get(key)
        if r is not None:
            return r
        vf, vg = self.var[f], self.var[g]
        v = max(vf, vg)
        f0, f1 = (self.lo[f], self.hi[f]) if vf == v else (f, f)
        g0, g1 = (self.lo[g], self.hi[g]) if vg == v else (g, g)
        r = self.mk(v, self.OR(f0, g0), self.OR(f1, g1))
        self.memo_or[key] = r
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
        key = (f, g)
        r = self.memo_and.get(key)
        if r is not None:
            return r
        vf, vg = self.var[f], self.var[g]
        v = max(vf, vg)
        f0, f1 = (self.lo[f], self.hi[f]) if vf == v else (f, f)
        g0, g1 = (self.lo[g], self.hi[g]) if vg == v else (g, g)
        r = self.mk(v, self.AND(f0, g0), self.AND(f1, g1))
        self.memo_and[key] = r
        return r

    def NOT(self, f, memo=None):
        if memo is None:
            memo = {}
        if f < 2:
            return 1 - f
        r = memo.get(f)
        if r is None:
            r = self.mk(self.var[f], self.NOT(self.lo[f], memo), self.NOT(self.hi[f], memo))
            memo[f] = r
        return r

    def restrict(self, f, x, b, memo=None):
        if memo is None:
            memo = {}
        if self.var[f] < x:
            return f
        r = memo.get(f)
        if r is not None:
            return r
        if self.var[f] == x:
            r = self.hi[f] if b else self.lo[f]
        else:
            r = self.mk(self.var[f], self.restrict(self.lo[f], x, b, memo), self.restrict(self.hi[f], x, b, memo))
        memo[f] = r
        return r

    def sym(self, names, T):
        """The symmetric function 'number of ones among names is in T' (names in any order)."""
        names = sorted(names)                       # smallest first = deepest
        memo = {}

        def build(i, c):                            # i = index from the top (largest name)
            if i == len(names):
                return 1 if c in T else 0
            key = (i, c)
            if key not in memo:
                v = names[len(names) - 1 - i]
                memo[key] = self.mk(v, build(i + 1, c), build(i + 1, c + 1))
            return memo[key]
        return build(0, 0)

    def seed(self, names):
        return self.sym(names, self.W)

    def pay(self, A, x, y, fresh):
        out = 0
        for bx in (0, 1):
            ax = self.restrict(A, x, bx)
            for by in (0, 1):
                axy = self.restrict(ax, y, by)
                T = {k - bx - by for k in self.W}
                out = self.OR(out, self.AND(self.sym(fresh, T), axy))
        return out

    def size(self, f):
        seen = set(); st = [f]
        while st:
            u = st.pop()
            if u < 2 or u in seen:
                continue
            seen.add(u); st.append(self.lo[u]); st.append(self.hi[u])
        return len(seen)

    def count(self, f, names):
        """Number of words over `names` in the set f."""
        names = sorted(names)
        rank = {v: i for i, v in enumerate(names)}    # rank = number of names below v
        memo = {}

        def c(u):                                      # models over the names strictly below and at var[u]
            if u < 2:
                return u
            if u in memo:
                return memo[u]
            tot = 0
            for ch in (self.lo[u], self.hi[u]):
                below = rank[self.var[ch]] + 1 if ch >= 2 else 0
                tot += c(ch) * 2 ** (rank[self.var[u]] - below)
            memo[u] = tot
            return tot
        if f < 2:
            return f * 2 ** len(names)
        return c(f) * 2 ** (len(names) - 1 - rank[self.var[f]])

    def legal_pair(self, A, x, y, cache=None):
        r = {}
        for bx in (0, 1):
            ax = self.restrict(A, x, bx) if cache is None else cache[(x, bx)]
            for by in (0, 1):
                r[bx, by] = self.restrict(ax, y, by)
        return self.OR(r[0, 0], r[1, 1]) != 1 or self.OR(r[0, 1], r[1, 0]) != 1

    def clear(self):
        self.memo_or.clear(); self.memo_and.clear()


def transfer(src, f, dst):
    """Copy the diagram f of engine src into engine dst (garbage collection by rebuilding)."""
    memo = {0: 0, 1: 1}

    def rec(u):
        r = memo.get(u)
        if r is None:
            r = dst.mk(src.var[u], rec(src.lo[u]), rec(src.hi[u]))
            memo[u] = r
        return r
    return rec(f)


class OneApart:
    """For a fixed living name x: the names y with two MISSING words differing exactly at x and y, i.e. the y with
    some u in M|x=0 and v in M|x=1 differing exactly at y (M = the missing set, a diagram of engine E).
    Written for reduced diagrams: a name skipped by both sides is free on both, so it belongs whenever they meet."""

    def __init__(self, E, living):
        self.E = E
        self.living = sorted(living)
        self.below = {}                     # var -> mask of living names strictly below var
        m = 0
        for z in self.living:
            self.below[z] = m
            m |= 1 << z
        self.all = m
        self.below[-1] = 0
        self.meet_memo = {}
        self.d1_memo = {}

    def between(self, lo, hi):              # living names strictly between var lo (or -1) and var hi
        upto_hi = self.below[hi] if hi is not None else self.all
        upto_lo = self.below[lo] | (1 << lo) if lo >= 0 else 0
        return upto_hi & ~upto_lo

    def meet(self, f, g):
        if f == 0 or g == 0:
            return False
        if f == 1 or g == 1 or f == g:
            return True
        key = (f, g) if f < g else (g, f)
        r = self.meet_memo.get(key)
        if r is None:
            E = self.E
            v = max(E.var[f], E.var[g])
            f0, f1 = (E.lo[f], E.hi[f]) if E.var[f] == v else (f, f)
            g0, g1 = (E.lo[g], E.hi[g]) if E.var[g] == v else (g, g)
            r = self.meet(f0, g0) or self.meet(f1, g1)
            self.meet_memo[key] = r
        return r

    def top(self, f, g):
        return max(self.E.var[f], self.E.var[g])

    def d1(self, f, g):
        if f == 0 or g == 0 or (f == 1 and g == 1):
            return 0
        key = (f, g)
        r = self.d1_memo.get(key)
        if r is not None:
            return r
        E = self.E
        v = self.top(f, g)
        f0, f1 = (E.lo[f], E.hi[f]) if E.var[f] == v else (f, f)
        g0, g1 = (E.lo[g], E.hi[g]) if E.var[g] == v else (g, g)
        r = 0
        if self.meet(f0, g1) or self.meet(f1, g0):
            r |= 1 << v
        for p, q in ((f0, g0), (f1, g1)):
            if p and q:
                r |= self.d1(p, q)
                if self.meet(p, q):
                    r |= self.between(self.top(p, q), v)
        self.d1_memo[key] = r
        return r

    def partners(self, M, x):
        E = self.E
        M0, M1 = E.restrict(M, x, 0), E.restrict(M, x, 1)
        if not M0 or not M1:
            return 0
        r = self.d1(M0, M1)
        if self.meet(M0, M1):
            r |= self.between(self.top(M0, M1), None)
        return r & ~(1 << x)
