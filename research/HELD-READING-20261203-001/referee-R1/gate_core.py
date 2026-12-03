"""Tower construction and exact projection tests for the held-reading census."""

from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations, product

import numpy as np
from pysat.solvers import Solver


PATTERNS = {
    "P6": tuple((p, 3 + p, 6 + (p + step) % 3) for step in (0, 1) for p in range(3)),
    "S6": tuple((p, 3 + p, 6 + q) for p, choices in enumerate(((0, 1), (0, 1), (0, 2)))
                for q in choices),
}


def tower(height, pattern="P6"):
    """Use the appropriate group and base-three word for each member of a law."""
    if isinstance(pattern, str):
        pattern = PATTERNS[pattern]
    weights = tuple(3 ** k for k in reversed(range(height)))
    width = 3 ** height
    return tuple(
        tuple(group * width + sum((law[group] % 3) * weight for law, weight in zip(letters, weights))
              for group in range(3))
        for letters in product(pattern, repeat=height)
    )


def embed_knots(knots, height, outer_law=(0, 3, 6)):
    """Embed the tower and its outside knots in the copy below one outer law."""
    width = 3 ** height
    old_count = 3 * width
    new_count = 3 * old_count

    def embed(value):
        if value >= old_count:
            return new_count + value - old_count
        group, offset = divmod(value, width)
        return outer_law[group] * width + offset

    return tuple(tuple(sorted(map(embed, knot))) for knot in knots)


def gadget(children, output):
    """Hold the opposite of the three children's majority."""
    return tuple(tuple(sorted((a, b, output))) for a, b in combinations(children, 2))


class Holdings:
    """Record the distinctions and knots required to hold recursive readings."""

    def __init__(self, n):
        self.base_size = n
        self.outputs = {(0, i): i for i in range(n)}
        self.births = []
        self.next = n

    def hold(self, layer, index):
        if layer < 0 or not 0 <= index < self.base_size // 3 ** layer:
            raise ValueError("no reading at this layer and index")
        first = len(self.births)
        if (layer, index) in self.outputs:
            return ()
        child_keys = [(layer - 1, 3 * index + i) for i in range(3)]
        for child in child_keys:
            self.hold(*child)
        children = tuple(self.outputs[child] for child in child_keys)
        self.births.extend(gadget(children, self.next))
        self.outputs[layer, index] = self.next
        self.next += 1
        return tuple(self.births[first:])


@dataclass(frozen=True)
class GateResult:
    ok: bool
    reason: str | None = None
    witness: tuple[int, ...] | None = None
    missing_word: tuple[int, ...] | None = None


def nae_clauses(knots):
    """Encode zero-based NAE knots as DIMACS clauses."""
    for knot in knots:
        clause = tuple(v + 1 for v in knot)
        yield clause
        yield tuple(-v for v in clause)


def _canonical(knots):
    canonical = tuple(sorted({tuple(sorted(knot)) for knot in knots}))
    if any(len(knot) != 3 or knot[0] < 0 or len(set(knot)) != 3 for knot in canonical):
        raise ValueError("a knot must hold three distinct nonnegative names")
    return canonical


class _Projection:
    """Use concrete allowed states for coverage and SAT for unseen words."""

    def __init__(self, solver, n):
        self.solver = solver
        self.n = n
        self.repairs = []
        rng = np.random.default_rng(1729)
        samples = []
        names = np.arange(1, n + 1)
        for phases in rng.integers(0, 2, size=(128 if n <= 128 else 256, n), dtype=np.int8):
            solver.set_phases(np.where(phases, names, -names).tolist())
            if not solver.solve():
                raise AssertionError("phase preferences cannot change satisfiability")
            samples.append(self._model())
        self.sample_bits = self._pack(samples)[0]

    def _model(self):
        model = self.solver.get_model()
        return np.fromiter((lit > 0 for lit in model), dtype=bool, count=self.n)

    @staticmethod
    def _pack(rows):
        databits = np.ascontiguousarray(np.asarray(rows, dtype=bool).T)
        padding = -len(rows) % 64
        if padding:
            databits = np.pad(databits, ((0, 0), (0, padding)))
        bits = np.packbits(databits, axis=1, bitorder="little").view("<u8")
        valid = np.full(bits.shape[1], np.iinfo(np.uint64).max, dtype=np.uint64)
        if padding:
            valid[-1] = (1 << (64 - padding)) - 1
        return bits, valid

    def word(self, names, word):
        assumptions = [name + 1 if value else -(name + 1) for name, value in zip(names, word)]
        if not self.solver.solve(assumptions=assumptions):
            return None
        model = self._model()
        self.repairs.append(model)
        return model

    def relative_bits(self, anchor):
        values = self.sample_bits
        valid = np.full(values.shape[1], np.iinfo(np.uint64).max, dtype=np.uint64)
        if self.repairs:
            additional, flags = self._pack(self.repairs[-128:])
            values = np.concatenate((values, additional), axis=1)
            valid = np.concatenate((valid, flags))
        other = values[anchor + 1:] ^ values[anchor]
        return other ^ valid, other

    def missing_pair(self):
        for anchor in range(self.n - 1):
            for relative, bits in enumerate(self.relative_bits(anchor)):
                for offset in np.flatnonzero(~bits.any(axis=1)):
                    names = anchor, anchor + 1 + int(offset)
                    if self.word(names, (0, relative)) is None:
                        return names, (0, relative)
        return None

    def missing_triples(self, anchor, relative, pair_indices, recorded):
        b_value, c_value = relative
        coverage = self.relative_bits(anchor)
        left, right = pair_indices
        seen = (coverage[b_value][left] & coverage[c_value][right]).any(axis=1)
        left = left[~seen] + anchor + 1
        right = right[~seen] + anchor + 1
        word = (0, b_value, c_value)
        while len(left):
            names = anchor, int(left[0]), int(right[0])
            left, right = left[1:], right[1:]
            if relative == (0, 0) and names in recorded:
                continue
            model = self.word(names, word)
            if model is None:
                yield names
                continue
            seen = ((model[left] ^ model[anchor]) == b_value) & ((model[right] ^ model[anchor]) == c_value)
            left, right = left[~seen], right[~seen]


