"""Check retained-name prices by group and mark multiplicities."""

from collections import Counter
from fractions import Fraction as Q
from functools import cache
from itertools import combinations_with_replacement
from math import comb, prod


def marked_subsets(size, marked, take):
    for spent in range(max(0, take - size + marked), min(marked, take) + 1):
        yield spent, comb(marked, spent) * comb(size - marked, take - spent)


@cache
def after_service(size, marked, remaining_services):
    counts = Counter()
    for spent, ways in marked_subsets(size, marked, 2):
        weight = Q(ways, comb(size, 2))
        if remaining_services > 1:
            for final_count, probability in after_service(size + 4, marked - spent, remaining_services - 1).items():
                counts[final_count] += weight * probability
        else:
            counts[marked - spent] += weight
    return counts


@cache
def row(marks):
    sizes = (2, 6, 6)
    total = sum(marks)
    histogram = Counter()
    for left, right in combinations_with_replacement(range(3), 2):
        left_count = 2 if left == right else 1
        for x, left_ways in marked_subsets(sizes[left], marks[left], left_count):
            right_choices = [(0, 1)] if left == right else marked_subsets(sizes[right], marks[right], 1)
            for y, right_ways in right_choices:
                if left == right:
                    daughters = [(18, total - x)]
                elif left:
                    daughters = [(16, total - marks[0] - x - y)]
                else:
                    untouched = marks[3 - right]
                    daughters = [(6, untouched), (12, total - untouched - x - y)]
                for size, remaining in daughters:
                    services = 2 if size in (6, 12, 16) else 1
                    for final_count, probability in after_service(size, remaining, services).items():
                        histogram[final_count] += left_ways * right_ways * probability
    assert sum(histogram.values()) == 115
    return histogram


def cost(minimum):
    values = [Q(0)] * 15
    prospects = [Q(0)] * 15
    for total in range(minimum, 15):
        rows = []
        options = [values[total - 1]]
        options += [values[i] + values[total - i] for i in range(1, total)]
        for old_pair in range(3):
            for old_first in range(7):
                old_second = total - old_pair - old_first
                if 0 <= old_second <= 6:
                    weights = row((old_pair, old_first, old_second))
                    assert weights[total] < 91
                    rows.append(weights)
                    other = sum(weights[i] * values[i] for i in range(total))
                    options.append((36 + other) / (91 - weights[total]))
        values[total] = max(options)
        prospects[total] = max(
            (36 + sum(weight * values[m] for m, weight in counts.items())) / 91
            for counts in rows
        )
        assert prospects[total] <= values[total]
    return 5 * max([prospects[14] / 13] + [prospects[i] / i for i in range(minimum, 15)])


if __name__ == "__main__":
    climb = prod(Q(comb(s - 2, 2), comb(s, 2)) for s in range(16, 42, 4))
    assert climb == Q(487782581, 1577041920)
    assert cost(13) == cost(14) == Q(180, 1183)
    assert cost(1) == Q(32400, 5503) and cost(2) == Q(11991375, 6923857)
    assert cost(1) * climb * Q(35, 66) < Q(97, 100)
    assert cost(2) * climb * Q(120, 66) < Q(49, 50) < cost(1) * climb * Q(120, 66)
    for g, first in ((1, 35), (1, 120), (2, 120), (13, 120)):
        price = cost(g) * climb * Q(first, 66)
        print(g, first, price, float(price))
