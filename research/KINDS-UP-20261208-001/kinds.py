"""Kinds of fact read straight from a stage's allowed states, with no reader and no birth order.

A stage is a list of not-all-equal knots. An *implied knot* is a set S of names whose projection of the allowed states misses some
word, while the projection on S minus any one name misses none (every part free): the canonical K1 and K2 read on the
whole stage. Its kind is
its size, the number of complementary word pairs it misses, and whether the missed words form an affine set (closed under
a xor b xor c: a parity-like fact) or not; a single missed pair is the not-all-equal kind.

Sampling (the probe weighting, named): a probe picks a name uniformly, a size m uniformly from 3 to M, m distinct names
uniformly from the names within R knot-steps of it, and a uniform word on them. If the word has no state, its core is
shrunk by deleting names one at a time in a random order while the remaining word still has no state, giving a minimal
missing word on a set S; S is kept when it is an LCS. Distinct sets are counted once.
"""
from itertools import product
import random

from pysat.solvers import Cadical195


def lit(v, b):
    return (v + 1) if b else -(v + 1)


class Stage:
    def __init__(self, knots):
        self.knots = [tuple(k) for k in knots]
        self.names = sorted({v for k in self.knots for v in k})
        cls = []
        for k in self.knots:
            cls.append([v + 1 for v in k]); cls.append([-(v + 1) for v in k])
        self.s = Cadical195(bootstrap_with=cls)
        self.nbr = {v: set() for v in self.names}
        for k in self.knots:
            for v in k:
                self.nbr[v] |= set(k) - {v}
        self.calls = 0

    def sat(self, word):
        self.calls += 1
        return self.s.solve(assumptions=[lit(v, b) for v, b in word.items()])

    def ball(self, v, r):
        seen, front = {v}, {v}
        for _ in range(r):
            front = {u for x in front for u in self.nbr[x]} - seen
            seen |= front
        return sorted(seen)

    def full(self, names):
        return all(self.sat(dict(zip(names, bits))) for bits in product((0, 1), repeat=len(names)))

    def missing(self, names):
        return [''.join(map(str, bits)) for bits in product((0, 1), repeat=len(names)) if not self.sat(dict(zip(names, bits)))]

    def close(self):
        self.s.delete()


def affine(words):
    ws = [int(w, 2) for w in words]
    s = set(ws)
    return all((a ^ b ^ c) in s for a in ws for b in ws for c in ws)


def gf2_basis(vectors):
    """Row-reduced basis of the span of integer bit vectors."""
    basis = []
    for v in vectors:
        for b in basis:
            v = min(v, v ^ b)
        if v:
            basis.append(v)
    return basis


def structure(miss, n):
    """Groups (names whose xor is constant on the missed words), whether the missed words are every orientation of the
    groups (a not-all fact over the groups' choices), and otherwise the least real check on four or more names."""
    ws = [int(w, 2) for w in miss]
    groups, seen = [], set()
    for i in range(n):
        if i in seen:
            continue
        g = [i]
        for j in range(i + 1, n):
            if j not in seen and len({((w >> (n - 1 - i)) ^ (w >> (n - 1 - j))) & 1 for w in ws}) == 1:
                g.append(j)
        seen |= set(g)
        groups.append(g)
    if len(miss) == 2 ** len(groups):
        return {'kind': 'choice', 'groups': [len(g) for g in sorted(groups, key=len)], 'check_weight': None}
    if not affine(miss):
        return {'kind': 'other', 'groups': [len(g) for g in sorted(groups, key=len)], 'check_weight': None}
    w0 = ws[0]
    span = gf2_basis([w ^ w0 for w in ws])
    # checks: vectors c with c.v = 0 for every v in span; least weight of one outside the span of group equalities
    pair_checks = gf2_basis([(1 << (n - 1 - g[0])) | (1 << (n - 1 - j)) for g in groups for j in g[1:]])
    best = None
    for c in range(1, 1 << n):
        if any(bin(c & v).count('1') % 2 for v in span):
            continue
        r = c
        for b in pair_checks:
            r = min(r, r ^ b)
        if r == 0:
            continue
        wt = bin(c).count('1')
        if best is None or wt < best:
            best = wt
    return {'kind': 'check', 'groups': [len(g) for g in sorted(groups, key=len)], 'check_weight': best}


def kind(stage, S):
    """The kind of set S if it is an implied knot (constrained as a whole, every part free), else None."""
    S = sorted(S)
    miss = stage.missing(S)
    if not miss:
        return None
    ws = [int(w, 2) for w in miss]
    if any(bin(a ^ b).count('1') == 1 for a in ws for b in ws):
        return None   # two missed words differing in one name: a part is constrained
    n = len(S)
    return {'size': n, 'pairs': len(miss) // 2, 'missing': miss, 'least_weight': [min(w.count('1'), n - w.count('1')) for w in miss],
            **structure(miss, n)}


def sample(stage, probes, seed, M=10, R=3):
    rng = random.Random(seed)
    found, tried, unsat = {}, 0, 0
    hits = {}
    for _ in range(probes):
        v = rng.choice(stage.names)
        ball = stage.ball(v, R)
        m = rng.randint(3, min(M, len(ball)))
        if len(ball) < 3:
            continue
        S = rng.sample(ball, m)
        word = {x: rng.randint(0, 1) for x in S}
        tried += 1
        if stage.sat(word):
            continue
        unsat += 1
        order = list(S); rng.shuffle(order)
        core = dict(word)
        for x in order:
            trial = {k: b for k, b in core.items() if k != x}
            if trial and not stage.sat(trial):
                core = trial
        key = frozenset(core)
        if key in found:
            hits[key] += 1
            continue
        hits[key] = 1
        found[key] = kind(stage, key)
    return found, hits, {'probes': probes, 'tried': tried, 'unsat': unsat, 'sat_calls': stage.calls}