@lru_cache(maxsize=128)
def _gate(knots, signed):
    names = sorted({value for knot in knots for value in knot})
    if not names:
        return GateResult(True)
    index = {name: i for i, name in enumerate(names)}
    recorded = {tuple(index[value] for value in knot) for knot in knots}

    def refusal(reason, witness, word):
        return GateResult(False, reason, tuple(names[i] for i in witness), word)

    with Solver(bootstrap_with=nae_clauses(recorded)) as solver:
        if not solver.solve():
            return GateResult(False, "no allowed state")
        projection = _Projection(solver, len(names))
        # An allowed assignment and its complement rule out a frozen distinction.
        tie = projection.missing_pair()
        if tie:
            return refusal("tied pair", *tie)
        if signed:
            return GateResult(True)
        # With free pairs, each stated NAE triple necessarily takes its six permitted words.
        mixed = ((0, 1), (1, 0), (1, 1))
        twisted = None
        for anchor in range(len(names) - 2):
            pairs = np.triu_indices(len(names) - anchor - 1, k=1)
            for witness in projection.missing_triples(anchor, (0, 0), pairs, recorded):
                for b_value, c_value in mixed:
                    word = (0, b_value, c_value)
                    if projection.word(witness, word) is None:
                        twisted = refusal("bond of another shape", witness, word)
                        break
                else:
                    return refusal("implied not-all-equal relation unheld", witness, (0, 0, 0))
            if twisted is not None:
                continue
            for relative in mixed:
                witness = next(projection.missing_triples(anchor, relative, pairs, recorded), None)
                if witness is not None:
                    twisted = refusal("bond of another shape", witness, (0, *relative))
                    break
        return twisted or GateResult(True)


def gate(knots, signed=False):
    """Exact gate result. A missing word stands for it and its complement."""
    return _gate(_canonical(knots), signed)


def raw_deletion_witnesses(knots, indices):
    """Find the requested laws whose individual deletion permits their equal word."""
    indices = tuple(indices)
    if not indices:
        return ()
    knots = tuple(knots)
    first_selector = 2 + max(v for knot in knots for v in knot)
    selectors = [first_selector + i for i in range(len(knots))]
    clauses = [(-selector, *clause) for selector, knot in zip(selectors, knots)
               for clause in nae_clauses((knot,))]
    with Solver(bootstrap_with=clauses) as solver:
        return tuple(i for i in indices if solver.solve(
            assumptions=selectors[:i] + selectors[i + 1:] + [-(v + 1) for v in knots[i]]
        ))


def first_refusal(base, births, signed=False):
    """Read all prefixes directly or certify them by the terminal stage and deletion witnesses."""
    base, births = tuple(base), tuple(births)
    if not births:
        return None, None
    terminal_stage = base + births
    terminal = gate(terminal_stage, signed=signed)
    if terminal.ok and signed:
        return None, None
    if terminal.ok and len(births) > 1:
        # A projection word witnessed at the terminal stage is witnessed earlier.
        # The only additional words required earlier belong to future laws, each
        # witnessed with just that law deleted, hence also for every earlier prefix.
        indices = range(len(base), len(terminal_stage))
        if len(raw_deletion_witnesses(terminal_stage, indices)) == len(births):
            return None, None
    for length in range(1, len(births)):
        result = gate(base + births[:length], signed=signed)
        if not result.ok:
            return length, result
    return (None, None) if terminal.ok else (len(births), terminal)
