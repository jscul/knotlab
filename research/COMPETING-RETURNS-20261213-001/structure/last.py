"""Rigorous upper prices for all direct payments in the switched twelve."""
import argparse
from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import combinations_with_replacement


SIZES = (1, 3, 4, 5, 6)
UNIT = 10**9
SUPPLIER = {
    8: (1, 1, 1, Fraction(3, 7), Fraction(1, 3), Fraction(5, 27), Fraction(1, 7)),
    24: (1, 1, 1, Fraction(1, 5), Fraction(1, 7), Fraction(5, 119), Fraction(1, 35)),
}


def ceiling(numerator, denominator):
    return (numerator + denominator - 1) // denominator


def shorten(size):
    return (size - 1,) if size >= 4 else ()


@cache
def split_rates(groups, cap):
    """Integer numerators for pairs internal to the lists or involving an outsider."""
    internal, outside = Counter(), Counter()

    def keep(sizes):
        # Always retain an unspent free singleton, then retain the largest lists.
        priority = sorted(sizes, key=lambda size: (size == 1, size), reverse=True)
        return tuple(sorted(priority[:cap]))

    for i, first in enumerate(groups):
        rest = groups[:i] + groups[i + 1:]
        outside[keep(rest + shorten(first) + (6,))] += 2 * first
        if first > 1:
            internal[keep(rest)] += first * (first - 1)
        for j in range(i + 1, len(groups)):
            second = groups[j]
            rest = groups[:i] + groups[i + 1:j] + groups[j + 1:]
            internal[keep(rest + shorten(first) + shorten(second) + (6,))] += 2 * first * second
    size = sum(groups)
    assert sum(internal.values()) == size * (size - 1)
    assert sum(outside.values()) == 2 * size
    return internal, outside


@cache
def states_for(cap):
    groups = (s for count in range(1, cap + 1)
              for s in combinations_with_replacement(SIZES, count) if s.count(1) <= 1)
    return ((), *groups)


def tilted_extinction(cap, iterations, rate, least_mass):
    """Upper probabilities, allowing every history that survives the hit limit."""
    states = states_for(cap)
    index = {s: i for i, s in enumerate(states)}
    table = []
    for groups in states[1:]:
        size = sum(groups)
        mass = max(least_mass, size)
        stop = Fraction((rate - 4) * mass, mass + 4)
        internal, outside = split_rates(groups, cap)
        least_outside = size % 2
        at_least = internal.copy()
        at_least.update({s: least_outside * w for s, w in outside.items()})
        endpoints = ((at_least, size + least_outside - 1), (outside, 1))
        rows = []
        for events, divisor in endpoints:
            weights = [(index[s], w * stop.denominator) for s, w in events.items() if w]
            total = sum(w for _, w in weights) + divisor * stop.numerator
            rows.append((weights, total))
        table.append(rows)

    values = [UNIT] * len(states)
    for _ in range(iterations):
        previous = values
        values = [UNIT]
        for rows in table:
            candidates = (ceiling(sum(w * previous[i] for i, w in weights), total)
                          for weights, total in rows)
            values.append(max(candidates))
    return dict(zip(states, values))


def price(cap, iterations, rate, depth):
    suppliers = SUPPLIER[rate]
    slope = (1 - suppliers[6]) / 4
    intercept = 1 + 2 * slope
    assert all(v <= intercept - slope * r for r, v in enumerate(suppliers))
    coefficient = intercept / 4 - slope + suppliers[6] / (rate - 4)
    states = states_for(cap)

    def after_last_double(mass):
        remaining = (coefficient * mass - intercept) * UNIT
        return ceiling(remaining.numerator, remaining.denominator)

    mass = 12 + 4 * depth
    tail = tilted_extinction(cap, iterations, rate, mass)
    factor = coefficient * mass
    following = {s: ceiling(factor.numerator * tail[s], factor.denominator) for s in states}
    following[()] = after_last_double(mass)
    for count in reversed(range(depth)):
        mass = 12 + 4 * count
        current = {(): after_last_double(mass)}
        for groups in states[1:]:
            size = sum(groups)
            if size > mass:
                continue
            internal, outside = split_rates(groups, cap)
            # The initial group of five and the six each retain at least three
            # original names through the first draw. The two menus are complete
            # at counts 0 and 1 by the supplier rank bound.
            possibilities = (mass - size,) if count <= 1 else (size % 2, mass - size)
            best = 0
            for external in possibilities:
                divisor = size + external - 1
                hit = size * (size - 1 + 2 * external)
                num = (mass * divisor - hit) * following[groups]
                num += sum(w * following[s] for s, w in internal.items() if w)
                if external:
                    num += external * sum(w * following[s] for s, w in outside.items() if w)
                best = max(best, ceiling(num, (mass + rate) * divisor))
            current[groups] = best
        following = current
    return Fraction(following[(1, 5, 6)], UNIT)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cap", type=int, default=6, choices=range(3, 8))
    parser.add_argument("--iterations", type=int, default=240)
    parser.add_argument("--depth", type=int, default=16)
    args = parser.parse_args()
    assert args.iterations >= 0 and args.depth >= 0
    slow, fast = (price(args.cap, args.iterations, rate, args.depth) for rate in (8, 24))
    bound = (11 * slow + 12 * fast) / 23
    print(f"rate 8 = {slow}\nrate 24 = {fast}\ntwelve = {bound} ({float(bound):.12f})")
    if (args.cap, args.iterations, args.depth) == (6, 240, 16):
        assert bound < Fraction(384, 10000)
