"""Referee R1's own helpers: literal stages from stored tapes, not-all-equal clauses, and the six tests.

Written from the brief's stated conventions only; imports nothing from the studies' code. Solver: CaDiCaL 1.5.3
through pysat (the authors use MiniSat 2.2, Glucose 4 and CaDiCaL 1.9.5).
  knot (a, b, c) -> clauses [a+1, b+1, c+1] and [-(a+1), -(b+1), -(c+1)]
  the stage before birth b = base knots + the first b-1 accepted knots; after = the first b
  a cause index indexes that combined list; the closing at birth p sits at index len(base) + p - 1
"""
from itertools import product
from pathlib import Path
import json

from pysat.solvers import Solver

ROOT = Path(__file__).resolve().parents[3]
SOLVER = 'cadical153'
BASE47_FROM = 'research/RUNNING-CLOSINGS-20261207-001/tapes/after10_s1.json'   # stored base of the 47-original lower


def nae(knots, ren=None):
    f = ren or (lambda v: v + 1)
    out = []
    for k in knots:
        a, b, c = k
        out.append([f(a), f(b), f(c)])
        out.append([-f(a), -f(b), -f(c)])
    return out


def L(v, bit):
    return v + 1 if int(bit) else -(v + 1)


def load_tape(path):
    d = json.loads((ROOT / path).read_text())
    if d.get('base'):
        base = [tuple(k) for k in d['base']]
    else:
        assert d['lower'] == 47, path
        base = [tuple(k) for k in json.loads((ROOT / BASE47_FROM).read_text())['base']]
    upper = [tuple(t) for t, _ in d['accepted']]
    return d['lower'], base, upper, d


class Stage:
    def __init__(self, knots):
        self.s = Solver(name=SOLVER, bootstrap_with=nae(knots))

    def sat(self, lits):
        return self.s.solve(assumptions=list(lits))

    def close(self):
        self.s.delete()


def one_shot(knots, lits):
    s = Stage(knots)
    try:
        return s.sat(lits)
    finally:
        s.close()


def word_lits(axes, word):
    return [L(v, c) for v, c in zip(axes, word)]


def flip(w):
    return ''.join('1' if c == '0' else '0' for c in w)


def table(before, after, axes):
    """Words of the panel with no state before; words with no state after."""
    pre, post = Stage(before), Stage(after)
    none_before, lost_after = [], []
    for bits in product('01', repeat=len(axes)):
        w = ''.join(bits)
        lits = word_lits(axes, w)
        if not pre.sat(lits):
            none_before.append(w)
        if not post.sat(lits):
            lost_after.append(w)
    pre.close(); post.close()
    return none_before, lost_after


def full_before(before, axes):
    pre = Stage(before)
    try:
        for bits in product('01', repeat=len(axes)):
            if not pre.sat(word_lits(axes, ''.join(bits))):
                return False
        return True
    finally:
        pre.close()


def omit(knots, i):
    return [k for j, k in enumerate(knots) if j != i]


def four_to_three(V, before, after, x, y, z, s):
    """Exists a complete original (names 0..V-1) at which, before the write with z = s, (x, y) takes all four values;
    then the after-stage at that original must keep exactly the three values other than (s, s).
    Encoding: four copies of the before-stage sharing names < V, each upper name renamed apart per copy."""
    names = {v for k in before for v in k} | {x, y, z}
    top = max(names) + 1
    span = top - V

    def ren(c):
        return lambda v: v + 1 if v < V else top + 1 + c * span + (v - V)
    cls = []
    for c, (a, b) in enumerate(product((0, 1), repeat=2)):
        r = ren(c)
        cls += nae(before, r)
        for v, bit in ((x, a), (y, b), (z, s)):
            cls.append([r(v) if bit else -r(v)])
    with Solver(name=SOLVER, bootstrap_with=cls) as g:
        if not g.solve():
            return {'passes': False, 'reason': 'no complete original with all four values before'}
        m = set(g.get_model())
    orig = [(v + 1) if (v + 1) in m else -(v + 1) for v in range(V)]
    pins = orig + [L(z, s)]
    pre = {f'{a}{b}': one_shot(before, pins + [L(x, a), L(y, b)]) for a, b in product((0, 1), repeat=2)}
    post = {f'{a}{b}': one_shot(after, pins + [L(x, a), L(y, b)]) for a, b in product((0, 1), repeat=2)}
    ok = all(pre.values()) and {w for w, v in post.items() if v} == {f'{a}{b}' for a, b in product((0, 1), repeat=2)} - {f'{s}{s}'}
    return {'passes': ok, 'before': pre, 'after': post}
