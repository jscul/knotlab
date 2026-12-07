"""Equivalent literal-cofactor replay for a capped source recovery, if needed."""

from collections import OrderedDict
from functools import lru_cache

from pysat.solvers import Cadical195

from earlier import names


class PlainCohorts:
    """Cache nearby cut solvers with unchanged literal rows and no guard literals."""

    def __init__(self, section, kept_solvers=48):
        self.ref = section
        self.rows = tuple(section.base)
        self.row_mask = tuple(sum(1 << v for v in rule) for rule in self.rows)
        self.encoded = tuple(tuple(n + 1 for n in row) for row in self.rows)
        self.negated = tuple(tuple(-lit for lit in row) for row in self.encoded)
        self.solver = self.build(None)
        self.limit = kept_solvers
        self.cut_solvers = OrderedDict()
        self.intact = lru_cache(maxsize=262144)(self._intact)
        self.release = lru_cache(maxsize=262144)(self._release)

    def build(self, omitted):
        return Cadical195(bootstrap_with=[clause for i, pair in enumerate(zip(self.encoded, self.negated, strict=True))
                                         if i != omitted for clause in pair])

    def for_cut(self, index):
        if index not in self.cut_solvers:
            if len(self.cut_solvers) == self.limit:
                _, old = self.cut_solvers.popitem(last=False)
                old.delete()
            self.cut_solvers[index] = self.build(index)
        self.cut_solvers.move_to_end(index)
        return self.cut_solvers[index]

    @staticmethod
    def has(solver, zero, one):
        return not zero & one and solver.solve(assumptions=[*(-v - 1 for v in names(zero)), *(v + 1 for v in names(one))])

    def _intact(self, zero, one):
        return self.has(self.solver, zero, one)

    def _release(self, zero, one, cut):
        if zero & one:
            return False
        requested = self.row_mask[cut]
        solver = self.for_cut(cut)
        return self.has(solver, zero | requested, one) or self.has(solver, zero, one | requested)

    def model(self, zero, one, cut=None):
        solver = self.solver if cut is None else self.for_cut(cut)
        sat = self.has(solver, zero, one) if cut is None else self._release(zero, one, cut)
        if not sat:
            return None
        state = sum(1 << (v - 1) for v in solver.get_model() if v > 0)
        assert state & one == one and not state & zero
        assert all(((row & state) not in (0, row)) == (i != cut) for i, row in enumerate(self.row_mask))
        return hex(state)

    def close(self):
        self.solver.delete()
        for solver in self.cut_solvers.values():
            solver.delete()
        self.cut_solvers.clear()

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()


class PlainParentFeasibility:
    """Answer the exact same two earlier four-cause pin queries without selectors."""

    def __init__(self, section):
        self.base = section.base
        self.resources = PlainCohorts(section)

    def witness(self, values, omitted=None):
        if values is None:
            return None
        solver = self.resources.solver if omitted is None else self.resources.for_cut(omitted)
        pins = [v + 1 if bit else -v - 1 for v, bit in values]
        return True if solver.solve(assumptions=pins) else None

    def __del__(self):
        self.resources.close()
