"""Missing tables as reduced ordered decision diagrams, the payment law and the free-draw weighting.

Names are positive integers and serve as the variable order: a smaller name is read first.
Fresh names of an issue are always larger than every living name, so an issue sits below
everything older. A table is the diagram of its MISSING words on the living names.

The payment law (counts.md, check_counts.move): pay living names a, b with q fresh names W.
A word (s, y), s on the other living names and y on W, is missing afterwards exactly when
y is not constant and (s, p) was missing for both fillings p of {a, b} with parity 1 + |y|.
"""
from fractions import Fraction as Q
from itertools import combinations

INF = 1 << 30


class Diagrams:
    def __init__(self):
        self.var = [INF, INF]
        self.lo = [0, 0]
        self.hi = [0, 0]
        self.unique = {}
        self.memo = {}

    # -- construction -------------------------------------------------------------
    def mk(self, v, l, h):
        if l == h:
            return l
        key = (v, l, h)
        r = self.unique.get(key)
        if r is None:
            r = len(self.var)
            self.var.append(v)
            self.lo.append(l)
            self.hi.append(h)
            self.unique[key] = r
        return r

    def from_words(self, names, words):
        """names: increasing list; words: set of tuples of bits in that order."""
        names = list(names)
        def build(i, ws):
            if not ws:
                return 0
            if i == len(names):
                return 1
            w0 = {w for w in ws if w[i] == 0}
            w1 = {w for w in ws if w[i] == 1}
            return self.mk(names[i], build(i + 1, w0), build(i + 1, w1))
        return build(0, {tuple(w) for w in words})

    def automaton(self, names, start, step, accept):
        """Diagram of a predicate on names read by a finite automaton."""
        names = list(names)
        cache = {}
        def build(i, state):
            key = (i, state)
            if key in cache:
                return cache[key]
            if i == len(names):
                r = 1 if accept(state) else 0
            else:
                r = self.mk(names[i], build(i + 1, step(state, 0)), build(i + 1, step(state, 1)))
            cache[key] = r
            return r
        return build(0, start)

    def odd(self, names):
        return self.automaton(names, 0, lambda s, b: s ^ b, lambda s: s == 1)

    def even_mixed(self, names):
        # state: (parity, seen a zero, seen a one)
        return self.automaton(names, (0, 0, 0),
                              lambda s, b: (s[0] ^ b, s[1] | (b == 0), s[2] | (b == 1)),
                              lambda s: s == (0, 1, 1))

    # -- operations ---------------------------------------------------------------
    def AND(self, f, g):
        if f == 0 or g == 0:
            return 0
        if f == 1:
            return g
        if g == 1 or f == g:
            return f
        if f > g:
            f, g = g, f
        key = ('&', f, g)
        r = self.memo.get(key)
        if r is not None:
            return r
        vf, vg = self.var[f], self.var[g]
        v = min(vf, vg)
        f0, f1 = (self.lo[f], self.hi[f]) if vf == v else (f, f)
        g0, g1 = (self.lo[g], self.hi[g]) if vg == v else (g, g)
        r = self.mk(v, self.AND(f0, g0), self.AND(f1, g1))
        self.memo[key] = r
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
        key = ('|', f, g)
        r = self.memo.get(key)
        if r is not None:
            return r
        vf, vg = self.var[f], self.var[g]
        v = min(vf, vg)
        f0, f1 = (self.lo[f], self.hi[f]) if vf == v else (f, f)
        g0, g1 = (self.lo[g], self.hi[g]) if vg == v else (g, g)
        r = self.mk(v, self.OR(f0, g0), self.OR(f1, g1))
        self.memo[key] = r
        return r

    def restrict(self, f, a, x, b, y):
        """Cofactor: name a set to x and name b set to y (a < b)."""
        if a > b:
            a, x, b, y = b, y, a, x
        key = ('r', f, a, x, b, y)
        r = self.memo.get(key)
        if r is not None:
            return r
        v = self.var[f]
        if v > b:
            r = f
        elif v == a:
            r = self.restrict(self.hi[f] if x else self.lo[f], a, x, b, y)
        elif v == b:
            r = self.hi[f] if y else self.lo[f]
        else:
            r = self.mk(v, self.restrict(self.lo[f], a, x, b, y), self.restrict(self.hi[f], a, x, b, y))
        self.memo[key] = r
        return r

    def complement_names(self, f):
        """Image of the table under complementing every letter."""
        key = ('c', f)
        r = self.memo.get(key)
        if r is not None:
            return r
        if f < 2:
            return f
        r = self.mk(self.var[f], self.complement_names(self.hi[f]), self.complement_names(self.lo[f]))
        self.memo[key] = r
        return r

    # -- reading ------------------------------------------------------------------
    def count(self, f, names):
        names = sorted(names)
        pos = {v: i for i, v in enumerate(names)}
        n = len(names)
        cache = {}
        def level(g):
            return n if g < 2 else pos[self.var[g]]
        def c(g):
            if g == 0:
                return 0
            if g == 1:
                return 1
            if g in cache:
                return cache[g]
            i = pos[self.var[g]]
            r = (c(self.lo[g]) << (level(self.lo[g]) - i - 1)) + (c(self.hi[g]) << (level(self.hi[g]) - i - 1))
            cache[g] = r
            return r
        if f == 0:
            return 0
        return c(f) << level(f)

    def least(self, f):
        """Least weight of a missing word and the number of such words (skipped names read 0)."""
        cache = {}
        def m(g):
            if g == 0:
                return (INF, 0)
            if g == 1:
                return (0, 1)
            if g in cache:
                return cache[g]
            a = m(self.lo[g])
            b = m(self.hi[g])
            b = (b[0] + 1, b[1])
            if a[0] < b[0]:
                r = a
            elif b[0] < a[0]:
                r = b
            else:
                r = (a[0], a[1] + b[1])
            cache[g] = r
            return r
        return m(f)

    def words(self, f, names):
        """Every missing word as an integer, bit i for names[i] (only for small tables)."""
        names = sorted(names)
        pos = {v: i for i, v in enumerate(names)}
        out = []
        def walk(g, i, acc):
            if g == 0:
                return
            if i == len(names):
                out.append(acc)
                return
            v = names[i]
            if g == 1 or self.var[g] != v:
                walk(g, i + 1, acc)
                walk(g, i + 1, acc | (1 << i))
            else:
                walk(self.lo[g], i + 1, acc)
                walk(self.hi[g], i + 1, acc | (1 << i))
        walk(f, 0, 0)
        return out


