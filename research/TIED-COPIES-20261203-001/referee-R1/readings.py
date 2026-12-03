"""Independent reconstruction of finite stages and their readings."""

from collections import defaultdict
from itertools import combinations, product

from pysat.solvers import Solver


PATTERNS = {
    "P6": ((0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 3, 7), (1, 4, 8), (2, 5, 6)),
    "S6": ((0, 3, 6), (0, 3, 7), (1, 4, 6), (1, 4, 7), (2, 5, 6), (2, 5, 8)),
    "F5": ((0, 3, 6), (0, 4, 7), (0, 5, 8), (1, 3, 7), (2, 4, 6)),
    "C7": ((0, 3, 6), (0, 3, 7), (0, 4, 6), (1, 4, 7), (2, 4, 8), (2, 5, 7), (2, 5, 8)),
}


def block_triple(knot):
    return tuple(x // 3 for x in sorted(knot))


def under(knot, slots):
    """Place an ordered triple of slots beneath an ordered knot."""
    return tuple(3 * x + slot for x, slot in zip(knot, slots, strict=True))


def tensor_stage(cover, height):
    """Return R^h in lexicographic order of its words of cover-law indices."""
    if height < 0:
        raise ValueError("height must be nonnegative")
    knots = ((0, 1, 2),)
    slots = tuple(tuple(x % 3 for x in knot) for knot in _normalize(cover))
    for _ in range(height):
        knots = tuple(under(parent, child) for parent in knots for child in slots)
    return knots


def plain_crossings(cover, height):
    return {level: tensor_stage(cover, level) for level in range(1, height)}


def grow(cover, knots, rule):
    """Place either each knot's current local pattern or R beneath that knot."""
    knots = _normalize(knots)
    if rule == "write":
        slots = tuple(tuple(x % 3 for x in knot) for knot in _normalize(cover))
        return tuple(sorted(under(knot, row) for knot in knots for row in slots))
    if rule == "copy":
        patterns = defaultdict(list)
        for knot in knots:
            patterns[block_triple(knot)].append(tuple(x % 3 for x in knot))
        return tuple(sorted(under(knot, row) for knot in knots for row in patterns[block_triple(knot)]))
    raise ValueError(f"unknown growth rule {rule!r}")


def _normalize(knots):
    knots = tuple(tuple(sorted(knot)) for knot in knots)
    if any(len(knot) != 3 or len(set(knot)) != 3 or knot[0] < 0 for knot in knots):
        raise ValueError("each knot must hold three distinct nonnegative indices")
    if len(set(knots)) != len(knots):
        raise ValueError("the stage must be a set of knots")
    return knots


def _literals(variables, word):
    return [var if value else -var for var, value in zip(variables, word, strict=True)]


def _nae(knots):
    for knot in knots:
        variables = [x + 1 for x in knot]
        yield variables
        yield [-v for v in variables]


def _components(size, need_sets):
    related = [set() for _ in range(size)]
    for indices in need_sets:
        if indices:
            first, *rest = indices
            related[first].update(rest)
            for index in rest:
                related[index].add(first)
    remaining = set(range(size))
    sizes = []
    while remaining:
        pending = [remaining.pop()]
        count = 0
        while pending:
            index = pending.pop()
            count += 1
            unseen = related[index] & remaining
            pending.extend(unseen)
            remaining.difference_update(unseen)
        sizes.append(count)
    return sorted(sizes)


class Stage:
    """SAT readings for one finite stage. Omission indices follow input order."""

    def __init__(self, knots, height, crossings):
        if height < 1:
            raise ValueError("a stage of readings must have positive height")
        self.knots = _normalize(knots)
        self.height = height
        self.distinctions = 3 ** (height + 1)
        if any(knot[-1] >= self.distinctions for knot in self.knots):
            raise ValueError("knot outside the registered bottom distinctions")
        self.crossings = {level: tuple(tuple(triple) for triple in triples)
                          for level, triples in crossings.items()}
        if any(level <= 0 or level >= height for level in self.crossings):
            raise ValueError("crossings must be at intermediate levels")

        clauses = []
        self.layers = {height: tuple(range(1, self.distinctions + 1))}
        next_variable = self.distinctions + 1
        for level in range(height - 1, -1, -1):
            children = self.layers[level + 1]
            parents = tuple(range(next_variable, next_variable + len(children) // 3))
            self.layers[level] = parents
            next_variable += len(parents)
            for block, parent in enumerate(parents):
                inputs = children[3 * block:3 * block + 3]
                for word in product((0, 1), repeat=3):
                    majority = parent if sum(word) >= 2 else -parent
                    clauses.append([-lit for lit in _literals(inputs, word)] + [majority])
        self._selectors = tuple(range(next_variable, next_variable + len(self.knots)))
        for select, knot in zip(self._selectors, self.knots):
            for clause in _nae((knot,)):
                clauses.append([-select, *clause])
        self._solver = Solver(name="minicard", bootstrap_with=clauses)
        self._full = list(self._selectors)
        self._without = {}
        self._full_bounds = {}

    def __enter__(self):
        return self

    def __exit__(self, *exception):
        self.close()

    def close(self):
        self._solver.delete()

    def _at(self, level, triple):
        readings = self.layers[level]
        if len(triple) != 3 or any(x < 0 or x >= len(readings) for x in triple):
            raise ValueError("expected three indices of readings at that level")
        return [readings[x] for x in triple]

    def _active(self, omit):
        if omit is None:
            return self._full
        if omit < 0 or omit >= len(self.knots):
            raise IndexError(omit)
        if omit not in self._without:
            switches = self._full.copy()
            switches[omit] *= -1
            self._without[omit] = switches
        return self._without[omit]

    def _bound_candidates(self, level, triple):
        """For a bound triple, a core contains every possible necessary knot."""
        key = (level, tuple(triple))
        if key not in self._full_bounds:
            negatives = [-v for v in self._at(level, triple)]
            if self._solver.solve(assumptions=self._full + negatives):
                self._full_bounds[key] = None
            else:
                core = set(self._solver.get_core() or self._full)
                self._full_bounds[key] = tuple(i for i, select in enumerate(self._selectors) if select in core)
        return self._full_bounds[key]

    def bound(self, level, triple, omit=None):
        """The triple excludes both constant words by global bit complementation."""
        active = self._active(omit)
        candidates = self._bound_candidates(level, triple)
        if omit is None or candidates is None:
            return candidates is not None
        if omit not in candidates:
            return True
        negatives = [-v for v in self._at(level, triple)]
        return not self._solver.solve(assumptions=active + negatives)

    def triple_relation(self, level, triple, omit=None):
        """Project allowed states onto the specified three readings in order."""
        allowed = set()
        variables = self._at(level, triple)
        for tail in product((0, 1), repeat=2):
            word = (0, *tail)
            if self._solver.solve(assumptions=self._active(omit) + _literals(variables, word)):
                allowed.add(word)
                allowed.add(tuple(1 - value for value in word))
        return allowed

    def _need_set(self, level, triple):
        candidates = self._bound_candidates(level, triple)
        if candidates is None:
            return None
        negatives = [-v for v in self._at(level, triple)]
        return tuple(index for index in candidates
                     if self._solver.solve(assumptions=self._active(index) + negatives))

    def read(self, need_sets=True):
        """Read strictness, the exact top need set, and optionally the work groups."""
        top = self._need_set(0, (0, 1, 2))
        crossings = {}
        for level, triples in sorted(self.crossings.items()):
            crossings[level] = {"crossings": len(triples),
                                "bound": sum(self.bound(level, triple) for triple in triples)}
        result = {"knots": len(self.knots), "top bound": top is not None,
                  "top need set": top, "knots needed at the top": None if top is None else len(top),
                  "crossings": crossings,
                  "strict": top is not None and len(top) == len(self.knots)
                  and all(row["bound"] == row["crossings"] for row in crossings.values())}
        if need_sets:
            needs = {(level, triple): self._need_set(level, triple)
                     for level, triples in sorted(self.crossings.items()) for triple in triples}
            result["need sets"] = needs
            result["groups"] = _components(len(self.knots), needs.values())
        return result


def gate(knots):
    """Faithfulness on held distinctions, by exact projected word checks."""
    knots = _normalize(knots)
    held = sorted({x for knot in knots for x in knot})
    numbering = {x: number for number, x in enumerate(held)}
    dense = {tuple(numbering[x] for x in knot) for knot in knots}
    with Solver(name="maplechrono", bootstrap_with=list(_nae(sorted(dense)))) as solver:
        if not solver.solve():
            return False
        # A held distinction is free because every model has a complement.
        # Pack witnessed values so each successful query can certify later words.
        positive = [0] * len(held)
        negative = positive.copy()
        witness = 1

        def remember():
            nonlocal witness
            for literal in solver.get_model():
                mask = positive if literal > 0 else negative
                mask[abs(literal) - 1] |= witness
            witness <<= 1

        def allowed(literals):
            if not solver.solve(assumptions=literals):
                return False
            remember()
            return True

        remember()
        for a, b in combinations(range(len(held)), 2):
            if not (negative[a] & negative[b] or positive[a] & positive[b] or allowed([-a - 1, -b - 1])):
                return False
            if not (negative[a] & positive[b] or positive[a] & negative[b] or allowed([-a - 1, b + 1])):
                return False

        # With every pair free, a knot's own two excluded words are its only
        # exclusions. Every other triple must admit all four complementary pairs.
        for a, b, c in combinations(range(len(held)), 3):
            if (a, b, c) in dense:
                continue
            same_ab = negative[a] & negative[b]
            flipped_ab = positive[a] & positive[b]
            if not (same_ab & negative[c] or flipped_ab & positive[c] or allowed([-a - 1, -b - 1, -c - 1])):
                return False
            if not (same_ab & positive[c] or flipped_ab & negative[c] or allowed([-a - 1, -b - 1, c + 1])):
                return False
            opposed_ab = negative[a] & positive[b]
            flipped_ab = positive[a] & negative[b]
            if not (opposed_ab & negative[c] or flipped_ab & positive[c] or allowed([-a - 1, b + 1, -c - 1])):
                return False
            if not (opposed_ab & positive[c] or flipped_ab & negative[c] or allowed([-a - 1, b + 1, c + 1])):
                return False
    return True


def _representatives(knots, distinctions):
    variables = [x + 1 for x in distinctions]
    with Solver(name="maplechrono", bootstrap_with=list(_nae(knots))) as solver:
        if not variables:
            return {()} if solver.solve() else set()
        return {(0, *tail) for tail in product((0, 1), repeat=len(variables) - 1)
                if solver.solve(assumptions=_literals(variables, (0, *tail)))}


def split(knots, part_indices):
    """Compare the two parts' exact projections onto their shared distinctions."""
    knots = _normalize(knots)
    select = set(part_indices)
    if not select <= set(range(len(knots))):
        raise IndexError("part includes an index not held by the stage")
    part = tuple(knot for i, knot in enumerate(knots) if i in select)
    rest = tuple(knot for i, knot in enumerate(knots) if i not in select)
    shared = sorted({x for knot in part for x in knot} & {x for knot in rest for x in knot})
    left = _representatives(part, shared)
    right = _representatives(rest, shared)
    multiplier = 2 if shared else 1
    return {"shared": len(shared), "S states on I": multiplier * len(left),
            "T states on I": multiplier * len(right), "T does not reach S": left <= right,
            "S does not reach T": right <= left, "two-way": left == right}
