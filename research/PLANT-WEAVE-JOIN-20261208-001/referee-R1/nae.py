"""Referee R1: not-all-equal allowed states, written from the program's definitions (each knot forbids its three names
all equal), with shared-original copies. Own code; uses pysat's Glucose4 and z3 as two independent solvers.

Names < N are originals (shared by every copy); names >= N are grown and each copy gets its own.
"""
from itertools import product

from pysat.solvers import Glucose4
import z3


class Copies:
    """Variables for several copies of a stage over one roster of names 0..top-1."""

    def __init__(self, N, top):
        self.N, self.top = N, top

    def var(self, x, c):
        if x < self.N:
            return x + 1
        return self.N + c * (self.top - self.N) + (x - self.N) + 1

    def lit(self, x, b, c=0):
        v = self.var(x, c)
        return v if b else -v

    def clauses(self, knots, c=0):
        out = []
        for k in knots:
            vs = [self.var(x, c) for x in k]
            out.append(vs)
            out.append([-v for v in vs])
        return out


def top_of(*stages):
    return max(max(k) for st in stages for k in st) + 1


def sat(N, parts, extra_units=()):
    """parts: list of (knots, {name: bit}) copies sharing originals. True if some assignment satisfies all."""
    top = max(top_of(*[p[0] for p in parts]), max([x for _, u in parts for x in u] + [0]) + 1)
    C = Copies(N, top)
    cls = []
    for c, (knots, units) in enumerate(parts):
        cls += C.clauses(knots, c)
        cls += [[C.lit(x, b, c)] for x, b in units.items()]
    with Glucose4(bootstrap_with=cls) as s:
        return s.solve()


def sat_model(N, parts):
    top = max(top_of(*[p[0] for p in parts]), max([x for _, u in parts for x in u] + [0]) + 1)
    C = Copies(N, top)
    cls = []
    for c, (knots, units) in enumerate(parts):
        cls += C.clauses(knots, c)
        cls += [[C.lit(x, b, c)] for x, b in units.items()]
    with Glucose4(bootstrap_with=cls) as s:
        if not s.solve():
            return None
        m = set(l for l in s.get_model() if l > 0)
        return C, m


def sat_z3(N, parts):
    """Same question through z3 (independent solver)."""
    top = max(top_of(*[p[0] for p in parts]), max([x for _, u in parts for x in u] + [0]) + 1)
    C = Copies(N, top)
    B = {}

    def v(i):
        if i not in B:
            B[i] = z3.Bool(f'v{i}')
        return B[i]
    s = z3.Solver()
    for c, (knots, units) in enumerate(parts):
        for k in knots:
            vs = [v(C.var(x, c)) for x in k]
            s.add(z3.Or(*vs))
            s.add(z3.Or(*[z3.Not(t) for t in vs]))
        for x, b in units.items():
            s.add(v(C.var(x, c)) if b else z3.Not(v(C.var(x, c))))
    return s.check() == z3.sat


def forced(N, knots, units, names):
    """For each name: the set of values it takes over states of `knots` with `units` (one copy)."""
    out = {}
    for x in names:
        vals = [b for b in (0, 1) if sat(N, [(knots, {**units, x: b})])]
        out[x] = vals
    return out
