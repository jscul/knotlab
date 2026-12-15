"""Finite partition test on named Boolean missing tables with fixed exteriors."""

from collections import Counter
from dataclasses import dataclass
from itertools import combinations


@dataclass(frozen=True)
class Shape:
    cells: tuple
    zero_only: frozenset = frozenset()

    def __post_init__(self):
        names = tuple(n for cell in self.cells for n in cell)
        assert self.cells == tuple(sorted(tuple(sorted(cell)) for cell in self.cells))
        assert all(self.cells) and len(names) == len(set(names))
        assert self.zero_only <= set(self.cells)
        assert all(len(cell) % 2 == 0 for cell in self.zero_only)

    @classmethod
    def make(cls, cells, zero_only=()):
        cells = tuple(sorted(tuple(sorted(cell)) for cell in cells))
        return cls(cells, frozenset(tuple(sorted(cell)) for cell in zero_only))

    def keep_spending(self, spent):
        return all(len(cell) > 1 or cell[0] not in spent for cell in self.cells)

    def force(self, cell):
        return Shape(self.cells, self.zero_only.union((cell,)))

    def merge(self, edges):
        groups = [set(cell) for cell in self.cells]
        for left, right in edges:
            a = next(group for group in groups if left[0] in group)
            b = next(group for group in groups if right[0] in group)
            if a is not b:
                groups.remove(b)
                a.update(b)
        return Shape.make(groups, self.zero_only)


def pack(word, places):
    """Read selected bit positions from a whole word into the given order."""
    return sum(((word >> p) & 1) << i for i, p in enumerate(places))


@dataclass(frozen=True)
class MissingTable:
    common: tuple
    exterior: tuple
    sections: tuple

    @classmethod
    def from_words(cls, names, common, whole_words):
        common = tuple(sorted(common))
        exterior = tuple(n for n in names if n not in common)
        assert len(names) == len(set(names)) and len(common) == len(set(common)) and set(common) <= set(names)
        inside_pos = tuple(names.index(n) for n in common)
        outside_pos = tuple(names.index(n) for n in exterior)
        sections = {}
        for word in whole_words:
            assert 0 <= word < 1 << len(names)
            sections.setdefault(pack(word, outside_pos), set()).add(pack(word, inside_pos))
        return cls(common, exterior, tuple((e, frozenset(words)) for e, words in sorted(sections.items())))

    def witness(self, shape):
        masks = tuple(sum(1 << self.common.index(n) for n in cell) for cell in shape.cells)
        assert sum(masks) == (1 << len(self.common)) - 1
        zero_mask = sum(1 << i for i, cell in enumerate(shape.cells) if cell in shape.zero_only)
        full_count = 1 << (len(self.common) - len(shape.cells))
        for exterior, words in self.sections:
            counts = Counter(sum(((word & cell).bit_count() % 2) << i for i, cell in enumerate(masks)) for word in words)
            for choice, count in sorted(counts.items()):
                if not choice & zero_mask and count == full_count:
                    return {"exterior_bits": exterior, "cell_parities": tuple((choice >> i) & 1 for i in range(len(masks))),
                            "full_fiber_size": full_count}
        return None


def partitions(names):
    if not names:
        yield ()
        return
    first, *rest = names
    for k in range(len(rest) + 1):
        for joined in combinations(rest, k):
            for other in partitions(tuple(n for n in rest if n not in joined)):
                yield ((first, *joined), *other)


def labelled_shapes(common, spent=()):
    for cells in partitions(tuple(sorted(common))):
        if not Shape(cells).keep_spending(spent):
            continue
        even = [cell for cell in cells if len(cell) % 2 == 0]
        for k in range(len(even) + 1):
            for forced in combinations(even, k):
                yield Shape(cells, frozenset(forced))


def scores(actual, rival, shape):
    return {"actual": actual.witness(shape), "rival": rival.witness(shape)}


def candidates(actual, rival, base, spent=(), *, include_merges=True):
    assert actual.common == rival.common and set(spent) <= set(actual.common)
    if not base.keep_spending(spent):
        return
    before = scores(actual, rival, base)
    if before["actual"] is None or before["rival"] is None:
        return
    free = [cell for cell in base.cells if cell not in base.zero_only]
    for cell in free:
        if len(cell) % 2:
            continue
        after = scores(actual, rival, base.force(cell))
        if after["actual"] is None and after["rival"] is not None:
            yield {"kind": "one_zero", "cell": cell, "before": before, "after": after}
    if not include_merges:
        return
    for edge_a, edge_b in combinations(combinations(free, 2), 2):
        degrees = Counter((*edge_a, *edge_b))
        if any(count > len(cell) for cell, count in degrees.items()):
            continue
        one = scores(actual, rival, base.merge((edge_a,)))
        two = scores(actual, rival, base.merge((edge_b,)))
        if one["actual"] is None or two["actual"] is None:
            continue
        both = scores(actual, rival, base.merge((edge_a, edge_b)))
        if both["actual"] is None and both["rival"] is not None:
            yield {"kind": "two_shared" if set(edge_a) & set(edge_b) else "two_disjoint",
                   "pairs": (edge_a, edge_b), "one": one, "two": two, "both": both}


def scan(actual, rival, spent=()):
    """Try all labelled partitions. Use candidates() for a supplied large shape."""
    assert actual.common == rival.common and set(spent) <= set(actual.common)
    count, witnesses = Counter(), {}
    for shape in labelled_shapes(actual.common, spent):
        count["labelled_partitions"] += 1
        for witness in candidates(actual, rival, shape, spent):
            count[witness["kind"]] += 1
            witnesses.setdefault(witness["kind"], {"cells": shape.cells, "zero_only": sorted(shape.zero_only), **witness})
    return {"counts": count, "first_witnesses": witnesses}
