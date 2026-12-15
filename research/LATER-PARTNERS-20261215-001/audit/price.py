"""Independent integer-grid check of the seven-test price polynomial."""

from fractions import Fraction
from itertools import combinations, combinations_with_replacement, product
from math import comb, prod
import sys


SIZES = (3, 4, 5, 6, 1)
MONOMIALS = tuple(
    indices
    for degree in range(3)
    for indices in combinations_with_replacement(range(5), degree)
)
PRICE = tuple(
    Fraction(numerator, 100000)
    for numerator in (
        1592976, 1449013, 2413984, 3199064, 3904433, 624576,
        509957, 1786495, 2451688, 3068578, 543735,
        1570205, 4316467, 5406726, 959158, 2968798, 7440441,
        1320865, 4662946, 1656301, 147223,
    )
)
BINOMIAL_POLYNOMIAL = (
    (1,),
    (0, 1),
    (0, -Fraction(1, 2), Fraction(1, 2)),
    (0, Fraction(1, 3), -Fraction(1, 2), Fraction(1, 6)),
)


def points_through_degree(degree):
    for total in range(degree + 1):
        for indices in combinations_with_replacement(range(5), total):
            yield tuple(indices.count(i) for i in range(5))


def allowance(counts):
    return sum(
        coefficient * prod(counts[i] for i in indices)
        for coefficient, indices in zip(PRICE, MONOMIALS, strict=True)
    )


def provisional(sizes, group_one, group_two):
    """Remove the two occupied slots, starting from a physical group roster."""
    updated = list(sizes)
    if group_one == group_two:
        spent_group = updated.pop(group_one)
        updated.extend([1] * (spent_group - 2))
    else:
        for group in sorted((group_one, group_two), reverse=True):
            remainder = updated.pop(group) - 1
            if remainder >= 3:
                updated.append(remainder)
    updated.append(6)
    return tuple(updated.count(size) for size in SIZES)


def drift_residual(counts):
    sizes = tuple(
        size for size, count in zip(SIZES, counts, strict=True) for _ in range(count)
    )
    slots = [group for group, size in enumerate(sizes) for _ in range(size)]
    current = allowance(counts)
    change_total = sum(
        allowance(provisional(sizes, one, two)) - current
        for one, two in combinations(slots, 2)
    )
    size = 3 + len(slots)
    bill = (size + 4) * (1 + Fraction(51, 280) * (size - 2))
    return (8 * size - 20) * current - 2 * change_total - 6 * (size - 2) * bill


def monomial_coefficients(grid):
    """Convert a polynomial of total degree at most three from its value grid."""
    monomials = {point: Fraction(0) for point in grid}
    for orders in grid:
        below_orders = product(*(range(order + 1) for order in orders))
        difference = sum(
            (-1) ** (sum(orders) - sum(point))
            * prod(comb(order, value) for order, value in zip(orders, point, strict=True))
            * grid[point]
            for point in below_orders
        )
        exponent_choices = product(*(range(order + 1) for order in orders))
        for exponents in exponent_choices:
            monomials[exponents] += difference * prod(
                BINOMIAL_POLYNOMIAL[order][exponent]
                for order, exponent in zip(orders, exponents, strict=True)
            )
    return monomials


def increase_tests():
    # Draw a representative pair of physical holders for each kind of update.
    cross_updates = tuple((a, b) for a, b in combinations_with_replacement(SIZES, 2))
    double_updates = tuple((a,) for a in SIZES if a >= 3)
    intercepts = []
    slopes = []
    for paid_groups in cross_updates + double_updates:
        values = []
        for extra in points_through_degree(1):
            sizes = paid_groups + tuple(
                size for size, count in zip(SIZES, extra, strict=True) for _ in range(count)
            )
            after = provisional(sizes, 0, len(paid_groups) - 1)
            before = tuple(sizes.count(size) for size in SIZES)
            values.append(allowance(after) - allowance(before))
        intercepts.append(values[0])
        slopes.extend(value - values[0] for value in values[1:])
    assert min(intercepts) >= 0 and min(slopes) >= 0
    return len(intercepts), min(intercepts), min(slopes)


def main():
    if "--pilot" in sys.argv[1:]:
        pilot = ((0, 0, 0, 0, 0), (0, 0, 1, 1, 0))
        print("pilot drift values", [drift_residual(point) for point in pilot])
        return
    assert min(PRICE) > 0
    grid = {point: drift_residual(point) for point in points_through_degree(3)}
    coefficients = monomial_coefficients(grid)
    assert len(coefficients) == 56 and min(coefficients.values()) > 0
    # One grid point beyond the input degree checks the recovered formula.
    outside = (1, 2, 0, 1, 0)
    recovered = sum(
        coefficient * prod(x**e for x, e in zip(outside, exponents, strict=True))
        for exponents, coefficient in coefficients.items()
    )
    assert recovered == drift_residual(outside)
    updates, intercept, slope = increase_tests()
    assert (Fraction(9, 25) + Fraction(6, 7) * Fraction(43, 100)) / 4 == Fraction(51, 280)
    start = allowance((0, 0, 1, 4, 0))
    detours = 7 * start / 55062
    assert start == Fraction(12774747, 10000) and detours == Fraction(4258249, 26220000)
    print("monomials", len(coefficients), "smallest coefficient", min(coefficients.values()))
    print("update types", updates, "smallest intercept", intercept, "smallest slope", slope)
    print("opening allowance", start, "total detour upper", detours)


if __name__ == "__main__":
    main()
