"""Referee R1's own readers for NEWBORN-FACTS (no import of newborns.py or analyze_nb.py).

- Hist: a regrown history (start, accepted), births of names, fresh births and their newborns.
- Sel: one SAT solver per history with a selector literal per knot, so the stage after m births is read by assuming the
  first m selectors (later knots are switched off; names not yet born are then free).
- grade(words): my own kind test: exactly 24 words; the missed words a coset of a 3-dimensional space holding no single
  name's vector (every part with one name fewer free); the pin is the one two-name condition; class read off the coset.
- census(knots, rng): every five-name set of the kind, by an exact candidate search: for each pair (a, b) and value r of
  a ^ b, a triple (x, y, z) is a candidate when x ^ y ^ z ^ a is constant on sampled states with a ^ b = r (a kind's
  states always satisfy this, so none is missed); candidates are read by SAT and graded.
"""
from itertools import combinations, product
import gzip
import json
import random

import numpy as np
from pysat.solvers import Solver


def lit(v, b):
    return (v + 1) if b else -(v + 1)


def load(path):
    h = json.loads(gzip.decompress(open(path, 'rb').read()))
    start = [tuple(sorted(k)) for k in h['start']]
    acc = [tuple(sorted(k)) for k in h['accepted']]
    return start, acc, h


class Hist:
    def __init__(self, start, acc):
        self.start, self.acc = start, acc
        self.born = {}
        seen = set()
        for k in start:
            for v in k:
                self.born[v] = 0; seen.add(v)
        self.fresh = {}                                   # birth i -> newborn
        self.names_after = [len(seen)]                    # names after m births
        for i, k in enumerate(acc, 1):
            new = [v for v in k if v not in seen]
            assert len(new) <= 1
            for v in new:
                self.born[v] = i; seen.add(v); self.fresh[i] = v
            self.names_after.append(len(seen))
        self.N = len(seen)

    def stage_for_names(self, N):
        """The longest prefix (births) with at most N names."""
        m = 0
        for i in range(len(self.acc) + 1):
            if self.names_after[i] <= N:
                m = i
        return m

    def knots(self, m):
        return self.start + self.acc[:m]


class Sel:
    """Stage after m births = assume the selectors of the start and the first m births."""

    def __init__(self, hist, name='glucose4'):
        self.h = hist
        self.N = hist.N
        self.s = Solver(name=name)
        allk = hist.start + hist.acc
        self.sel = []
        for j, k in enumerate(allk):
            sv = self.N + 1 + j
            self.sel.append(sv)
            self.s.add_clause([v + 1 for v in k] + [-sv]); self.s.add_clause([-(v + 1) for v in k] + [-sv])
        self.cache = {}

    def ass(self, m, drop=None):
        return [sv for j, sv in enumerate(self.sel[:len(self.h.start) + m]) if j != drop]

    def words(self, m, S, drop=None):
        key = (m, tuple(S), drop)
        if key in self.cache:
            return self.cache[key]
        base = self.ass(m, drop)
        out = frozenset(w for w in product((0, 1), repeat=len(S))
                        if self.s.solve(assumptions=base + [lit(v, b) for v, b in zip(S, w)]))
        self.cache[key] = out
        return out

    def is_free(self, m, S):
        return len(self.words(m, S)) == 2 ** len(S)

    def first_change(self, S, lo=0, hi=None):
        """First birth in (lo, hi] at which S's words shrink (bisection; words only shrink), or None."""
        hi = len(self.h.acc) if hi is None else hi
        w0 = self.words(lo, S)
        if self.words(hi, S) == w0:
            return None
        L, R = lo, hi
        while R - L > 1:
            mid = (L + R) // 2
            if self.words(mid, S) == w0:
                L = mid
            else:
                R = mid
        return R

    def first_at_most(self, S, k, hi=None):
        """First birth at which S has at most k words."""
        hi = len(self.h.acc) if hi is None else hi
        if len(self.words(hi, S)) > k:
            return None
        L, R = -1, hi
        while R - L > 1:
            mid = (L + R) // 2
            if len(self.words(mid, S)) <= k:
                R = mid
            else:
                L = mid
        return R

    def changes(self, S, hi=None):
        """Every birth at which S's words shrink, up to hi."""
        hi = len(self.h.acc) if hi is None else hi
        out, lo = [], 0
        while True:
            r = self.first_change(S, lo, hi)
            if r is None:
                return out
            out.append(r); lo = r


