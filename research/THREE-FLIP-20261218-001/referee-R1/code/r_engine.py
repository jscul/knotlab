"""Referee R1 of THREE-FLIP-20261218-001: an engine of my own.  Imports nothing from the study's bench/.

The variant law (cap three by default): knot 0 holds names 1..8; birth k on available x != y makes knot k holding x, y
and the fresh names 9+6(k-1) .. 9+6(k-1)+5; a name is available with fewer than `cap` holders.

Syndrome classes, my way.  I never store the basis of R (the span of the spent names' holder vectors).  Instead every
knot m carries canon[m], the unique representative of e_m modulo R that is zero at every pivot.  A name's class key is
the XOR of canon[h] over its holders.  When a name is spent its holder vector r gives c = XOR canon[h]; if c != 0, a
pivot p (a set bit of c: 'high' or 'low', a parameter) is chosen and EVERY knot whose canon has bit p set takes canon ^= c
(a full scan, no shortcut from Lemma T1).  The added vectors restricted to the pivots form a unit-triangular matrix, so
the representatives are unique and the partition into classes does not depend on the pivot rule.

The menus are computed from the class keys directly:
  F: key(x) == key(y) != 0;  T: key(x), key(y) nonzero, different, and some available z has key(z) = key(x) ^ key(y).
"""
import random
from bisect import bisect_left, insort
from collections import deque


class Eng:
    def __init__(self, cap=3, pivot='high'):
        self.cap = cap
        self.pivot = pivot
        self.K = 1
        self.canon = [1]                  # canon[m]: representative of e_m
        self.holders = {n: [0] for n in range(1, 9)}
        self.origin = {n: 0 for n in range(1, 9)}
        self.live = list(range(1, 9))      # sorted available names
        self.held = [set(range(1, 9))]     # knot -> available names it holds
        self.key = {n: 1 for n in range(1, 9)}
        self.cls = {1: set(range(1, 9))}   # key -> available names
        self.adj = [set()]                 # knot graph
        self.rank = 0
        self.next = 9

    # ---------------------------------------------------------------- keys and classes
    def _set_key(self, n, k):
        old = self.key.get(n)
        if old is not None:
            s = self.cls[old]
            s.discard(n)
            if not s:
                del self.cls[old]
        self.key[n] = k
        self.cls.setdefault(k, set()).add(n)

    def _drop(self, n):
        old = self.key.pop(n)
        s = self.cls[old]
        s.discard(n)
        if not s:
            del self.cls[old]

    def _key_of(self, n):
        v = 0
        for h in self.holders[n]:
            v ^= self.canon[h]
        return v

    def _add_relation(self, holders):
        c = 0
        for h in holders:
            c ^= self.canon[h]
        if c == 0:
            return False
        p = (c.bit_length() - 1) if self.pivot == 'high' else ((c & -c).bit_length() - 1)
        changed = []
        for m in range(self.K):
            if (self.canon[m] >> p) & 1:
                self.canon[m] ^= c
                changed.append(m)
        self.rank += 1
        names = set()
        for m in changed:
            names |= self.held[m]
        for n in names:
            self._set_key(n, self._key_of(n))
        return True

    def birth(self, x, y):
        assert x != y and x in self.key and y in self.key
        k = self.K
        info = dict(a=self.key[x], b=self.key[y], hx=len(self.holders[x]), hy=len(self.holders[y]),
                    ox=self.origin[x], oy=self.origin[y], nx=self.holders[x][-1], ny=self.holders[y][-1],
                    holders_x=tuple(self.holders[x]), holders_y=tuple(self.holders[y]))
        self.K += 1
        self.canon.append(1 << k)
        self.held.append(set())
        self.adj.append(set())
        for v in (x, y):
            for h in self.holders[v]:
                self.adj[k].add(h)
                self.adj[h].add(k)
        spent = []
        for v in (x, y):
            self.holders[v].append(k)
            if len(self.holders[v]) >= self.cap:
                spent.append(v)
                for h in self.holders[v]:
                    self.held[h].discard(v)
                self._drop(v)
                del self.live[bisect_left(self.live, v)]
            else:
                self.held[k].add(v)
                self._set_key(v, self._key_of(v))
        fresh = list(range(self.next, self.next + 6))
        self.next += 6
        for f in fresh:
            self.holders[f] = [k]
            self.origin[f] = k
            self.held[k].add(f)
            self._set_key(f, 1 << k)
            self.live.append(f)
        rank0 = self.rank
        for v in spent:
            self._add_relation(self.holders[v])
        info['spent'] = len(spent)
        info['rank_up'] = self.rank - rank0
        info['fresh'] = fresh
        return info

    # ---------------------------------------------------------------- menus
    def F_part(self, x):
        a = self.key[x]
        if a == 0:
            return set()
        return self.cls[a] - {x}

    def T_classes(self, a):
        if a == 0:
            return []
        cl = self.cls
        return [b for b in cl if b != 0 and b != a and (a ^ b) in cl]

    def partners(self, x, menu):
        a = self.key[x]
        out = set()
        if a == 0:
            return out
        if 'F' in menu:
            out |= self.cls[a]
            out.discard(x)
        if 'T' in menu:
            for b in self.T_classes(a):
                out |= self.cls[b]
        return out

    def T_nonempty(self):
        cl = self.cls
        keys = [k for k in cl if k]
        ks = set(keys)
        for i, a in enumerate(keys):
            for b in keys[i + 1:]:
                if (a ^ b) in ks:
                    return True
        return False

    def partition(self):
        """The partition of available names into classes, as a set of frozensets, with the zero class marked."""
        return {frozenset(v) for v in self.cls.values()}, frozenset(self.cls.get(0, ()))


