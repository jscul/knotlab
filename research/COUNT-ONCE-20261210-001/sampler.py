"""Count each faithful stage on n names once: a Metropolis chain whose resting law is even on the faithful stages using
every name, with any number of knots, that single adds and removes can reach.

Move: with chance 1/2 propose a uniform triple of the n names (a written one is no move), else a uniform knot to remove.
A given triple is proposed for adding with chance 1/(2N), N = C(n, 3), and a given knot for removal with chance 1/(2m),
so by the Metropolis-Hastings ratio a valid add is always kept and a valid removal is kept with chance m/N. Valid: the result uses every name and passes the archived
whole-stage gate (`growth.ModelBank.check`). A removal of a knot the others imply, or an add that would force an
unwritten triple, always fails the gate, so the chain never enters a stage holding a self-implying set.

shape(knots, n) gives the knots, the cover number tau (fewest names meeting every knot; 1, 2, 3, or 4 for "4 or more"),
the busiest name's share of the knots, the two busiest names' share, and the knots left by the busiest name.
"""
from collections import Counter
from itertools import combinations
from math import comb
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'experiments/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births'))
import growth  # noqa: E402


def star(n, rng, hub=0, p=0.5):
    """A stage whose knots all hold `hub`: a seeded random graph on the other names with no isolated name."""
    others = [v for v in range(n) if v != hub]
    while True:
        edges = [e for e in combinations(others, 2) if rng.random() < p]
        if {v for e in edges for v in e} == set(others):
            return [tuple(sorted((hub, a, b))) for a, b in edges]


def tau(knots, n):
    sets = [set(k) for k in knots]
    common = set(range(n))
    for s in sets:
        common &= s
    if common:
        return 1
    deg = Counter(v for k in knots for v in k)
    names = [v for v, _ in deg.most_common()]
    for a, b in combinations(names, 2):
        if all(a in s or b in s for s in sets):
            return 2
    for a, b, c in combinations(names, 3):
        if all(a in s or b in s or c in s for s in sets):
            return 3
    return 4


def shape(knots, n):
    deg = Counter(v for k in knots for v in k)
    top = deg.most_common(2)
    m = len(knots)
    a = top[0][0]
    rest = [k for k in knots if a not in k]
    b = Counter(v for k in rest for v in k).most_common(1)
    two = m - len([k for k in rest if b and b[0][0] not in k]) if b else m
    return {'knots': m, 'tau': tau(knots, n), 'top_share': top[0][1] / m, 'top2_share': two / m,
            'off_top': len(rest)}


class CountOnce:
    def __init__(self, knots, n, seed):
        self.n = n
        self.N = comb(n, 3)
        self.K = [tuple(sorted(k)) for k in knots]
        self.have = set(self.K)
        self.deg = Counter(v for k in self.K for v in k)
        assert len(self.deg) == n
        self.rng = random.Random(seed)
        self.bank = growth.ModelBank(seed)
        ok, st = self.bank.check(self.K, n, Counter())
        assert ok, 'start fails the gate'
        self.bank.states, self.bank.prefix = st, len(self.K)
        self.tally = Counter()

    def _gate(self, Kp, fixed):
        self.bank.prefix = fixed
        ok, st = self.bank.check(Kp, self.n, Counter())
        if not ok:
            self.bank.prefix = len(self.K)
            self.tally['gate'] += 1
            return False
        self.bank.states, self.bank.prefix = st, len(Kp)
        return True

    def step(self):
        rng, m = self.rng, len(self.K)
        if rng.random() < 0.5:
            t = tuple(sorted(rng.sample(range(self.n), 3)))
            if t in self.have:
                self.tally['repeat'] += 1
                return False
            Kp = self.K + [t]
            if not self._gate(Kp, m):
                return False
            self.K = Kp; self.have.add(t)
            for v in t:
                self.deg[v] += 1
            self.tally['added'] += 1
            return True
        if m <= 1:
            return False
        i = rng.randrange(m)
        k = self.K[i]
        if any(self.deg[v] == 1 for v in k):
            self.tally['bare'] += 1
            return False
        if rng.random() >= m / self.N:
            self.tally['mh_remove'] += 1
            return False
        Kp = self.K[:i] + self.K[i + 1:]
        if not self._gate(Kp, m - 1):
            return False
        self.K = Kp; self.have.discard(k)
        for v in k:
            self.deg[v] -= 1
        self.tally['removed'] += 1
        return True


def sparse(n, rng):
    """A stage of disjoint knots covering every name (leftover names joined with two names of the first knot)."""
    names = list(range(n)); rng.shuffle(names)
    K = [tuple(sorted(names[i:i + 3])) for i in range(0, n - n % 3, 3)]
    for v in names[n - n % 3:]:
        a, b = K[0][0], K[0][1]
        K.append(tuple(sorted((a, b, v))))
    return K


class Window(CountOnce):
    """The same chain with a third move, a swap (a uniform knot out, a uniform triple in; symmetric), and every move
    that would leave the knot count outside [lo, hi] treated as invalid. Its resting law is even on the reached stages
    with lo <= m <= hi, so its histogram of m is proportional to the number of those stages with m knots."""

    def __init__(self, knots, n, seed, lo, hi):
        super().__init__(knots, n, seed)
        self.lo, self.hi = lo, hi

    def step(self):
        rng, m = self.rng, len(self.K)
        u = rng.random()
        if u < 1 / 3:
            if m + 1 > self.hi:
                return False
            t = tuple(sorted(rng.sample(range(self.n), 3)))
            if t in self.have:
                return False
            Kp = self.K + [t]
            if not self._gate(Kp, m):
                return False
            self.K = Kp; self.have.add(t)
            for v in t:
                self.deg[v] += 1
            self.tally['added'] += 1
            return True
        if u < 2 / 3:
            if m - 1 < self.lo or m <= 1:
                return False
            i = rng.randrange(m); k = self.K[i]
            if any(self.deg[v] == 1 for v in k):
                return False
            if rng.random() >= m / self.N:
                return False
            Kp = self.K[:i] + self.K[i + 1:]
            if not self._gate(Kp, m - 1):
                return False
            self.K = Kp; self.have.discard(k)
            for v in k:
                self.deg[v] -= 1
            self.tally['removed'] += 1
            return True
        return self.swap()

    def swap(self):
        """A uniform knot out and a uniform triple in (symmetric; keeps the knot count)."""
        rng, m = self.rng, len(self.K)
        i = rng.randrange(m); k = self.K[i]
        t = tuple(sorted(rng.sample(range(self.n), 3)))
        if t in self.have:
            return False
        for v in k:
            if self.deg[v] == 1 and v not in t:
                return False
        Kp = self.K[:i] + self.K[i + 1:] + [t]
        if not self._gate(Kp, m - 1):
            return False
        self.K = Kp; self.have.discard(k); self.have.add(t)
        for v in k:
            self.deg[v] -= 1
        for v in t:
            self.deg[v] += 1
        self.tally['swapped'] += 1
        return True
