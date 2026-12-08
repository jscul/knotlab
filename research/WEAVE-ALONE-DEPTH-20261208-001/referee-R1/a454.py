"""Referee R1: an independent implementation of the A454 rule (docs/ASSUMPTIONS.md, A454), written from the register's
statement and checked against the stored samples; it does not import or copy research/ROUGH-WEAVE-20261206-001A.

Stage: a list of written knots (sorted triples). Derived from the rows alone:
  h(p)      number of written knots holding pair p
  inc(x)    number of written knots holding name x
  nb(x)     names sharing at least one knot with x
  once(x)   names y with h(x, y) == 1
Offers (each distinct knot one slot):
  fresh     (u, v, N) for every pair held exactly once, N = the next name (number of names so far)
  close     at a name x with once(x) == {u, v} (exactly two), inc(x) odd and >= 3, knot (u, x, v) unwritten, and either
            h(u, v) == 0 and nb(u) & nb(v) == {x}, or h(u, v) == 1 with once(u) == {x, v}, once(v) == {x, u} and inc(u),
            inc(v) odd and >= 3 (the final close of three once-held pairs).
`loose=True` reads "two once-held pairs at x" as any two of x's once-held partners (only matters off A454 histories).
"""
from collections import Counter, defaultdict
from itertools import combinations


def srt(t):
    return tuple(sorted(t))


class Stage:
    def __init__(self, knots=()):
        self.knots = []
        self.kset = set()
        self.h = Counter()
        self.inc = Counter()
        self.nb = defaultdict(set)
        self.names = 0
        for k in knots:
            self.add(k)

    def add(self, k):
        k = srt(k)
        assert len(set(k)) == 3
        self.knots.append(k)
        self.kset.add(k)
        for x in k:
            self.inc[x] += 1
        for u, v in combinations(k, 2):
            self.h[(u, v)] += 1
            self.nb[u].add(v)
            self.nb[v].add(u)
        self.names = max(self.names, k[2] + 1)

    def hp(self, u, v):
        return self.h.get((u, v) if u < v else (v, u), 0)

    def once(self, x):
        return {y for y in self.nb[x] if self.hp(x, y) == 1}

    def odd3(self, x):
        return self.inc[x] >= 3 and self.inc[x] % 2 == 1

    def fresh_pairs(self):
        return sorted(p for p, m in self.h.items() if m == 1)

    def close_at(self, x, u, v):
        t = srt((u, x, v))
        if t in self.kset or not self.odd3(x):
            return None
        m = self.hp(u, v)
        if m == 0:
            return t if self.nb[u] & self.nb[v] == {x} else None
        if m == 1:
            ok = (self.once(u) == {x, v} and self.once(v) == {x, u} and self.odd3(u) and self.odd3(v))
            return t if ok else None
        return None

    def closes(self, loose=False):
        out = set()
        for x in list(self.nb):
            o = self.once(x)
            if len(o) == 2 or (loose and len(o) > 2):
                for u, v in combinations(sorted(o), 2):
                    t = self.close_at(x, u, v)
                    if t is not None:
                        out.add(t)
        return out

    def offers(self, loose=False):
        N = self.names
        return {(u, v, N) for u, v in self.fresh_pairs()} | self.closes(loose)

    def judge(self, k, loose=False):
        """Is knot k an A454 move on this stage? Returns (legal, kind, reason)."""
        k = srt(k)
        if k in self.kset:
            return False, 'repeat', 'knot already written'
        z = k[2]
        if z >= self.names:
            if z != self.names:
                return False, 'fresh', 'fresh name is not the next name'
            m = self.hp(k[0], k[1])
            return m == 1, 'fresh', f'fresh on a pair held {m} times'
        legal = k in self.closes(loose)
        held = [self.hp(*p) for p in combinations(k, 2)]
        return legal, 'old', f'old knot, pairs held {held} before'


def replay_check(knots, stop=None):
    """Replay a history from its first knot; return the index of the first knot that is not an offer (None if all are)."""
    st = Stage([knots[0]])
    n = len(knots) if stop is None else stop
    for i in range(1, n):
        k = srt(knots[i])
        if k not in st.offers():
            return i, st
        st.add(k)
    return None, st


def is_offer(st, k, loose=False):
    """Same test as `k in st.offers(loose)`, looking only at the three names of k."""
    k = srt(k)
    if k in st.kset:
        return False
    if k[2] >= st.names:
        return k[2] == st.names and st.hp(k[0], k[1]) == 1
    for x in k:
        u, v = [y for y in k if y != x]
        o = st.once(x)
        if (o == {u, v} or (loose and {u, v} <= o)) and st.close_at(x, u, v) is not None:
            return True
    return False


def replay_fast(knots, stop=None):
    st = Stage([knots[0]])
    n = len(knots) if stop is None else stop
    for i in range(1, n):
        if not is_offer(st, knots[i]):
            return i, st
        st.add(knots[i])
    return None, st
