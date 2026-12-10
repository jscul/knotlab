"""Two even weightings of stages of one size, each sampled by a swap chain with a symmetric proposal, so its resting law
counts every stage it can reach once.

- Chain (W1): stages on names 0..n-1 with m knots, every name in a knot, pair-joined (the knots linked through shared
  pairs) and passing the archived whole-stage gate. Move: remove a uniform knot and add a uniform unwritten triple of the
  n names. `joined=False` drops the pair-joined condition (the scaffold's other choice).
- DegreeChain (W2): the same, with every name's count of knots kept. Move: two uniform knots exchange one uniform name
  each.
A refused move leaves the stage as it was (and counts as a step). The chains start from a stage the caller supplies.
"""
from collections import Counter, defaultdict
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'experiments/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births'))
import growth  # noqa: E402


def pairs_of(t):
    a, b, c = t
    return ((a, b), (a, c), (b, c))


def joined(knots):
    """True when the knots are linked through shared pairs."""
    by_pair = defaultdict(list)
    for i, t in enumerate(knots):
        for p in pairs_of(t):
            by_pair[p].append(i)
    seen = {0}; stack = [0]
    while stack:
        i = stack.pop()
        for p in pairs_of(knots[i]):
            for j in by_pair[p]:
                if j not in seen:
                    seen.add(j); stack.append(j)
    return len(seen) == len(knots)


class Chain:
    def __init__(self, knots, n, seed, joined_required=True):
        self.K = [tuple(sorted(t)) for t in knots]
        self.have = set(self.K)
        self.n = n
        self.joined_required = joined_required
        self.rng = random.Random(seed)
        self.deg = Counter(v for t in self.K for v in t)
        assert len(self.deg) == n and (joined(self.K) or not joined_required)
        self.bank = growth.ModelBank(seed)
        ok, st = self.bank.check(self.K, n, Counter())
        assert ok
        self.bank.states, self.bank.prefix = st, len(self.K)
        self.tally = Counter()

    def _gate(self, Kp, fixed):
        """The archived gate on Kp, whose first `fixed` knots the stored states already satisfy."""
        self.bank.prefix = fixed
        ok, st = self.bank.check(Kp, self.n, Counter())
        if not ok:
            self.bank.prefix = len(self.K)
            self.tally['gate'] += 1
            return False
        self.bank.states, self.bank.prefix = st, len(Kp)
        return True

    def step(self):
        rng = self.rng
        i = rng.randrange(len(self.K))
        k = self.K[i]
        t = tuple(sorted(rng.sample(range(self.n), 3)))
        if t in self.have:
            self.tally['repeat'] += 1
            return False
        for v in k:
            if self.deg[v] == 1 and v not in t:
                self.tally['bare'] += 1
                return False
        Kp = self.K[:i] + self.K[i + 1:]
        if self.joined_required:
            held = set()
            for u in Kp:
                held.update(pairs_of(u))
            if not any(p in held for p in pairs_of(t)):
                self.tally['unheld'] += 1
                return False
        Kp.append(t)
        if self.joined_required and not joined(Kp):
            self.tally['split'] += 1
            return False
        if not self._gate(Kp, len(Kp) - 1):
            return False
        self.K = Kp
        self.have.discard(k); self.have.add(t)
        for v in k:
            self.deg[v] -= 1
        for v in t:
            self.deg[v] += 1
        self.tally['kept'] += 1
        return True


class DegreeChain(Chain):
    def step(self):
        rng = self.rng
        i, j = rng.sample(range(len(self.K)), 2)
        ki, kj = self.K[i], self.K[j]
        x = ki[rng.randrange(3)]; y = kj[rng.randrange(3)]
        if x == y or y in ki or x in kj:
            self.tally['clash'] += 1
            return False
        ni = tuple(sorted(y if v == x else v for v in ki))
        nj = tuple(sorted(x if v == y else v for v in kj))
        if ni in self.have or nj in self.have or ni == nj:
            self.tally['repeat'] += 1
            return False
        Kp = [t for a, t in enumerate(self.K) if a != i and a != j] + [ni, nj]
        if self.joined_required and not joined(Kp):
            self.tally['split'] += 1
            return False
        if not self._gate(Kp, len(Kp) - 2):
            return False
        self.K = Kp
        self.have -= {ki, kj}; self.have |= {ni, nj}
        self.tally['kept'] += 1
        return True
