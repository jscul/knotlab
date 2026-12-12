"""Finite marked interface summaries and synchronous cost composition."""

from dataclasses import dataclass
from functools import cached_property
from itertools import combinations, product


@dataclass(frozen=True)
class Gate:
    names: tuple
    rule: str = "nae"

    def allows(self, bits):
        if self.rule == "nae":
            return 0 < sum(bits) < len(bits)
        if self.rule == "same":
            return bits[0] == bits[1]
        if self.rule == "even":
            return sum(bits) % 2 == 0
        raise ValueError(self.rule)


@dataclass(frozen=True)
class Family:
    ordinary: frozenset
    erased: frozenset

    def properties(self):
        """After hiding the remaining ports, with no constraints above this block."""
        return (0 in self.ordinary, 0 not in self.erased, any(self.ordinary))


def code(names, assignment):
    return sum(assignment[n] << i for i, n in enumerate(names))


def subsets(options, count):
    return (chosen for n in range(min(count, len(options)) + 1) for chosen in combinations(options, n))


class Block:
    def __init__(self, ports=(), owned=(), gates=(), children=()):
        self.ports, self.owned, self.gates, self.children = ports, owned, gates, children
        self.cached_masks = {}
        self.cached_summaries = {}

    @cached_property
    def introductions(self):
        names = set(self.owned)
        for child in self.children:
            assert names.isdisjoint(child.introductions)
            names.update(child.introductions)
        return frozenset(names)

    @cached_property
    def rows(self):
        names = tuple(dict.fromkeys((*self.ports, *self.owned,
                                    *(n for child in self.children for n in child.ports))))
        assert all(n in names for gate in self.gates for n in gate.names)
        rows = []
        for word in product((0, 1), repeat=len(names)):
            a = dict(zip(names, word))
            if all(gate.allows(tuple(a[n] for n in gate.names)) for gate in self.gates):
                rows.append((1 << code(self.ports, a), code(self.owned, a),
                             tuple(1 << code(child.ports, a) for child in self.children)))
        return rows

    def all_gates(self):
        return frozenset(self.gates).union(*(child.all_gates() for child in self.children))

    def port_mask(self, positions, bits, children):
        key = (positions, bits, children)
        if key not in self.cached_masks:
            accepted = 0
            for port, local, outgoing in self.rows:
                if local & positions == bits and all(mask & word for mask, word in zip(children, outgoing)):
                    accepted |= port
            self.cached_masks[key] = accepted
        return self.cached_masks[key]

    def compose(self, marks, child_families):
        key = (marks, child_families)
        if key in self.cached_summaries:
            return self.cached_summaries[key]
        positions = tuple(1 << i for i, n in enumerate(self.owned) if n in marks)
        visible = sum(positions)
        ordinary_children = tuple(f.ordinary for f in child_families)
        words = [sum(letter * pos for letter, pos in zip(word, positions))
                 for word in product((0, 1), repeat=len(positions))]
        ordinary = set()
        erased = set()
        for masks in product(*ordinary_children):
            for word in words:
                ordinary.add(self.port_mask(visible, word, masks))
                for place in positions:
                    # Removing a local pin forms the union over its two values with all other pins held.
                    erased.add(self.port_mask(visible ^ place, word & ~place, masks))
        for k, child in enumerate(child_families):
            cases = (*ordinary_children[:k], child.erased, *ordinary_children[k + 1:])
            for masks in product(*cases):
                for word in words:
                    erased.add(self.port_mask(visible, word, masks))
        family = Family(frozenset(ordinary), frozenset(erased))
        self.cached_summaries[key] = family
        return family

    def read(self, marks):
        assert set(marks) <= self.introductions
        return self.compose(tuple(n for n in self.owned if n in marks),
                            tuple(child.read(set(marks) & child.introductions) for child in self.children))

    def minima(self, flags, budget):
        children = [child.minima(flags, budget) for child in self.children]
        result = {}

        def bundles(k, left, tag):
            if k == len(children):
                yield (), left, tag
                return
            for (child_tag, family), cost in children[k].items():
                if cost <= left:
                    for later, remaining, combined in bundles(k + 1, left - cost, tag | child_tag):
                        yield (family, *later), remaining, combined

        for marks in subsets(self.owned, budget):
            tag = flags_for(flags, marks)
            for rows, left, combined in bundles(0, budget - len(marks), tag):
                key = (combined, self.compose(marks, rows))
                cost = budget - left
                result[key] = min(result.get(key, cost), cost)
        return result


def flags_for(flags, chosen):
    union = 0
    for name in chosen:
        union |= flags.get(name, 0)
    return union