def popc(x):
    return bin(x).count('1')


def grade(words):
    """My kind test on five names (words: set of 5-tuples in S's order). Returns (class, pin positions) or None."""
    if len(words) != 24:
        return None
    allw = {int(''.join(map(str, w)), 2) for w in product((0, 1), repeat=5)}
    have = {int(''.join(map(str, w)), 2) for w in words}
    M = sorted(allw - have)
    base = M[0]
    V = {m ^ base for m in M}
    if len(V) != 8 or any((x ^ y) not in V for x in V for y in V):
        return None
    if any((1 << j) in V for j in range(5)):
        return None
    ann = [u for u in range(1, 32) if all(popc(u & v) % 2 == 0 for v in V)]
    w2 = [u for u in ann if popc(u) == 2]
    if len(ann) != 3 or len(w2) != 1:
        return ('odd', None)
    pin = w2[0]
    pos = [i for i in range(5) if pin & (1 << (4 - i))]  # positions in S's order (bit 4 - i is name i)
    i, j = pos
    r = popc(base & pin) % 2                            # a ^ b on the missed words
    u4 = 31 ^ (1 << (4 - j))                            # x ^ y ^ z ^ a with a the first pin name
    c = popc(base & u4) % 2
    cls = 'neq' if r == 1 else ('eq_same' if c == 1 else 'eq_opp')
    return (cls, (i, j))


def f_newborn(sel, m, O, p, q):
    """Words on O + [new name] for a newborn on (p, q) after m births: (o, c) allowed unless every state with O = o has
    p = q = c."""
    U = list(O) + [v for v in (p, q) if v not in O]
    out = set()
    for w in sel.words(m, U):
        val = dict(zip(U, w))
        o = w[:len(O)]
        for c in (0, 1):
            if not (val[p] == c and val[q] == c):
                out.add(o + (c,))
    return frozenset(out)


def to_last(S, x, words):
    i = S.index(x)
    order = [j for j in range(len(S)) if j != i] + [i]
    return frozenset(tuple(w[j] for j in order) for w in words)


def solver_of(knots, name='glucose4'):
    s = Solver(name=name)
    for k in knots:
        s.add_clause([v + 1 for v in k]); s.add_clause([-(v + 1) for v in k])
    return s


