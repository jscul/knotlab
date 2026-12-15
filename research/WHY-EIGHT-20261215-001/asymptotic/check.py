"""Finite arithmetic checks for the sibling proof. Run with python3 -B check.py."""

from fractions import Fraction
from itertools import combinations, combinations_with_replacement
from math import comb


SIZES = (1, 3, 4, 5, 6)


def literal_payment(groups, first, second):
    """Spend a named pair and return the continuing groups and detached sizes."""
    continuing = [6]
    detached = []
    for index, count in enumerate(groups):
        paid = (first == index) + (second == index)
        remaining = count - paid
        if paid and remaining == 2:
            detached.append(2)
        elif remaining:
            continuing.append(remaining)
    return continuing, detached


def within_part_mean(groups):
    """The six-coordinate drift (including the whole two) divided by part size."""
    counts = [groups.count(r) for r in range(7)]
    _, singles, pairs, triples, fours, fives, sixes = counts
    linear = [0, -2 * singles, -2 * pairs, -6 * triples + 8 * fours,
              -8 * fours + 10 * fives, -10 * fives + 12 * sixes,
              singles + 2 * pairs + 3 * triples + 4 * fours + 5 * fives - 6 * sixes]
    total = sum(groups)
    correction = [Fraction(0) for _ in counts]
    for size in (3, 4, 5, 6):
        rate = Fraction(size * (size - 1) * counts[size], total - 1)
        for remaining, coefficient in ((size, 1), (size - 1, -2), (size - 2, 1)):
            if remaining in SIZES:
                correction[remaining] += coefficient * rate
    return [(value + extra) / total for value, extra in zip(linear, correction)]


def check_drift(maximum_groups=5):
    states = [(2,)]
    for number in range(1, maximum_groups + 1):
        states.extend(groups for groups in combinations_with_replacement(SIZES, number)
                      if 6 in groups)
    payments = 0
    wrong_double_fours = 0
    missing_singletons = 0
    smallest_gain = 4
    for groups in states:
        members = [index for index, size in enumerate(groups) for _ in range(size)]
        initial_stock = sum(max(0, size - 2) for size in groups)
        expected = within_part_mean(groups)
        numerator = [0] * 7
        for first, second in combinations(members, 2):
            following, detached = literal_payment(groups, first, second)
            payments += 1
            assert sum(following) + sum(detached) == sum(groups) + 4
            smallest_gain = min(smallest_gain,
                                sum(max(0, size - 2) for size in following) - initial_stock)
            if first == second and groups[first] == 4:
                assert detached == [2] and 2 not in following
                wrong_double_fours += 1
            if first == second and groups[first] == 3:
                assert following.count(1) == groups.count(1) + 1
                missing_singletons += 1
            for size in range(1, 7):
                numerator[size] += following.count(size) - groups.count(size)
        denominator = comb(len(members), 2)
        assert [Fraction(value, denominator) for value in numerator] == expected
    assert smallest_gain >= 2
    if maximum_groups >= 2:
        assert wrong_double_fours > 0 and missing_singletons > 0
    return len(states), payments, smallest_gain, wrong_double_fours, missing_singletons


def check_measurement():
    groups = (3, 4, 6, 3, 5, 1)
    collections = ('a', 'a', 'b', None, None, None)
    members = [index for index, size in enumerate(groups) for _ in range(size)]
    totals = [0, 0]
    for first, second in combinations(members, 2):
        touched = {collections[first], collections[second]} - {None}
        # Both registers put the new issue together with the collections it touches.
        # The conservative one starts a fresh collection on a same-group double.
        for index, conservative in enumerate((True, False)):
            live = set()
            double = first == second and conservative
            for group, count in enumerate(groups):
                owner = collections[group]
                if owner is None:
                    continue
                paid = (first == group) + (second == group)
                remaining = count - paid
                if (double and paid) or (paid and remaining == 2) or not remaining:
                    continue
                live.add('merged' if owner in touched and not double else owner)
            live.add('fresh' if double or not touched else 'merged')
            totals[index] += len(live) - 2
    assert totals == [3, -6]
    return comb(len(members), 2), totals


def check_constants():
    def polynomial(x):
        return (((x + 30) * x + 272) * x + 288) * x - 5760

    def weights(x):
        prior = Fraction(0)
        values = {}
        for size in (3, 4, 5):
            prior = size * (1 + 2 * prior) / (x + 2 * size)
            values[size] = prior
        return values

    lo, hi = Fraction('3.49528'), Fraction('3.49530')
    assert polynomial(lo) < 0 < polynomial(hi)
    lower, upper = weights(hi), weights(lo)
    qlow = lower[4] + lower[5] - upper[3] - 1
    qhigh = upper[4] + upper[5] - lower[3] - 1
    assert Fraction('0.04316') < qlow < qhigh < Fraction('0.04319')
    alpha_lo, alpha_hi = lo / 4, hi / 4
    theta_hi = alpha_hi / (2 + alpha_hi)
    cubic_gap_exponent_upper = 3 * (1 - 2 * alpha_lo) + alpha_hi * (1 + theta_hi)
    assert cubic_gap_exponent_upper < -1
    return float(qlow), float(qhigh), float(cubic_gap_exponent_upper)


if __name__ == '__main__':
    states, payments, gain, double_fours, double_threes = check_drift(6)
    print(f'{states - 1} ordinary group multisets, {payments - 1} payments, plus the whole pair')
    print(f'Minimum stock gain {gain}, double-four releases {double_fours}, double-three singletons {double_threes}')
    register_pairs, changes = check_measurement()
    print(f'{register_pairs} register payments, summed changes {changes}')
    qlow, qhigh, exponent_upper = check_constants()
    print(f'Weight difference in ({qlow:.8f}, {qhigh:.8f}), cubic-gap error exponent < {exponent_upper:.6f}')
