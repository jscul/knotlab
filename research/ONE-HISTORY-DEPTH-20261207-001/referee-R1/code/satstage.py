"""Referee R1: a small stage solver written for this referee (no code of the author's is imported).

Names are 0..n-1, variable v+1. A knot (a,b,c) is NAE: clauses (a|b|c) and (-a|-b|-c). Knots that must be omitted
one at a time ("lower" knots) and the write under test carry selector variables; every other knot is hard.
"""
import gzip
import json
from pathlib import Path

from pysat.solvers import Solver

STUDY = Path(__file__).resolve().parents[2]


def load(p):
    return json.loads(gzip.decompress(Path(p).read_bytes()))


def tape(law, seed):
    (p,) = list((STUDY / 'histories').glob(f'{law}_s{seed}_b*.json.gz'))
    d = load(p)
    return [tuple(sorted(k)) for k in d['start']], [tuple(sorted(k)) for k in d['accepted']]


def prefix_split(start, births, W):
    knots = list(start) + list(births)
    first = next(i for i, k in enumerate(knots) if max(k) >= W)
    return knots, first


def lit(v, b):
    return (v + 1) if b else -(v + 1)


class Stage:
    """Hard knots plus selectable knots. sel[j] is the selector of selectable knot j."""

    def __init__(self, hard, selectable, nnames, solver='g4'):
        self.n = nnames
        self.s = Solver(name=solver)
        for a, b, c in hard:
            self.s.add_clause([a + 1, b + 1, c + 1])
            self.s.add_clause([-(a + 1), -(b + 1), -(c + 1)])
        self.sel = []
        base = nnames + 10
        for j, (a, b, c) in enumerate(selectable):
            g = base + j
            self.sel.append(g)
            self.s.add_clause([a + 1, b + 1, c + 1, -g])
            self.s.add_clause([-(a + 1), -(b + 1), -(c + 1), -g])

    def sat(self, lits, off=()):
        off = set(off)
        assume = [(-g if j in off else g) for j, g in enumerate(self.sel)]
        return self.s.solve(assumptions=assume + list(lits))

    def model(self):
        return self.s.get_model()

    def delete(self):
        self.s.delete()