def census(knots, rng, nsamp=2000, stats=None):
    """Every kind on the stage given by knots (all names 0..N-1 present). Exact; see the module docstring."""
    names = sorted({v for k in knots for v in k})
    assert names == list(range(len(names)))
    m = len(names)
    s = solver_of(knots)
    rows = set()
    tries = 0
    while len(rows) < nsamp and tries < nsamp * 5:
        tries += 1
        ass = [lit(v, rng.random() < 0.5) for v in rng.sample(names, rng.randint(4, 12))]
        if s.solve(assumptions=ass):
            mod = s.get_model()
            rows.add(tuple(1 if mod[v] > 0 else 0 for v in range(m)))
    X = np.array(sorted(rows), dtype=np.uint8)
    rot = None
    graded = {}
    low = 0
    cand_total = 0
    for a, b in combinations(range(m), 2):
        for r in (0, 1):
            R = X[(X[:, a] ^ X[:, b]) == r]
            if len(R) < 24:                              # top up with states holding a ^ b = r
                extra = set(map(tuple, R.tolist()))
                for t in range(80):
                    va = t % 2
                    ass = [lit(a, va), lit(b, va ^ r)] + [lit(v, rng.random() < 0.5) for v in rng.sample(names, rng.randint(0, 5))]
                    if s.solve(assumptions=ass):
                        mod = s.get_model(); extra.add(tuple(1 if mod[v] > 0 else 0 for v in range(m)))
                    if len(extra) >= 24:
                        break
                R = np.array(sorted(extra), dtype=np.uint8) if extra else np.zeros((0, m), np.uint8)
            if len(R) < 8:
                # a kind with this pin needs 8 distinct words with a ^ b = r, hence 8 distinct states; check exactly
                st = set(map(tuple, R.tolist()))
                t2 = solver_of(knots)
                for t in range(2):
                    while len(st) < 8 and t2.solve(assumptions=[lit(a, t), lit(b, t ^ r)]):
                        mod = t2.get_model(); w = tuple(1 if mod[v] > 0 else 0 for v in range(m))
                        st.add(w); t2.add_clause([-lit(v, w[v]) for v in range(m)])
                t2.delete()
                if len(st) < 8:
                    low += 1
                    continue
                R = np.array(sorted(st), dtype=np.uint8)
            D = R ^ R[0]
            P = np.packbits(D, axis=0)                   # (bytes, m)
            pad = (-P.shape[0]) % 8
            if pad:
                P = np.vstack([P, np.zeros((pad, m), np.uint8)])
            W = np.ascontiguousarray(P.T).view(np.uint64)  # (m, words)
            nw = W.shape[1]
            sh = (np.arange(nw, dtype=np.uint64) * np.uint64(11)) % np.uint64(64)
            Wr = (W << sh) | (W >> ((np.uint64(64) - sh) % np.uint64(64)))
            Wr = np.where(sh == 0, W, Wr)
            h = np.bitwise_xor.reduce(Wr, axis=1)
            oth = np.array([v for v in range(m) if v != a and v != b])
            ho = h[oth]
            I, J = np.triu_indices(len(oth), 1)
            t = ho[I] ^ ho[J] ^ h[a]
            order = np.argsort(ho, kind='stable'); hs = ho[order]
            pos = np.searchsorted(hs, t)
            posc = np.minimum(pos, len(hs) - 1)
            hit = np.flatnonzero(hs[posc] == t)
            for q in hit:
                x, y = int(oth[I[q]]), int(oth[J[q]])
                p_ = int(pos[q])
                while p_ < len(hs) and hs[p_] == t[q]:
                    z = int(oth[order[p_]])
                    p_ += 1
                    if z <= y:
                        continue
                    if not np.array_equal(W[x] ^ W[y] ^ W[z], W[a]):
                        continue
                    cand_total += 1
                    key = tuple(sorted((a, b, x, y, z)))
                    if key in graded:
                        continue
                    # read the candidate's words, stopping above 24
                    seen = {tuple(int(c) for c in rr) for rr in X[:, list(key)].tolist()}
                    allowed = set(seen)
                    over = len(allowed) > 24
                    if not over:
                        for w in product((0, 1), repeat=5):
                            if w in allowed:
                                continue
                            if s.solve(assumptions=[lit(v, bb) for v, bb in zip(key, w)]):
                                allowed.add(w)
                                if len(allowed) > 24:
                                    over = True
                                    break
                    graded[key] = None if over else grade(allowed)
    s.delete()
    if stats is not None:
        stats.update(rows=len(X), low_pairs=low, candidates=cand_total, graded=len(graded))
    return {k: v for k, v in graded.items() if v}


class Gate:
    """Held pairs, followers and co-follower refusals, kept by my own code (not growth.Held)."""

    def __init__(self, knots=()):
        self.fol = {}                                     # pair -> set of followers
        self.cen = {}                                     # name -> set of pairs it follows
        for k in knots:
            self.add(k)

    def add(self, k):
        a, b, c = sorted(k)
        for (u, v), z in (((a, b), c), ((a, c), b), ((b, c), a)):
            self.fol.setdefault((u, v), set()).add(z)
            self.cen.setdefault(z, set()).add((u, v))

    def refused(self, p, q):
        return bool(self.cen.get(p, set()) & self.cen.get(q, set()))

    def admitted(self):
        return sum(1 for (u, v) in self.fol if not self.refused(u, v))
