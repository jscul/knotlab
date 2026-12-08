"""Referee's own helpers for AGE-LAYER-20261208-001 (written apart from the authors' kinds.py, cohorts.py, guard.py).

Stages are rebuilt from the raw history and tape files; SAT is Glucose4 (the authors use CaDiCaL 1.9.5).
A not-all-equal knot (a, b, c) gives clauses [a+1, b+1, c+1] and [-(a+1), -(b+1), -(c+1)].
"""
from itertools import product
from pathlib import Path
import gzip
import json

from pysat.solvers import Glucose4

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'research/AGE-LAYER-20261208-001/out'


def history_knots(path):
    h = json.loads(gzip.decompress((ROOT / path).read_bytes()))
    return [tuple(k) for k in h['start']] + [tuple(k) for k in h['accepted']]


def first_index(knots, name):
    for i, k in enumerate(knots):
        if name in k:
            return i
    return None


def history_stage(knots, N):
    """Every knot before name N first appears (my reading of the instrument)."""
    i = first_index(knots, N)
    return knots[:i] if i is not None else None


def tape_stage(path, births=300):
    t = json.loads((ROOT / path).read_text())
    V = t['lower']
    base = [tuple(k) for k in t['base']]
    acc = [tuple(k) for k, _ in t['accepted']]
    return V, base + acc[:births]


def degrees(knots):
    d = {}
    for k in knots:
        for v in k:
            d[v] = d.get(v, 0) + 1
    return d


class Board:
    def __init__(self, knots):
        self.s = Glucose4()
        for k in knots:
            self.s.add_clause([v + 1 for v in k])
            self.s.add_clause([-(v + 1) for v in k])

    def sat(self, assign):
        return self.s.solve(assumptions=[(v + 1) if b else -(v + 1) for v, b in assign])

    def missing(self, S):
        return [''.join(map(str, w)) for w in product((0, 1), repeat=len(S)) if not self.sat(list(zip(S, w)))]

    def every_part_free(self, S):
        """Directly: for each name x, the projection on S minus x misses no word (SAT on every word)."""
        for x in S:
            T = [v for v in S if v != x]
            for w in product((0, 1), repeat=len(T)):
                if not self.sat(list(zip(T, w))):
                    return False
        return True

    def close(self):
        self.s.delete()


def load_rows(sizes=(4, 7)):
    rows = []
    for f in sorted(OUT.glob('*.json')):
        rows += json.loads(f.read_text())['rows']
    return [r for r in rows if sizes[0] <= r['size'] <= sizes[1]]


def path_of(arm, stage):
    if stage.startswith('A_c0.5'):
        return f'research/ONE-LAW-CHANCE-20261208-001/histories/{stage}'
    if stage.startswith('A_s'):
        return f'research/ONE-HISTORY-DEPTH-20261207-001/histories/{stage}'
    return f'research/MISSING-CELLS-20261208-001/tapes/{stage}'
