"""Referee's own literal stage for A461 tapes (imports nothing of the author's).

Each knot (a, b, c) is the not-all-equal relation on three names: clauses (a | b | c) and
(-a | -b | -c), name v as variable v + 1. Base knot i is gated by selector BASE_SEL + i so that it can be
omitted alone; the write under test is gated by WRITE_SEL. Solver: CaDiCaL 1.5.3 through pysat
(the author's reader uses Glucose 4).
"""
from itertools import product
from pathlib import Path
import json

from pysat.solvers import Solver

ROOT = Path(__file__).resolve().parents[3]
STUDY = ROOT / 'research/RUNNING-CLOSINGS-20261207-001'
BASE_SEL = 100_000
WRITE_SEL = 200_000


def load_base47():
    """The 47-original lower as stored in the after-ten tapes (all eight identical, checked)."""
    bases = [json.loads((STUDY / f'tapes/after10_s{i}.json').read_text())['base'] for i in range(1, 9)]
    assert all(b == bases[0] for b in bases)
    return [tuple(sorted(k)) for k in bases[0]]


def tape_path(stem):
    if stem.startswith('after10'):
        return STUDY / f'tapes/{stem}.json'
    return ROOT / f'research/SUBSTITUTE-UPPER-THIRDS-20261206-001/dilution/{stem}.json'


def load_tape(stem):
    d = json.loads(tape_path(stem).read_text())
    return [(tuple(sorted(t)), k == 'fresh') for t, k in d['accepted']]


def L(v, b):
    return v + 1 if b else -(v + 1)


class Stage:
    """Stage before the write at 1-based birth i: base + accepted[:i-1]; the write accepted[i-1] gated."""

    def __init__(self, base, acc, i, extra_before=(), write=None):
        self.base = base
        self.s = Solver(name='cadical153')
        for j, (a, b, c) in enumerate(base):
            g = BASE_SEL + j
            self.s.add_clause([a + 1, b + 1, c + 1, -g])
            self.s.add_clause([-(a + 1), -(b + 1), -(c + 1), -g])
        before = [k for k, _ in acc[:i - 1]] + list(extra_before)
        for a, b, c in before:
            self.s.add_clause([a + 1, b + 1, c + 1])
            self.s.add_clause([-(a + 1), -(b + 1), -(c + 1)])
        self.before_knots = before
        w = acc[i - 1][0] if write is None else tuple(sorted(write))
        self.write = w
        a, b, c = w
        self.s.add_clause([a + 1, b + 1, c + 1, -WRITE_SEL])
        self.s.add_clause([-(a + 1), -(b + 1), -(c + 1), -WRITE_SEL])

    def sat(self, lits, after, drop=None):
        assume = [-(BASE_SEL + j) if j == drop else BASE_SEL + j for j in range(len(self.base))]
        assume.append(WRITE_SEL if after else -WRITE_SEL)
        return self.s.solve(assumptions=assume + list(lits))

    def table(self, axes, bits):
        """Return (full_before, lost_after_set) over the panel."""
        full = True
        lost = []
        for w in product((0, 1), repeat=len(axes)):
            lits = [L(v, x) for v, x in zip(axes, w)]
            if not self.sat(lits, after=False):
                full = False
            if not self.sat(lits, after=True):
                lost.append(''.join(map(str, w)))
        return full, lost

    def close(self):
        self.s.delete()
