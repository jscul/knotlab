"""Exact arithmetic for the return and division estimates. Run with python3 -IB."""

from fractions import Fraction
from itertools import product
from math import prod


def quadratic(size):
    return Fraction(size * (size + 4), 4)


def reservations():
    """Rank the exterior reservations in reverse order of their dependencies."""
    bad = Fraction(14 * 18, 22)
    ten = Fraction(10, 18) * (39 * bad + 6 * 14) / 45
    six = Fraction(6, 14) * ten
    pair = Fraction(2, 10) * six
    other_sixteen = Fraction(16 * 20, 24)
    twelve = Fraction(12, 20) * other_sixteen
    twenty = Fraction(20 * 24, 28)
    copy_sixteen = Fraction(16, 24) * twenty
    eighteen = Fraction(18 * 22, 26)
    numerator = 36 * (pair + copy_sixteen) + 24 * (six + twelve) + 31 * eighteen
    rate = 36 / (91 * 22 - numerator)
    assert (36 + rate * numerator) / 91 == 22 * rate
    assert pair == Fraction(278, 495)
    return rate, pair


def opening():
    rate, pair = reservations()
    through_three = Fraction(45, 120) * Fraction(91, 190) * Fraction(153, 276)
    through_four = prod(Fraction(size, size + 16) for size in (2, 6, 10, 14))
    pair_budget = Fraction(2, 3) * quadratic(18) * through_four + quadratic(2) / 3
    budget = quadratic(22) * through_three + pair_budget
    direct = rate * (pair + 20 * through_three)
    return rate, budget, direct, through_three


def division_checks():
    high = (6, 6, 2, 28)
    credit = quadratic(sum(high)) - sum(map(quadratic, high))
    new_budget = quadratic(6) * 2 + quadratic(2) + quadratic(28 - 6)
    assert (credit, new_budget) == (226, 176)
    assert credit >= new_budget + (38 - 4)

    alternatives = (6, 12)
    credit = quadratic(sum(alternatives)) - sum(map(quadratic, alternatives))
    refined = quadratic(6) + Fraction(15, 66) * quadratic(16 - 6)
    assert credit == 36 and refined == Fraction(505, 22)
    assert credit >= refined + (14 - 4)
    narrow_credit = quadratic(18) - quadratic(2) - quadratic(16)
    narrow_budget = quadratic(2) + quadratic(16 - 6)
    assert (narrow_credit, narrow_budget) == (16, 38)
    assert narrow_credit < 10 + narrow_budget


def main():
    rate, budget, direct, through_three = opening()
    plain = direct + rate * budget
    tilted = direct + Fraction(5, 4) * rate * budget
    inner_extra = max(a * (b + c) for a, b, c in product(range(4), range(6), range(7))
                      if a + b + c == 8)
    assert inner_extra == 15
    extra = max(Fraction(33, 91), Fraction(inner_extra, 39)) / 4
    assert extra == Fraction(5, 52)
    combined = plain + extra * (2 + 20 * through_three + budget) / 10
    assert plain == Fraction(68595184875, 88061890688)
    assert tilted == Fraction(333327382563, 352247562752)
    assert combined < 1
    division_checks()
    for label, value in (("name price", rate), ("opening division credits", budget),
                         ("direct X", direct), ("renewal bound", plain),
                         ("weighted renewal", tilted), ("four terminal observations", combined)):
        print(f"{label}: {value} ({float(value):.10f})")


if __name__ == "__main__":
    main()
