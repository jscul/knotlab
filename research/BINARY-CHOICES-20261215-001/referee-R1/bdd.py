"""A small reduced ordered decision diagram for MISSING-word sets, written for this referee job.
Larger names sit nearer the root.  Node 0 is the empty set, node 1 the set of all words on the
variables below (a skipped variable is free).  For lists with full one-letter erasures a
skipped variable never occurs on a path to 1 except below the lowest living name."""
import sys
sys.setrecursionlimit(100000)


class DD:
    def __init__(self):
        self.var = [10 ** 9, 10 ** 9]
        self.lo = [0, 1]
        self.hi = [0, 1]
        self.unique = {}
        self.and_memo = {}
        self.res_memo = {}

    def mk(self, v, lo, hi):
        if lo == hi:
            return lo
        key = (v, lo, hi)
        r = self.unique.get(key)
        if r is None:
            r = len(self.var)
            self.var.append(v)
            self.lo.append(lo)
            self.hi.append(hi)
            self.unique[key] = r
        return r

    def AND(self, a, b):
        if a == 0 or b == 0:
            return 0
        if a == 1:
            return b
        if b == 1:
            return a
        if a == b:
            return a
        if a > b:
            a, b = b, a
        key = (a, b)
        r = self.and_memo.get(key)
        if r is not None:
            return r
        va, vb = self.var[a], self.var[b]
        if va == vb:
            r = self.mk(va, self.AND(self.lo[a], self.lo[b]), self.AND(self.hi[a], self.hi[b]))
        elif va > vb:
            r = self.mk(va, self.AND(self.lo[a], b), self.AND(self.hi[a], b))
        else:
            r = self.mk(vb, self.AND(a, self.lo[b]), self.AND(a, self.hi[b]))
        self.and_memo[key] = r
        return r

    def restrict(self, h, v, val):
        """Cofactor h | name v = val (the name v disappears)."""
        if h < 2 or self.var[h] < v:
            return h
        key = (h, v, val)
        r = self.res_memo.get(key)
        if r is not None:
            return r
        if self.var[h] == v:
            r = self.hi[h] if val else self.lo[h]
        else:
            r = self.mk(self.var[h], self.restrict(self.lo[h], v, val), self.restrict(self.hi[h], v, val))
        self.res_memo[key] = r
        return r

    def from_words(self, names, words):
        """names: list of names; words: set of tuples of letters aligned with names."""
        order = sorted(range(len(names)), key=lambda i: -names[i])

        def build(depth, ws):
            if not ws:
                return 0
            if depth == len(order):
                return 1
            i = order[depth]
            lo = [w for w in ws if w[i] == 0]
            hi = [w for w in ws if w[i] == 1]
            return self.mk(names[i], build(depth + 1, lo), build(depth + 1, hi))
        return build(0, list(words))

    def words(self, h, names):
        """Enumerate missing words (small lists only)."""
        names = sorted(names, reverse=True)
        out = []

        def rec(node, k, cur):
            if node == 0:
                return
            if k == len(names):
                assert node == 1
                out.append(dict(cur))
                return
            v = names[k]
            if node > 1 and self.var[node] == v:
                cur[v] = 0; rec(self.lo[node], k + 1, cur)
                cur[v] = 1; rec(self.hi[node], k + 1, cur)
            else:
                for b in (0, 1):
                    cur[v] = b; rec(node, k + 1, cur)
            cur.pop(v, None)
        rec(h, 0, {})
        return out

    def size(self, h):
        seen = set()
        st = [h]
        while st:
            x = st.pop()
            if x < 2 or x in seen:
                continue
            seen.add(x)
            st += [self.lo[x], self.hi[x]]
        return len(seen)

    def clear_memos(self):
        self.and_memo.clear()
        self.res_memo.clear()


def pair_menu(dd, h, names):
    """All pairs {i, j} such that two missing words differ exactly at i and j, by one traversal.
    S(n): such pairs inside node n.  T(u, v): names where a word of u and a word of v (same lower
    names) differ at exactly that one name.  Skipped names are expanded as free."""
    names = sorted(names, reverse=True)
    level = {x: k for k, x in enumerate(names)}
    common_memo, T_memo, S_memo = {}, {}, {}

    def kids(n, x):
        if n < 2 or dd.var[n] < x:
            return n, n
        assert dd.var[n] == x
        return dd.lo[n], dd.hi[n]

    def common(u, v):
        if u == 0 or v == 0:
            return False
        if u == v or u == 1 or v == 1:
            return True
        key = (u, v) if u < v else (v, u)
        r = common_memo.get(key)
        if r is None:
            r = dd.AND(u, v) != 0
            common_memo[key] = r
        return r

    def T(u, v, k):
        # u, v describe word sets on names[k:]
        if u == 0 or v == 0 or k == len(names):
            return frozenset()
        key = (u, v, k) if u <= v else (v, u, k)
        r = T_memo.get(key)
        if r is not None:
            return r
        x = names[k]
        u0, u1 = kids(u, x)
        v0, v1 = kids(v, x)
        r = T(u0, v0, k + 1) | T(u1, v1, k + 1)
        if common(u0, v1) or common(u1, v0):
            r = r | {x}
        r = frozenset(r)
        T_memo[key] = r
        return r

    def S(n, k):
        if n == 0 or k == len(names):
            return frozenset()
        key = (n, k)
        r = S_memo.get(key)
        if r is not None:
            return r
        x = names[k]
        a, b = kids(n, x)
        r = S(a, k + 1) | S(b, k + 1) | frozenset(frozenset((x, y)) for y in T(a, b, k + 1))
        S_memo[key] = r
        return r
    pairs = S(h, 0)
    adj = {x: set() for x in names}
    for pr in pairs:
        i, j = tuple(pr)
        adj[i].add(j)
        adj[j].add(i)
    return adj