class State:
    """A whole opening: the diagram of missing words and its living names."""

    def __init__(self, D, f, names):
        self.D = D
        self.f = f
        self.names = sorted(names)

    def pay(self, a, b, q, W=None):
        D = self.D
        assert a in self.names and b in self.names and a != b and q % 2 == 0 and q >= 4
        top = max(self.names)
        if W is None:
            W = list(range(top + 1, top + 1 + q))
        assert len(W) == q and min(W) > top
        A = D.AND(D.restrict(self.f, a, 0, b, 0), D.restrict(self.f, a, 1, b, 1))
        B = D.AND(D.restrict(self.f, a, 0, b, 1), D.restrict(self.f, a, 1, b, 0))
        g = D.OR(D.AND(A, D.odd(W)), D.AND(B, D.even_mixed(W)))
        rest = [v for v in self.names if v not in (a, b)]
        return State(D, g, rest + W), W

    def legal(self, a, b):
        D = self.D
        A = D.AND(D.restrict(self.f, a, 0, b, 0), D.restrict(self.f, a, 1, b, 1))
        if A:
            return True
        return bool(D.AND(D.restrict(self.f, a, 0, b, 1), D.restrict(self.f, a, 1, b, 0)))

    def menu(self):
        partners = {v: set() for v in self.names}
        for a, b in combinations(self.names, 2):
            if self.legal(a, b):
                partners[a].add(b)
                partners[b].add(a)
        eligible = [v for v in self.names if partners[v]]
        return partners, eligible

    def price(self, a, b, menu=None):
        partners, eligible = menu or self.menu()
        if b not in partners[a]:
            return Q(0)
        return (Q(1, len(partners[a])) + Q(1, len(partners[b]))) / len(eligible)

    def size(self):
        return self.D.count(self.f, self.names)

    def least(self):
        return self.D.least(self.f)


def seed_state(D, m, missing):
    """missing: set of integers on m names, bit i-1 for name i (names 1..m)."""
    names = list(range(1, m + 1))
    ws = {tuple((w >> (i - 1)) & 1 for i in names) for w in missing}
    return State(D, D.from_words(names, ws), names)


def pieces_signs(D, opening, record, q):
    """For each piece of opening names under the record (a list of payer pairs), whether
    its private history still admits opening sum 0 and opening sum 1. The private good
    words of sum t are the evolution of the formal table of all words of parity t on the
    piece's opening names (iterated two-filling identity), computed piece by piece."""
    parent = {v: v for v in opening}
    def find(v):
        while parent[v] != v:
            parent[v] = parent[parent[v]]
            v = parent[v]
        return v
    owner = {v: v for v in opening}   # living name -> an opening name of its piece
    living = list(opening)
    top = max(opening)
    births = []
    for a, b in record:
        ra, rb = find(owner[a]), find(owner[b])
        parent[ra] = rb
        W = list(range(top + 1, top + 1 + q))
        top += q
        for w in W:
            owner[w] = rb
        living = [v for v in living if v not in (a, b)] + W
        births.append((a, b, W))
    groups = {}
    for v in opening:
        groups.setdefault(find(v), []).append(v)
    out = {}
    for root, members in groups.items():
        signs = []
        for t in (0, 1):
            ws = set()
            for w in range(1 << len(members)):
                if bin(w).count('1') % 2 == t:
                    ws.add(tuple((w >> i) & 1 for i in range(len(members))))
            st = State(D, D.from_words(sorted(members), ws), sorted(members))
            alive = set(members)
            for a, b, W in births:
                if a in alive and b in alive:
                    st, _ = st.pay(a, b, q, W)
                    alive = (alive - {a, b}) | set(W)
                else:
                    assert a not in alive and b not in alive
            signs.append(bool(st.f))
        out[tuple(sorted(members))] = signs
    return out
