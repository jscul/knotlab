"""Independent referee: a small reduced ordered decision diagram over integer-labelled
binary names (smaller label nearer the root), used to run long payment sequences
exactly.  Node 0 is false, node 1 is true."""
import sys
sys.setrecursionlimit(100000)

class BDD:
    def __init__(self):
        self.var = [10**9, 10**9]
        self.lo = [0, 1]
        self.hi = [0, 1]
        self.unique = {}
        self.cache_and = {}
        self.cache_or = {}
        self.cache_not = {}
        self.cache_res = {}
        self.cache_ex = {}

    def mk(self, v, lo, hi):
        if lo == hi:
            return lo
        key = (v, lo, hi)
        r = self.unique.get(key)
        if r is None:
            r = len(self.var)
            self.var.append(v); self.lo.append(lo); self.hi.append(hi)
            self.unique[key] = r
        return r

    def lit(self, v, val=1):
        return self.mk(v, 0, 1) if val else self.mk(v, 1, 0)

    def NOT(self, f):
        if f < 2:
            return 1 - f
        r = self.cache_not.get(f)
        if r is None:
            r = self.mk(self.var[f], self.NOT(self.lo[f]), self.NOT(self.hi[f]))
            self.cache_not[f] = r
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
        r = self.cache_and.get(key)
        if r is not None:
            return r
        vf, vg = self.var[f], self.var[g]
        v = min(vf, vg)
        f0, f1 = (self.lo[f], self.hi[f]) if vf == v else (f, f)
        g0, g1 = (self.lo[g], self.hi[g]) if vg == v else (g, g)
        r = self.mk(v, self.AND(f0, g0), self.AND(f1, g1))
        self.cache_and[key] = r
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
        r = self.cache_or.get(key)
        if r is not None:
            return r
        vf, vg = self.var[f], self.var[g]
        v = min(vf, vg)
        f0, f1 = (self.lo[f], self.hi[f]) if vf == v else (f, f)
        g0, g1 = (self.lo[g], self.hi[g]) if vg == v else (g, g)
        r = self.mk(v, self.OR(f0, g0), self.OR(f1, g1))
        self.cache_or[key] = r
        return r

    def restrict(self, f, v, val):
        if f < 2 or self.var[f] > v:
            return f
        key = (f, v, val)
        r = self.cache_res.get(key)
        if r is not None:
            return r
        if self.var[f] == v:
            r = self.hi[f] if val else self.lo[f]
        else:
            r = self.mk(self.var[f], self.restrict(self.lo[f], v, val), self.restrict(self.hi[f], v, val))
        self.cache_res[key] = r
        return r

    def exists(self, f, vs):
        vs = tuple(sorted(vs))
        for v in vs:
            f = self.OR(self.restrict(f, v, 0), self.restrict(f, v, 1))
        return f

    def support(self, f):
        seen = set(); out = set(); stack = [f]
        while stack:
            x = stack.pop()
            if x < 2 or x in seen:
                continue
            seen.add(x); out.add(self.var[x])
            stack.append(self.lo[x]); stack.append(self.hi[x])
        return out

    def size(self, f):
        seen = set(); stack = [f]
        while stack:
            x = stack.pop()
            if x < 2 or x in seen:
                continue
            seen.add(x)
            stack.append(self.lo[x]); stack.append(self.hi[x])
        return len(seen)

    def count(self, f, vars_sorted):
        """Number of assignments to vars_sorted (which must contain the support)."""
        pos = {v: i for i, v in enumerate(vars_sorted)}
        n = len(vars_sorted)
        memo = {}
        def c(x):
            # assignments to variables at positions >= level(x)
            if x == 0:
                return 0
            if x == 1:
                return 1
            if x in memo:
                return memo[x]
            i = pos[self.var[x]]
            lo, hi = self.lo[x], self.hi[x]
            li = pos[self.var[lo]] if lo >= 2 else n
            hi_ = pos[self.var[hi]] if hi >= 2 else n
            r = c(lo) * (1 << (li - i - 1)) + c(hi) * (1 << (hi_ - i - 1))
            memo[x] = r
            return r
        if f == 0:
            return 0
        top = pos[self.var[f]] if f >= 2 else n
        return c(f) * (1 << top)

    def parity(self, vs, val):
        """Function: parity of the variables vs equals val."""
        vs = sorted(vs)
        even, odd = 1, 0
        for v in reversed(vs):
            even, odd = self.mk(v, even, odd), self.mk(v, odd, even)
        return odd if val else even

    def constant(self, vs, val):
        f = 1
        for v in sorted(vs, reverse=True):
            f = self.mk(v, 0, f) if val else self.mk(v, f, 0)
        return f

    def clear_caches(self):
        self.cache_and.clear(); self.cache_or.clear(); self.cache_not.clear()
        self.cache_res.clear(); self.cache_ex.clear()
