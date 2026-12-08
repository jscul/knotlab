"""Referee R1 (PLANT-WEAVE-JOIN): an own implementation of the A454 menu, written from the register entry
(docs/ASSUMPTIONS.md, A454). Imports nothing from the study or from research/ROUGH-WEAVE-20261206-001A.

A stage is a list of written knots (sorted triples). Everything is recomputed from the rows:
  held(p)   number of written knots holding the pair p
  count(x)  number of written knots holding the name x
  nbr(x)    names sharing a knot with x
  once(x)   names y with held(x, y) == 1
Menu (one slot per distinct knot):
  fresh   (u, v, N) for every pair held exactly once, N the next name
  close   at x with once(x) == {u, v}, count(x) odd and >= 3, (u, x, v) unwritten, and
          either held(u, v) == 0 and nbr(u) & nbr(v) == {x}
          or held(u, v) == 1 with once(u) == {x, v}, once(v) == {x, u}, count(u), count(v) odd and >= 3.
"""
from collections import Counter, defaultdict
from itertools import combinations


def key(t):
    return tuple(sorted(t))


class Stage:
    def __init__(self, knots=()):
        self.rows, self.written = [], set()
        self.held, self.count, self.nbr = Counter(), Counter(), defaultdict(set)
        self.N = 0
        for k in knots:
            self.add(k)

    def add(self, k):
        k = key(k)
        assert len(set(k)) == 3 and k not in self.written
        self.rows.append(k)
        self.written.add(k)
        for x in k:
            self.count[x] += 1
        for u, v in combinations(k, 2):
            self.held[(u, v)] += 1
            self.nbr[u].add(v)
            self.nbr[v].add(u)
        self.N = max(self.N, k[2] + 1)

    def h(self, u, v):
        return self.held.get(key((u, v)), 0)

    def once(self, x):
        return {y for y in self.nbr[x] if self.h(x, y) == 1}

    def odd3(self, x):
        c = self.count[x]
        return c >= 3 and c % 2 == 1

    def why_not_close(self, x, u, v):
        """None if (u, x, v) is a legal close at x; else the first clause it breaks."""
        t = key((u, x, v))
        if t in self.written:
            return 'written'
        if self.once(x) != {u, v}:
            return 'not the two once-held partners of the centre'
        if not self.odd3(x):
            return 'centre count not odd >= 3'
        hv = self.h(u, v)
        if hv == 0:
            common = self.nbr[u] & self.nbr[v]
            return None if common == {x} else f'common-neighbour guard (common {sorted(common)})'
        if hv == 1:
            ok = self.once(u) == {x, v} and self.once(v) == {x, u} and self.odd3(u) and self.odd3(v)
            return None if ok else 'final close conditions'
        return 'partners held twice'

    def legal(self, k):
        """(legal, reason)."""
        k = key(k)
        if k in self.written:
            return False, 'written'
        if k[2] >= self.N:
            if k[2] != self.N or any(x >= self.N for x in k[:2]):
                return False, 'fresh name not the next name'
            return (self.h(k[0], k[1]) == 1), f'fresh on a pair held {self.h(k[0], k[1])} times'
        reasons = []
        for x in k:
            u, v = [y for y in k if y != x]
            r = self.why_not_close(x, u, v)
            if r is None:
                return True, f'close at {x}'
            reasons.append(f'at {x}: {r}')
        return False, '; '.join(reasons)

    def menu(self):
        out = {(u, v, self.N) for (u, v), c in self.held.items() if c == 1}
        for x in list(self.nbr):
            o = self.once(x)
            if len(o) == 2:
                u, v = sorted(o)
                if self.why_not_close(x, u, v) is None:
                    out.add(key((u, x, v)))
        return out
