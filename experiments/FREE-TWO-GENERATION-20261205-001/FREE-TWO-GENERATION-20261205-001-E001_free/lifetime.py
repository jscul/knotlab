"""When a deleted birth ceases to restore R, later writes cannot restore its mediation."""
from contextlib import ExitStack
from pysat.solvers import Solver

READING = (0, 1, 45, 10)
SIGNS = ("0111", "1000")


def clauses(knot):
    names = [name + 1 for name in knot]
    return names, [-name for name in names]


def literals(axes, word):
    return [name + 1 if bit == "1" else -(name + 1) for name, bit in zip(axes, word, strict=True)]


class Lifetime:
    def __init__(self, source, contexts: ExitStack):
        lower = source["donor"]
        older = source["births"]
        assert len(lower) == 30 and len(older) == 99
        base = lower + older
        removed = {"N": (len(base) - 1,), "MK": (len(lower) + 17, len(lower) + 21),
                   "D": (lower.index((1, 11, 21)),), "J": (len(lower) + 12,)}
        self.solvers = {}
        for cut, indices in removed.items():
            cnf = [clause for i, knot in enumerate(base) if i not in indices for clause in clauses(knot)]
            self.solvers[cut] = contexts.enter_context(Solver(name="g4", bootstrap_with=cnf))
        self.assumptions = [literals(READING, word) for word in SIGNS]
        self.closed = {}
        self.marked = set()
        self.mark_width = max(map(max, base)) + 1
        self.exposure = {"all_arms_open_before": 0, "all_arms_open_after": 0,
                         "direct_births_open_before": 0, "direct_births_open_after": 0,
                         "direct_panels_open_before": 0, "direct_panels_open_after": 0}
        self.age = len(older)
        for solver in self.solvers.values():
            assert all(solver.solve(assumptions=pins) for pins in self.assumptions)

    def update(self, age, knot, payer):
        assert age == self.age + 1
        before = not self.closed
        prior_holders = self.marked.intersection(knot)
        for cut, solver in self.solvers.items():
            if cut in self.closed:
                continue
            for clause in clauses(knot):
                solver.add_clause(clause)
            signs = [solver.solve(assumptions=pins) for pins in self.assumptions]
            assert signs[0] == signs[1], "NAE sign symmetry failed"
            if not signs[0]:
                self.closed[cut] = {"birth": age, "knot": knot, "payer": payer}
        for label, is_open in (("before", before), ("after", not self.closed)):
            if is_open:
                self.exposure["all_arms_open_" + label] += 1
                self.exposure["direct_births_open_" + label] += bool(prior_holders)
                self.exposure["direct_panels_open_" + label] += 4 * len(prior_holders)
        self.marked.update(name for name in knot if name >= self.mark_width)
        self.age = age

    def receipt(self):
        return {"reading": READING, "signs": SIGNS, "through": self.age, "closed": self.closed,
                "open_at_end": sorted(self.solvers.keys() - self.closed.keys()),
                "marked_holders": sorted(self.marked), "exposure": self.exposure}
