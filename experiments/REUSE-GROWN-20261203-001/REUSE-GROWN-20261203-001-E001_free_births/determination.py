"""Exact tests for any new distinction to be determined by the initial distinctions.

Two states share all starting distinctions and have two independent copies of
the outside laws. One satisfying pair that differs on an output rules out
every function of the start as its reading, throughout the history up to this
stage. Keep both assignments as a directly checkable certificate.
"""
from functools import lru_cache
from itertools import combinations
import random

from pysat.solvers import Solver


class Twins:
    def __init__(self, base, births, nbase, *, use_lower=True):
        self.nbase = nbase
        self.n = 1 + max(v for knot in base + births for v in knot)
        self.fresh = range(nbase, self.n)
        clauses = []
        for knot in (base if use_lower else []):
            self._add(clauses, [v + 1 for v in knot])
        for knot in births:
            self._add(clauses, [v + 1 for v in knot])
            self._add(clauses, [self.copy(v) for v in knot])
        self.solver = Solver(name="g4", bootstrap_with=clauses)
        rng = random.Random(19127)
        phases = []
        for v in range(self.n):
            sign = rng.choice((-1, 1))
            phases.append(sign * (v + 1))
            if v >= nbase:
                phases.append(-sign * self.copy(v))
        self.solver.set_phases(phases)

    def copy(self, v):
        return v + 1 if v < self.nbase else self.n + (v - self.nbase) + 1

    @staticmethod
    def _add(clauses, row):
        clauses.extend((row, [-x for x in row]))

    def varies(self, v):
        # The two copies are exchangeable.
        return self.solver.solve(assumptions=[-(v + 1), self.copy(v)])

    def classify(self):
        todo = set(self.fresh)
        determined = []
        certificates = []
        while todo:
            v = min(todo)
            if not self.varies(v):
                determined.append(v)
                todo.remove(v)
                continue
            truth = {lit for lit in self.solver.get_model() if lit > 0}
            first = sum(1 << i for i in range(self.n) if i + 1 in truth)
            second = sum(1 << i for i in range(self.n) if self.copy(i) in truth)
            diff = first ^ second
            if not diff & (1 << v) or diff & ((1 << self.nbase) - 1):
                raise AssertionError("invalid twin-state certificate")
            todo.difference_update([w for w in todo if diff & (1 << w)])
            certificates.append((format(first, "x"), format(second, "x")))
        return determined, certificates

    def close(self):
        self.solver.delete()


def determine(base, births, *, nbase=27):
    base, births = list(map(tuple, base)), list(map(tuple, births))
    twins = Twins(base, births, nbase)
    try:
        determined, certificates = twins.classify()
    finally:
        twins.close()
    records = []
    for v in determined:
        incident = [i for i, knot in enumerate(births, 1) if v in knot]
        first_seen = incident[0]

        @lru_cache(maxsize=None)
        def fixed(t, use_lower):
            q = Twins(base, births[:t], nbase, use_lower=use_lower)
            try:
                return not q.varies(v)
            finally:
                q.close()

        lo, hi = first_seen, len(births)
        while lo < hi:
            mid = (lo + hi) // 2
            if fixed(mid, True):
                hi = mid
            else:
                lo = mid + 1
        t = lo
        later = [i for i in incident if i > t]
        # Identify any directly held majority of three original names, across
        # every grouping observable after the fact.
        pairs = set()
        for knot in births:
            if v in knot:
                other = tuple(sorted(x for x in knot if x != v))
                if other[-1] < nbase:
                    pairs.add(other)
        groups = []
        for a, b in sorted(pairs):
            for c in range(b + 1, nbase):
                if (a, c) in pairs and (b, c) in pairs:
                    groups.append([a, b, c])
        independent_at_first = fixed(t, False)
        # Were there later uses at a prefix at which determination still
        # required lower laws? Use the before-birth prefix of every such use.
        dependent_uses = []
        if not independent_at_first:
            for j in later:
                if fixed(j - 1, False):
                    break
                dependent_uses.append(j)
        records.append(dict(output=v, first_seen=first_seen, determined_at=t,
                            later_uses=later, raw_negative_majorities=groups,
                            determined_without_lower_at_first=independent_at_first,
                            uses_with_lower_dependent_determination=dependent_uses))
    return dict(determined=records, twin_states_hex=certificates,
                examined=len(twins.fresh))


def verify_certificates(base, births, record, *, nbase=27):
    knots = list(base) + list(births)
    n = max(v for knot in knots for v in knot) + 1
    varied = 0
    low = (1 << nbase) - 1
    for h, k in record["twin_states_hex"]:
        a, b = int(h, 16), int(k, 16)
        if (a ^ b) & low:
            raise ValueError("states differ on the start")
        for state in (a, b):
            if state >> n or any(((state >> x) ^ (state >> y)) & 1 == 0 and
                                 ((state >> y) ^ (state >> z)) & 1 == 0 for x, y, z in knots):
                raise ValueError("state violates a knot or has an extraneous name")
        varied |= a ^ b
    fixed = {x["output"] for x in record["determined"]}
    if {v for v in range(nbase, n) if not varied & (1 << v)} != fixed:
        raise ValueError("uncertified varying outputs")