def steps(adj, A, B):
    A, B = set(A), set(B)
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


# -------------------------------------------------------------------- draws
class StudyProtocolDraw:
    """The study's rejection draw, call for call, re-implemented on my engine so that its tapes can be replayed pair
    for pair: x = live[_randbelow(L)], rejected if its class is 0 or it has no partner; y = sorted(partners)[_randbelow];
    after 200 rejections an explicit eligible list; under 'TF' an empty T falls back to F.  blind: two _randbelow."""

    def __init__(self, eng, menu, seed, draw='named'):
        self.e = eng
        self.menu = menu
        self.rng = random.Random(seed)
        self.fallback = 0
        self.draw = draw

    def _pick(self, x, part):
        rb = self.rng._randbelow
        if self.draw != 'witness':
            return part[rb(len(part))]
        e = self.e
        a = e.key[x]
        w = [1 if e.key[y] == a else len(e.cls[a ^ e.key[y]]) for y in part]
        r = rb(sum(w))
        for y, wy in zip(part, w):
            if r < wy:
                return y
            r -= wy

    def _ok(self, menu, x, y):
        e = self.e
        a, b = e.key[x], e.key[y]
        F = a != 0 and a == b
        T = a != 0 and b != 0 and a != b and (a ^ b) in e.cls
        return (F and 'F' in menu) or (T and 'T' in menu)

    def _pair(self):
        e, rb = self.e, self.rng._randbelow
        menu = self.menu
        if menu == 'TF':
            if e.T_nonempty():
                menu = 'T'
            else:
                self.fallback += 1
                menu = 'F'
        while True:
            L = len(e.live)
            ix = rb(L)
            j = rb(L - 1)
            x, y = e.live[ix], e.live[j if j < ix else j + 1]
            if self._ok(menu, x, y):
                return x, y, ('F' if e.key[x] == e.key[y] else 'T')

    def next(self):
        e, rng = self.e, self.rng
        rb = rng._randbelow
        if self.draw == 'pair' and self.menu != 'blind':
            return self._pair()
        if self.menu == 'blind':
            L = len(e.live)
            ix = rb(L)
            j = rb(L - 1)
            return e.live[ix], e.live[j if j < ix else j + 1], 'B'
        menu, fall = (('T', 'F') if self.menu == 'TF' else (self.menu, None))
        tries = 0
        while True:
            x = e.live[rb(len(e.live))]
            tries += 1
            if e.key[x] != 0:
                part = e.partners(x, menu)
                if part:
                    part = sorted(part)
                    y = self._pick(x, part)
                    return x, y, ('F' if e.key[x] == e.key[y] else 'T')
            if tries >= 200:
                elig = [n for n in e.live if e.partners(n, menu)]
                if elig:
                    x = elig[rb(len(elig))]
                    part = sorted(e.partners(x, menu))
                    y = self._pick(x, part)
                    return x, y, ('F' if e.key[x] == e.key[y] else 'T')
                if fall is None:
                    return None
                self.fallback += 1
                menu, fall, tries = fall, None, 0


class MyDraw:
    """The named draw with my own random calls (numpy generator): x uniformly among names with a partner (by
    rejection with uniform x over the available names, which has the same law), y uniformly among its partners.
    blind: a uniform pair of distinct available names."""

    def __init__(self, eng, menu, seed):
        import numpy as np
        self.e = eng
        self.menu = menu
        self.g = np.random.default_rng(seed)
        self.fallback = 0

    def next(self):
        e, g = self.e, self.g
        L = len(e.live)
        if self.menu == 'blind':
            i, j = g.choice(L, size=2, replace=False)
            return e.live[int(i)], e.live[int(j)], 'B'
        menu = self.menu
        if menu == 'TF':
            menu = 'T'
        tries = 0
        while True:
            x = e.live[int(g.integers(L))]
            tries += 1
            part = e.partners(x, menu)
            if part:
                part = sorted(part)
                y = part[int(g.integers(len(part)))]
                return x, y, ('F' if e.key[x] == e.key[y] else 'T')
            if tries >= 400:
                elig = [n for n in e.live if e.partners(n, menu)]
                if elig:
                    x = elig[int(g.integers(len(elig)))]
                    part = sorted(e.partners(x, menu))
                    y = part[int(g.integers(len(part)))]
                    return x, y, ('F' if e.key[x] == e.key[y] else 'T')
                if menu == 'T':
                    self.fallback += 1
                    menu = 'F'
                    tries = 0
                else:
                    return None
