"""Read the original-only truth table directly from literal lower clauses."""

from pysat.solvers import Glucose4


def pin_literal(name, bit):
    return name + 1 if bit else -(name + 1)


class OriginalProjection:
    def __init__(self, base):
        clauses = [[pin_literal(v, bit) for v in knot] for knot in base for bit in (0, 1)]
        self.solver = Glucose4(bootstrap_with=clauses)
        self.results = {}
        self.cores = {}
        self.queries = 0

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.solver.delete()

    def permits(self, pins):
        self.queries += 1
        return self.solver.solve(assumptions=[pin_literal(v, b) for v, b in pins])

    def witness(self, pins):
        if not self.permits(pins):
            return None
        return hex(sum(1 << (p-1) for p in self.solver.get_model() if p > 0))

    def missing_subword(self, pins):
        rejected = tuple(sorted((abs(l)-1, int(l > 0)) for l in self.solver.get_core() or ())) or pins
        for pin in tuple(rejected):
            trial = tuple(p for p in rejected if p != pin)
            if not self.permits(trial):
                rejected = trial
        if not rejected or self.permits(rejected):
            raise ValueError("The projection obstruction has no nonempty signed core")
        return rejected

    def check(self, axes):
        if axes in self.results:
            return self.results[axes]
        names = set(axes)
        for smaller, missing in self.cores.items():
            if smaller <= names:
                result = {"status": "incomplete_original_panel", "forbidden_original_pins": missing, "subsumed": True}
                break
        else:
            width = len(axes)
            for word in range(1 << (width-1)):
                pins = tuple((v, (word >> (width-1-i)) & 1) for i, v in enumerate(axes))
                if self.permits(pins):
                    continue
                core = self.missing_subword(pins)
                self.cores[frozenset(v for v, _ in core)] = core
                result = {"status": "incomplete_original_panel", "forbidden_original_pins": core,
                          "forbidden_full_original_word": format(word, f"0{width}b"), "subsumed": False}
                break
            else:
                result = {"status": "complete_original_panel", "normal_sign_assignments_checked": 1 << (width-1)}
        self.results[axes] = result
        return result
