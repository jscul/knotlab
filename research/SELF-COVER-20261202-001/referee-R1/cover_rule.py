"""Independent stage reconstruction and exact not-all-equal readings."""

from functools import lru_cache
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, product
from math import comb
from pathlib import Path
import random

import numpy as np
from pysat.solvers import Solver


FOUNDER = (0, 1, 2)
SLOT_ZERO = (0, 3, 6)
P6 = ((0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 3, 7), (1, 4, 8), (2, 5, 6))
PATTERNS = {
    "P6": P6,
    "P6-3": tuple(law for law in P6 if law != (0, 3, 7)),
    "P6+": P6 + ((0, 4, 6),),
    "F5": ((0, 3, 6), (0, 4, 7), (0, 5, 8), (1, 3, 7), (2, 4, 6)),
    "T7": ((0, 3, 6), (0, 3, 8), (0, 4, 8), (1, 4, 7), (2, 4, 7), (2, 4, 8), (2, 5, 8)),
    "N7": ((0, 3, 6), (0, 3, 7), (0, 3, 8), (0, 4, 6), (0, 5, 6), (1, 3, 6), (2, 3, 6)),
    "Q4": ((0, 3, 6), (1, 3, 7), (1, 4, 6), (0, 4, 7), (2, 5, 8)),
}


class Stage:
    def __init__(self):
        self.laws = [FOUNDER]
        self.layers = {0: [FOUNDER]}
        self.held = set(FOUNDER)
        self.groups = {x: group for group, x in enumerate(FOUNDER)}
        self.birth_round = dict.fromkeys(FOUNDER, 0)
        self.blocks = {}
        self._words = dict.fromkeys(FOUNDER, ())
        self._members = {}
        self._law_set = {FOUNDER}

    def member(self, distinction, slot, round_number, *, reuse=False):
        if slot == 0:
            return distinction
        if slot not in (1, 2):
            raise ValueError(f"invalid block slot {slot}")

        stamp = 0 if reuse else round_number
        key = (distinction, stamp, slot)
        if key not in self._members:
            member = len(self.groups)
            self._members[key] = member
            self.groups[member] = self.groups[distinction]
            parent_word = self._words[distinction]
            self._words[member] = parent_word + (0,) * (round_number - 1 - len(parent_word)) + (slot,)

        first = self._members.get((distinction, stamp, 1))
        second = self._members.get((distinction, stamp, 2))
        if first is not None and second is not None:
            self.blocks[distinction, round_number] = (distinction, first, second)
        return self._members[key]

    def register(self, law, round_number):
        law = tuple(sorted(law))
        if len(law) != 3 or len(set(law)) != 3 or law in self._law_set:
            raise ValueError(f"invalid birth {law}")
        if not self.held.intersection(law):
            raise ValueError(f"birth shares no held distinction: {law}")
        introduced = set(law) - self.held
        if introduced.difference(self.groups):
            raise ValueError(f"birth uses unallocated distinctions: {law}")
        if round_number not in self.layers:
            self.layers[round_number] = self.laws.copy()
        for distinction in introduced:
            self.birth_round[distinction] = round_number
        self.held.update(law)
        self._law_set.add(law)
        self.laws.append(law)
        self.layers[round_number].append(law)


def ordered_cover(pattern):
    """First available law in written order, starting from the slot-zero law."""
    unused = [law for law in pattern if law != SLOT_ZERO]
    held = set(SLOT_ZERO)
    result = []
    while unused:
        next_law = next((law for law in unused if held.intersection(law)), None)
        if next_law is None:
            result.extend(unused)
            break
        unused.remove(next_law)
        held.update(next_law)
        result.append(next_law)
    return result


def schedule_births(laws, proposals):
    """Return the order after retries, the number of waits, and the final stall size."""
    known = set(laws)
    held = {distinction for law in known for distinction in law}
    pending = list(proposals)
    scheduled = []
    waits = 0
    while pending:
        deferred = []
        for law in pending:
            if law in known:
                continue
            if not held.intersection(law):
                waits += 1
                deferred.append(law)
                continue
            known.add(law)
            held.update(law)
            scheduled.append(law)
        if len(deferred) == len(pending):
            return scheduled, waits, len(deferred)
        pending = deferred
    return scheduled, waits, 0


def power(pattern, rounds):
    """Build the direct product of the written pattern, independently of births."""
    width = 3 ** rounds
    weights = [3 ** i for i in reversed(range(rounds))]
    return frozenset(
        tuple(group * width + sum((law[group] - 3 * group) * weight for law, weight in zip(word, weights))
              for group in range(3))
        for word in product(pattern, repeat=rounds)
    )


def named_laws(stage, rounds):
    """Read the allocated names at the given depth, ordered by group and word."""
    width = 3 ** rounds
    labels = {}
    for x in stage.held:
        digits = stage._words[x]
        offset = sum(digit * 3 ** (rounds - index - 1) for index, digit in enumerate(digits))
        labels[x] = stage.groups[x] * width + offset
    if len(labels) != len(set(labels.values())):
        raise ValueError("two distinctions have the same name")
    return frozenset(tuple(sorted(labels[x] for x in law)) for law in stage.laws)


def _normalize(laws):
    distinct_laws = {tuple(sorted(law)) for law in laws}
    names = sorted({x for law in distinct_laws for x in law})
    renumber = {x: index for index, x in enumerate(names)}
    triples = tuple(sorted(tuple(renumber[x] for x in law) for law in distinct_laws))
    return len(names), triples


