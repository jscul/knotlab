"""Reconstruct the P6 substitutions and the written fresh certificates."""

from itertools import combinations, product

from pysat.solvers import Solver


# Each letter is a triple of ternary digits, in the recorded law order.
DIGITS = tuple((i, i, (i + step) % 3) for step in (0, 1) for i in range(3))
PATTERN = tuple((a, 3 + b, 6 + c) for a, b, c in DIGITS)
COMPACT_LISTS = ((0, 1, 4, 5, 6, 0), (0, 2, 3, 7, 8, 0))
FULL_LISTS = ((*range(13), 0), (0, *range(13, 27), 0))


def groups(height, offset=0):
    width = 3**height
    return tuple(tuple(range(offset + g * width, offset + (g + 1) * width)) for g in range(3))


def tower(height, offset=0):
    """One law for each word of length height over the six P6 laws."""
    laws = [(offset, offset + 1, offset + 2)]
    for _ in range(height):
        laws = [tuple(offset + 3 * (x - offset) + d for x, d in zip(law, letter))
                for law in laws for letter in DIGITS]
    return laws


def certificate_covers(all_inputs=False):
    """Four-member certificates for a positive majority of three majorities."""
    if all_inputs:
        choices = tuple(combinations(range(3), 2))
        return [tuple(3 * i + a for a in p) + tuple(3 * j + b for b in q)
                for i, j in choices for p, q in product(choices, repeat=2)]
    return [tuple(3 * ((i + d) % 3) + (j + e) % 3 for d, e in product(range(2), repeat=2))
            for i, j in product(range(3), repeat=2)]


def chains(pairs, lists, output):
    knots = []
    for list_index, indices in enumerate(lists):
        for step, (a, b) in enumerate(zip(indices, indices[1:])):
            member = (list_index + step) % 2
            knots.append(tuple(sorted((pairs[a][member], pairs[b][member], output))))
    return list(dict.fromkeys(knots))


def parts(height=3, all_inputs=False):
    """Return base, written birth order, three outputs and the private parts."""
    if height < 2:
        raise ValueError("the written parts read nine distinctions per group")
    a, b, c = groups(height)
    base = tower(height)
    outputs = tuple(range(c[-1] + 1, c[-1] + 4))
    anchor_pairs = sorted({(x, y) for x, y, z in base if z in c[:9]})
    anchors = [(*pair, outputs[2]) for pair in anchor_pairs]
    covers = certificate_covers(all_inputs)
    lists = FULL_LISTS if all_inputs else COMPACT_LISTS
    width = len(covers)
    opening = []
    following = []
    private = []
    fresh = outputs[-1] + 1
    for members, output in zip((a, b, c), outputs):
        pairs = [(fresh + i, fresh + width + i) for i in range(width)]
        fresh += 2 * width
        output_knots = [(output, *pair) for pair in pairs]
        input_knots = [(members[j], *pair) for pair, cover in zip(pairs, covers) for j in cover]
        rest = chains(pairs, lists, output) + input_knots
        opening.extend(output_knots)
        following.extend(rest)
        private.append(output_knots + rest)
    return base, anchors + [outputs] + opening + following, outputs, tuple(private)


class Readings:
    """Exact majority readings under selected active laws and pinned values."""

    def __init__(self, knots, *tower_groups):
        self.knots = tuple(knots)
        identifiers = {x for knot in self.knots for x in knot}
        identifiers.update(x for tower in tower_groups for group in tower for x in group)
        first_selector = max(identifiers, default=-1) + 2
        self.selectors = tuple(range(first_selector, first_selector + len(self.knots)))
        clauses = []
        for selector, knot in zip(self.selectors, self.knots):
            clauses.append((-selector, *(x + 1 for x in knot)))
            clauses.append((-selector, *(-x - 1 for x in knot)))

        next_id = first_selector + len(self.knots)
        tower_layers = []
        for tower_groups_for_copy in tower_groups:
            by_group = [tuple(x + 1 for x in group) for group in tower_groups_for_copy]
            layers = [tuple(x for group in by_group for x in group)]
            while any(len(group) > 1 for group in by_group):
                next_groups = []
                for group in by_group:
                    if len(group) % 3:
                        raise ValueError("a layer must read groups in threes")
                    next_group = []
                    for start in range(0, len(group), 3):
                        inputs = group[start:start + 3]
                        output = next_id
                        next_id += 1
                        next_group.append(output)
                        for word in product((0, 1), repeat=3):
                            opposite = tuple(-x if b else x for x, b in zip(inputs, word))
                            clauses.append((*opposite, output if sum(word) >= 2 else -output))
                    next_groups.append(tuple(next_group))
                by_group = next_groups
                layers.append(tuple(x for group in by_group for x in group))
            tower_layers.append(tuple(layers))
        self.layers = tuple(tower_layers)
        self.solver = Solver(bootstrap_with=clauses)

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.solver.delete()

    def sat(self, indices, literals=()):
        return self.solver.solve(assumptions=[*(self.selectors[i] for i in indices), *literals])

    def bound(self, indices, trip):
        return not (self.sat(indices, trip) or self.sat(indices, [-x for x in trip]))

    def words(self, indices, variables):
        return [word for word in product((0, 1), repeat=len(variables))
                if self.sat(indices, [x if b else -x for x, b in zip(variables, word)])]

    def equivalent(self, indices, a, b):
        return not (self.sat(indices, (a, -b)) or self.sat(indices, (-a, b)))

    def needed(self, indices, candidates, trip):
        return [i for i in candidates if not self.bound([j for j in indices if j != i], trip)]
