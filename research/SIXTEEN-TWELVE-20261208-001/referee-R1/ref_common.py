"""Referee R1's own loaders and SAT helpers. Imports nothing from the authors' modules.

Stages are lists of not-all-equal (NAE) knots on integer names. A knot (x, y, z) is encoded as the two clauses
(x or y or z) and (not x or not y or not z). The solver is MiniSat 2.2 (pysat), not the authors' CaDiCaL or Glucose.
"""
from itertools import combinations, product
from pathlib import Path
import gzip
import json

from pysat.solvers import Minisat22

ROOT = Path(__file__).resolve().parents[3]
FLIP = str.maketrans('01', '10')


def lit(v, b):
    return (v + 1) if b else -(v + 1)


def nae(k):
    return [[v + 1 for v in k], [-(v + 1) for v in k]]


def load_tape(rel):
    """A stored 94 tape: (number of originals, base knots in stored order, accepted upper knots in order)."""
    t = json.loads((ROOT / rel).read_text())
    assert t.get('base'), rel
    return t['lower'], [tuple(k) for k in t['base']], [tuple(k) for k, _ in t['accepted']]


def load_history(rel):
    """A one-law history: (start knots, accepted births in order)."""
    h = json.loads(gzip.decompress((ROOT / rel).read_bytes()))
    return [tuple(sorted(k)) for k in h['start']], [tuple(k) for k in h['accepted']]


class Stage:
    """Incremental stage: add knots one at a time, ask whether a partial word has a state."""

    def __init__(self, knots=()):
        self.s = Minisat22()
        self.names = set()
        for k in knots:
            self.add(k)

    def add(self, k):
        for c in nae(k):
            self.s.add_clause(c)
        self.names |= set(k)

    def sat(self, fixed, extra=()):
        return self.s.solve(assumptions=[lit(v, b) for v, b in fixed.items()] + list(extra))

    def model(self):
        return self.s.get_model()

    def words(self, S, extra=()):
        """All words on S (in the given order) that have a state."""
        return {''.join(map(str, bits)) for bits in product((0, 1), repeat=len(S))
                if self.s.solve(assumptions=[lit(v, b) for v, b in zip(S, bits)] + list(extra))}

    def close(self):
        self.s.delete()


def all_words(n):
    return {''.join(map(str, bits)) for bits in product((0, 1), repeat=n)}


def project(word, pos):
    return ''.join(word[i] for i in pos)


def parts_free(present, n=4):
    """Every (n-1)-name part has all its words, read from the words present on the n names."""
    return all(len({project(w, pos) for w in present}) == 2 ** (n - 1) for pos in combinations(range(n), n - 1))


def signed_class(missing):
    """The lesser weights of the missing complementary pairs, sorted."""
    reps = sorted({min(w, w.translate(FLIP)) for w in missing})
    return tuple(sorted(min(w.count('1'), len(w) - w.count('1')) for w in reps))


def two_pairs(missing):
    m = set(missing)
    return len(m) == 4 and all(w.translate(FLIP) in m for w in m)