@lru_cache(maxsize=1)
def _registered_reader():
    source = (Path(__file__).resolve().parents[3] / "experiments" / "KNOTS-ALONE-20261111-001A" /
              "KNOTS-ALONE-20261111-001A-E001_knots_alone_census" / "knots_alone.py")
    spec = spec_from_file_location("registered_reader", source)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def registered_faithful(laws):
    """Call the registered gate directly, on the distinctions actually held."""
    size, triples = _normalize(laws)
    module = _registered_reader()
    return bool(module.read_law_sat(size, triples, module.LAWS["NAE"]).get("faithful"))


@lru_cache(maxsize=6)
def _triple_indices(size):
    triples = np.empty((comb(size, 3), 3), dtype=np.int32)
    start = 0
    for first in range(size - 2):
        second, third = np.triu_indices(size - first - 1, 1)
        stop = start + len(second)
        triples[start:stop, 0] = first
        triples[start:stop, 1] = second + first + 1
        triples[start:stop, 2] = third + first + 1
        start = stop
    return triples


def _sample_masks(solver, size):
    """Each bit represents an actual allowed state. Missing bits still require a SAT check."""
    rng = random.Random(0)
    rows = np.empty((128, size), dtype=bool)
    for row in rows:
        solver.set_phases([(x + 1) if rng.getrandbits(1) else -(x + 1) for x in range(size)])
        if not solver.solve():
            raise RuntimeError("the set of allowed states changed during sampling")
        row[:] = np.asarray(solver.get_model(), dtype=np.int32)[:size] > 0
    return np.ascontiguousarray(np.packbits(rows.T, axis=1)).view(np.uint64)


def _clauses(laws):
    for law in laws:
        yield [x + 1 for x in law]
        yield [-(x + 1) for x in law]


@lru_cache(maxsize=512)
def _exact_faithful(size, laws):
    if not laws:
        return True
    with Solver(name="maplechrono", bootstrap_with=_clauses(laws)) as solver:
        if not solver.solve():
            return False
        masks = _sample_masks(solver, size)

        # Global complement supplies both values for each distinction. Relative
        # words represent both members of each complementary pair of words.
        first, second = np.triu_indices(size, 1)
        different = masks[first] ^ masks[second]
        for opposite, evidence in ((False, ~different), (True, different)):
            for index in np.flatnonzero(~evidence.any(axis=1)):
                a, b = int(first[index]) + 1, int(second[index]) + 1
                if not solver.solve(assumptions=[-a, b if opposite else -b]):
                    return False

        # The held triples already exclude 000 and 111. Pair freedom prevents
        # any other exclusion for them. Read all four relative words elsewhere.
        held = set(laws)
        triples = _triple_indices(size)
        chunk_size = 120_000
        for start in range(0, len(triples), chunk_size):
            chunk = triples[start:start + chunk_size]
            first, second, third = chunk.T
            relative_b = masks[first] ^ masks[second]
            relative_c = masks[first] ^ masks[third]
            for opposite_b, opposite_c in product((False, True), repeat=2):
                evidence_b = relative_b if opposite_b else ~relative_b
                evidence_c = relative_c if opposite_c else ~relative_c
                unseen = np.flatnonzero(~(evidence_b & evidence_c).any(axis=1))
                for index in unseen:
                    law = tuple(map(int, chunk[index]))
                    if law in held:
                        continue
                    a, b, c = (x + 1 for x in law)
                    if not solver.solve(assumptions=[-a, b if opposite_b else -b, c if opposite_c else -c]):
                        return False
        return True


def faithful(laws):
    """Exact verdict with packed witnesses and SAT for every unseen relative word."""
    return _exact_faithful(*_normalize(laws))


def read_blocks(stage, rounds):
    """Read the written block majorities and retract each law from the top reading."""
    clauses = []
    raw_ids = {x: index for index, x in enumerate(sorted(stage.held), start=1)}
    values = raw_ids
    next_id = len(values) + 1
    intermediate = []
    for depth in range(rounds, 0, -1):
        if depth - 1 not in stage.layers:
            return None
        previous = stage.layers[depth - 1]
        previous_distinctions = {x for law in previous for x in law}
        blocks = {x: stage.blocks.get((x, depth), ()) for x in sorted(previous_distinctions)}
        occurrences = [member for block in blocks.values() for member in block]
        if any(len(block) != 3 for block in blocks.values()):
            return None
        if len(occurrences) != len(values) or set(occurrences) != set(values):
            return None
        readings = {}
        for distinction, block in blocks.items():
            output = next_id
            next_id += 1
            readings[distinction] = output
            for a, b in combinations((values[member] for member in block), 2):
                clauses.extend(([-a, -b, output], [a, b, -output]))
        values = readings
        if depth > 1:
            intermediate.append([tuple(values[x] for x in law) for law in previous])

    top = [values[x] for x in FOUNDER]
    selectors = list(range(next_id, next_id + len(stage.laws)))
    for selector, law in zip(selectors, stage.laws):
        ids = [raw_ids[x] for x in law]
        clauses.extend(([-selector, *ids], [-selector, *(-x for x in ids)]))

    with Solver(bootstrap_with=clauses) as solver:
        allowed = solver.solve(assumptions=selectors)

        def bound(reading):
            return not solver.solve(assumptions=selectors + [-x for x in reading])

        top_bound = allowed and bound(top)
        needed = 0
        if top_bound:
            for index, selector in enumerate(selectors):
                selectors[index] = -selector
                needed += not bound(top)
                selectors[index] = selector
        layers = [
            {"layer": layer, "crossings": len(readings), "bound": sum(bound(reading) for reading in readings)}
            for layer, readings in enumerate(intermediate, start=1)
        ]
    return {
        "top_bound": top_bound,
        "laws_needed": needed,
        "layers": layers,
        "strict": top_bound and needed == len(stage.laws) and all(row["bound"] == row["crossings"] for row in layers),
    }
