"""Upper prices for a later marked 35 with a retained part of a separation roster."""

from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import combinations
from math import comb


@cache
def surviving(size, old):
    """Free service in a single complete menu, counted by distinct physical pairs."""
    return tuple(
        (old - spent, Fraction(comb(old, spent) * comb(size - old, 2 - spent), comb(size, 2)))
        for spent in range(3)
        if spent <= old and 2 - spent <= size - old
    )


@cache
def continuations(old_pair, old_a, old_b):
    """Future counts after the forced services, summed over all 91 possible payments."""
    roster = [
        (group, index < old)
        for group, size, old in [(0, 2, old_pair), (1, 6, old_a), (2, 6, old_b)]
        for index in range(size)
    ]
    n = old_pair + old_a + old_b
    weight = Counter()

    def charge(size, old):
        for k, p in surviving(size, old):
            if size in (6, 12, 16):
                for j, q in surviving(size + 4, k):
                    weight[j] += p * q
            else:
                weight[k] += p

    for (left, x), (right, y) in combinations(roster, 2):
        if left == right:
            charge(18, n - x - y)
        elif left and right:
            charge(16, n - old_pair - x - y)
        else:
            other_six = old_b if right == 1 else old_a
            charge(6, other_six)
            charge(12, n - other_six - x - y)
    assert sum(weight.values()) == 115  # 91 services, 24 with two charged parts
    return weight


def price(minimum):
    bound = [Fraction(0)] * 15
    prospect = [Fraction(0)] * 15
    for n in range(minimum, 15):
        options = [bound[n - 1]]
        options.extend(bound[i] + bound[n - i] for i in range(1, n))
        rows = []
        for old_pair in range(3):
            for old_a in range(7):
                old_b = n - old_pair - old_a
                if not 0 <= old_b <= 6:
                    continue
                weight = continuations(old_pair, old_a, old_b)
                rows.append(weight)
                lower = sum(v * bound[k] for k, v in weight.items() if k < n)
                assert weight[n] < 91
                options.append((36 + lower) / (91 - weight[n]))
        bound[n] = max(options)
        prospect[n] = max(
            (36 + sum(v * bound[k] for k, v in row.items())) / 91 for row in rows
        )
    slope = max([prospect[14] / 13] + [prospect[n] / n for n in range(minimum, 15)])
    return 5 * slope


if __name__ == "__main__":
    entry = Fraction(1)
    for size in range(16, 42, 4):
        entry *= Fraction(comb(size - 2, 2), comb(size, 2))
    for g in range(1, 15):
        cost = price(g)
        print(g, cost, "same groups at 42", float(cost * entry * Fraction(35, 66)),
              "any first pair at 42", float(cost * entry * Fraction(120, 66)))
    assert price(2) * entry * Fraction(120, 66) < Fraction(49, 50)
    assert price(1) * entry * Fraction(120, 66) > 1
    assert price(1) * entry * Fraction(35, 66) < Fraction(97, 100)
    assert price(13) == price(14) == Fraction(180, 1183)
