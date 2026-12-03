"""Exact projection and majority readers for the strict-tower referee check.

The gate checks satisfiability, freedom of each pair, and the entire relation
of every triple of held distinctions. Complementation gives both values of
every distinction in a satisfiable stage and halves the words to query. With
free pairs, the only possible missing words of a triple are one opposite
pair. Representatives of any two different complement classes can be chosen
to differ in one value. Forbidding those words forbids a word on their shared
pair. A listed NAE law already excludes 000 and 111, so it has exactly that
relation. Conversely, any missing word on an unlisted triple fails the gate.
This gives the same verdict as reading the registered gate's projections.
"""

from collections import defaultdict
from dataclasses import dataclass
from functools import cache
from itertools import combinations, product

from pysat.solvers import Solver


SLOTS = {
    "P6": ((0, 1), (1, 2), (2, 0)),
    "S6": ((0, 1), (0, 1), (0, 2)),
}


def digits(number, height):
    return tuple(number // 3**place % 3 for place in reversed(range(height)))


def number(word):
    result = 0
    for letter in word:
        result = 3 * result + letter
    return result


@cache
def neighborhoods(height, pattern="P6"):
    return tuple(
        tuple(sorted(number(q) for q in product(*(SLOTS[pattern][letter] for letter in p))))
        for p in product(range(3), repeat=height)
    )


def top_laws(pattern):
    if pattern == "P6":
        return tuple((p, p + 3, SLOTS[pattern][p][step] + 6) for step in range(2) for p in range(3))
    return tuple((p, p + 3, q + 6) for p, slot in enumerate(SLOTS[pattern]) for q in slot)


@cache
def tower(height, pattern="P6"):
    """The laws on paired A/B words and their permitted C words, in record order."""
    side = 3**height
    laws = [(p, side + p, 2 * side + q) for p, options in enumerate(neighborhoods(height, pattern))
            for q in options]
    layer = {(a, c - 6): index for index, (a, _, c) in enumerate(top_laws(pattern))}

    def record_order(knot):
        a, _, c = knot
        return tuple(layer[p, q] for p, q in zip(digits(a, height), digits(c - 2 * side, height)))

    return tuple(sorted(laws, key=record_order)), 3 * side


def embed(height, knot, pattern="P6", copy=0):
    """Prepend the first-law letters. A distinction outside the small tower keeps its index."""
    side = 3**height
    prefixes = top_laws(pattern)[copy]
    return tuple(sorted(
        (prefixes[x // side] * side + x % side if x < 3 * side else x) for x in knot
    ))


@dataclass(frozen=True)
class GateResult:
    kept: bool
    reason: str
    witness: tuple = ()
    forced: tuple = ()
    other_bonds: tuple = ()


def _clauses(knots):
    for knot in knots:
        literals = [x + 1 for x in knot]
        yield literals
        yield [-x for x in literals]


def _word_lits(distinctions, word):
    return [i + 1 if bit else -(i + 1) for i, bit in zip(distinctions, word)]


def gate(knots):
    """Read each projection directly with temporary pins, for arbitrary NAE stages."""
    held_knots = {tuple(sorted(knot)) for knot in knots}
    held_distinctions = sorted({x for knot in held_knots for x in knot})
    with Solver(bootstrap_with=list(_clauses(held_knots))) as solver:
        if not solver.solve():
            return GateResult(False, "no allowed state")
        for pair in combinations(held_distinctions, 2):
            for word in ((0, 0), (0, 1)):
                if not solver.solve(assumptions=_word_lits(pair, word)):
                    return GateResult(False, "tied pair", tuple(zip(pair, word)))
        forced, other = [], []
        for triple in combinations(held_distinctions, 3):
            if triple in held_knots:
                continue
            for tail in product(range(2), repeat=2):
                word = (0, *tail)
                if not solver.solve(assumptions=_word_lits(triple, word)):
                    (other if any(word) else forced).append(tuple(zip(triple, word)))
                    break
    return _gate_bonds(forced, other)


def _gate_bonds(forced, other):
    if forced:
        return GateResult(False, "implied not-all-equal relation unheld", min(forced),
                          tuple(sorted(forced)), tuple(sorted(other)))
    if other:
        return GateResult(False, "bond of another shape", min(other), (), tuple(sorted(other)))
    return GateResult(True, "kept")


def _proper_parts(mask):
    part = (mask - 1) & mask
    while part:
        yield part
        part = (part - 1) & mask


def _minimal(masks):
    if 0 in masks:
        return {0}
    kept = set()
    for mask in sorted(masks, key=int.bit_count):
        if kept.isdisjoint(_proper_parts(mask)):
            kept.add(mask)
    return kept


def _decode(mask):
    word = []
    while mask:
        bit = mask & -mask
        word.append(divmod(bit.bit_length() - 1, 2))
        mask ^= bit
    return tuple(word)


def _add_pin(index, value):
    return 1 << (2 * index + value)


def _join(left, right, even_bits, base_forbidden):
    merged = set()
    for a in left:
        if a.bit_count() == 3:
            if a in right or not right.isdisjoint(_proper_parts(a)):
                merged.add(a)
            continue
        for b in right:
            word = a | b
            if word.bit_count() <= 3 and not (word & (word >> 1) & even_bits) and word not in base_forbidden:
                merged.add(word)
    return _minimal(merged)


class TowerGate:
    """Read a tower with one added law using finite partial assignments.

    A partial assignment to the paired-law family extends precisely when it
    has no assigned monochromatic law and no oppositely assigned equal A/B
    pairs with intersecting C sets. In the converse, complete each partly
    assigned A/B pair with opposite values. Fill each C according to all
    demands, giving unconstrained C distinctions either value. The displayed
    failures therefore generate all forbidden partial assignments.

    For each allowed word on the added law, build the partial assignments that
    prevent it. These disagree on one of its distinctions or complete a base
    prohibition involving at least one of its pins. To prevent every allowed
    word, a query must contain a union selecting one such cause per word.
    Discard inconsistent unions, base prohibitions and unions larger than
    three. Removing supersets is safe since the smaller conflict persists
    under more pins. The remaining minimal prohibitions give the exact new
    restrictions on pairs and triples. This argument also works with one C
    choice omitted from a paired A/B word.
    """

    def __init__(self, height, pattern="P6", omit=()):
        laws, self.n = tower(height, pattern)
        self.laws = frozenset(laws).difference(omit)
        side = self.n // 3
        options = [set() for _ in range(side)]
        self.by_pin = defaultdict(set)
        self.base_forbidden = set()

        def record(pins):
            mask = sum(pins)
            for pin in pins:
                self.by_pin[pin].add(mask)
            if len(pins) == 3:
                self.base_forbidden.add(mask)

        for a, b, c in self.laws:
            options[a].add(c)
            for value in (0, 1):
                record([_add_pin(x, value) for x in (a, b, c)])
        for p, q in combinations(range(side), 2):
            if options[p].isdisjoint(options[q]):
                continue
            for value in (0, 1):
                record([_add_pin(p, value), _add_pin(side + p, value),
                        _add_pin(q, 1 - value), _add_pin(side + q, 1 - value)])

    def add(self, knot):
        knot = tuple(sorted(knot))
        if len(knot) != 3 or len(set(knot)) != 3 or knot[0] < 0:
            raise ValueError("an added law needs three distinct nonnegative indices")
        if knot in self.laws:
            return GateResult(True, "kept")

        support = sum(3 << (2 * x) for x in knot)
        even_bits = ((1 << (2 * max(self.n, knot[-1] + 1))) - 1) // 3
        families = []
        for word in product(range(2), repeat=3):
            if word[0] == word[1] == word[2]:
                continue
            pins = [_add_pin(x, bit) for x, bit in zip(knot, word)]
            disagree = [_add_pin(x, 1 - bit) for x, bit in zip(knot, word)]
            forbidden_pins = sum(disagree)
            blockers = self.by_pin[pins[0]] | self.by_pin[pins[1]] | self.by_pin[pins[2]]
            remainders = {mask & ~support for mask in blockers if not (mask & forbidden_pins)}
            families.append(_minimal(remainders.union(disagree)))

        new_forbidden = {0}
        for family in sorted(families, key=len):
            if family != {0}:
                new_forbidden = _join(new_forbidden, family, even_bits, self.base_forbidden)
            if not new_forbidden:
                return GateResult(True, "kept")

        tied, forced, other = [], [], []
        for mask in sorted(new_forbidden):
            if not mask:
                return GateResult(False, "no allowed state")
            word = _decode(mask)
            if word[0][1]:
                continue  # The opposite word will be read instead.
            if len(word) == 1:
                return GateResult(False, "frozen distinction", word)
            if len(word) == 2:
                tied.append(word)
                continue
            if all(value == 0 for _, value in word):
                if tuple(x for x, _ in word) != knot:
                    forced.append(word)
            else:
                other.append(word)
        if tied:
            return GateResult(False, "tied pair", min(tied))
        return _gate_bonds(forced, other)


def _projection_words(solver, assumptions, variables, candidates=None):
    if candidates is None:
        candidates = ((0, *tail) for tail in product(range(2), repeat=len(variables) - 1))
    present = set()
    for word in candidates:
        if word[0]:
            continue
        pins = [var if value else -var for var, value in zip(variables, word)]
        if solver.solve(assumptions=assumptions + pins):
            present.add(word)
            present.add(tuple(1 - value for value in word))
    return present


class Readings:
    """Read recursive majorities, with removable law assumptions for deletion checks."""

    def __init__(self, height, knots, pattern="P6"):
        self.height = height
        self.pattern = pattern
        self.knots = tuple(tuple(sorted(knot)) for knot in knots)
        self.n = 3**(height + 1)
        self.layers = [tuple(range(1, self.n + 1))]
        next_variable = max(self.n, max(x + 1 for knot in self.knots for x in knot)) + 1
        clauses = []
        while len(self.layers[-1]) > 3:
            layer = self.layers[-1]
            parents = tuple(range(next_variable, next_variable + len(layer) // 3))
            for j, parent in enumerate(parents):
                a, b, c = layer[3*j:3*j+3]
                clauses.extend(([-parent, a, b], [-parent, a, c], [-parent, b, c],
                                [parent, -a, -b], [parent, -a, -c], [parent, -b, -c]))
            self.layers.append(parents)
            next_variable += len(parents)
        self.active = tuple(range(len(self.knots)))
        self.selectors = tuple(range(next_variable, next_variable + len(self.knots)))
        for selector, knot in zip(self.selectors, self.knots):
            clauses.extend([[-selector, *clause] for clause in _clauses((knot,))])
        self.solver = Solver(bootstrap_with=clauses)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.solver.delete()

    def assumptions(self, active=None):
        active = self.active if active is None else active
        return [self.selectors[j] for j in active]

    def top_bound(self, active=None):
        pins = [-x for x in self.layers[-1]]
        return not self.solver.solve(assumptions=self.assumptions(active) + pins)

    def _deletion_models(self, active=None, candidates=None):
        active = self.active if active is None else tuple(active)
        candidates = active if candidates is None else candidates
        pins = [-x for x in self.layers[-1]]
        selectors = self.assumptions(active)
        for j in candidates:
            all_but_j = [s for s in selectors if s != self.selectors[j]]
            if self.solver.solve(assumptions=all_but_j + pins):
                yield j, self.solver.get_model()

    def deletion_witnesses(self):
        """One state taking the top word 000 per law with a deletion witness."""
        return {self.knots[j]: tuple(x > 0 for x in model[:self.n])
                for j, model in self._deletion_models()}

    def needed(self, active=None, candidates=None):
        """Every law whose omission locally frees the top word 000."""
        return tuple(self.knots[j] for j, _ in self._deletion_models(active, candidates))

    def implied(self, active=None, candidates=None):
        active = self.active if active is None else tuple(active)
        candidates = active if candidates is None else candidates
        selectors = self.assumptions(active)
        implied_laws = []
        for j in candidates:
            all_but_j = [s for s in selectors if s != self.selectors[j]]
            pin = [-(x + 1) for x in self.knots[j]]
            if not self.solver.solve(assumptions=all_but_j + pin):
                implied_laws.append(self.knots[j])
        return tuple(implied_laws)

    def crossings(self, active=None):
        assumptions = self.assumptions(active)
        result = []
        for j, layer in enumerate(self.layers[1:-1], start=1):
            projected_laws, _ = tower(self.height - j, self.pattern)
            bound = sum(not self.solver.solve(assumptions=assumptions + [-layer[x] for x in law])
                        for law in projected_laws)
            result.append((j, bound, len(projected_laws)))
        return tuple(result)

    def top_words(self, active=None):
        return _projection_words(self.solver, self.assumptions(active), self.layers[-1])

    def below_words(self, active=None, candidates=None):
        return _projection_words(self.solver, self.assumptions(active), self.layers[-2], candidates)
