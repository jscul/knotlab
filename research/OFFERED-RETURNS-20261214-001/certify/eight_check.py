"""Literal two-orientation checks of the eight-name launch and its bound.

Only old names are used in the tested services. Each untouched fresh six is
therefore represented by its parity bit, with the full mixed section understood.
"""

from fractions import Fraction as F
from itertools import product


def update(relation, paid, receipt):
    """Require both old orientations at a common surviving assignment."""
    labels, words = relation
    survivors = tuple(name for name in labels if name not in paid)
    kept = set()
    for rest in product(range(2), repeat=len(survivors)):
        assignment = dict(zip(survivors, rest))
        for parity in (0, 1):
            valid = True
            for first in (0, 1):
                assignment[paid[0]] = first
                assignment[paid[1]] = 1 ^ parity ^ first
                if tuple(assignment[name] for name in labels) not in words:
                    valid = False
                    break
            if valid:
                kept.add(rest + (parity,))
    return survivors + (receipt,), kept


def values(relation, name, exterior=None):
    labels, words = relation
    constraints = [(labels.index(key), val) for key, val in (exterior or {}).items()]
    return {
        word[labels.index(name)]
        for word in words
        if all(word[i] == val for i, val in constraints)
    }


def check_eight(q):
    labels = ("r1", "r2", "r3", "c1", "c2", "c3", "c4", "t")
    root = labels, {
        w
        for w in product(range(2), repeat=8)
        if 0 < sum(w[:3]) < 3 and 0 < sum(w[3:7]) < 4 and sum(w) % 2 == q
    }
    assert len(root[1]) == 84
    actual = update(root, ("r1", "c1"), "D")
    assert actual[0] == ("r2", "r3", "c2", "c3", "c4", "t", "D")
    assert actual[1] == {
        w
        for w in product(range(2), repeat=7)
        if w[0] != w[1] and 0 < sum(w[2:5]) < 3 and sum(w[2:]) % 2 == q
    }
    triple = {"c2", "c3", "c4"}
    for remaining in sorted(triple):
        other = tuple(sorted(triple - {remaining}))
        for start in (root, actual):
            after_cross = update(start, (remaining, "t"), "S")
            redemption = update(after_cross, other, "B")
            assert values(redemption, "B") == {0}
        actual_double = update(actual, other, "Q")
        omitted_double = update(root, other, "Q")
        assert values(actual_double, "Q") == {0}
        assert values(omitted_double, "Q") == {0, 1}
        exterior = {"c1": 1, remaining: 0, "t": 0, "r1": q, "r2": 0, "r3": 1}
        assert values(omitted_double, "Q", exterior) == {1}
        for after_double in (actual_double, omitted_double):
            after_cross = update(after_double, (remaining, "t"), "S")
            assert values(after_cross, "Q") == {0}


def check_fourteen():
    counts = [0, 0]
    for word in product(range(2), repeat=14):
        if sum(word) % 2:
            continue
        a, b = sum(word[2:8]), sum(word[8:])
        if 0 < a < 6 and 0 < b < 6 and not (a % 2 and b % 2):
            counts[0] += 1
        if 0 < sum(word[:3]) < 3 and 0 < sum(word[3:8]) < 5 and 0 < b < 6:
            counts[1] += 1
    assert counts == [5640, 5580]


def check_bill():
    first = 6 * (60 + 31 * F(9, 13))
    second = 15 * (6 * F(9, 13) + 40 * F(3, 7) + 15)
    third = 24 * (33 + 3 * F(9, 13) + 55 * F(3, 7))
    upper = (first + second + third) / (99 * 45 * 91)
    assert upper == F(24679, 4099095)
    assert (1 + 497 // 3) * upper < 1 < (1 + 498 // 3) * upper
    return upper


if __name__ == "__main__":
    check_eight(0)
    check_eight(1)
    check_fourteen()
    print("Both parities, every triple slot, two fourteen-name tables and bound", check_bill())
