"""Independent rational checks of the first-use phase and local prices."""

from fractions import Fraction
from functools import cache
from math import comb


def log_series(value):
    assert 1 <= value <= Fraction(3, 2)
    x = value - 1
    lower = sum((-1) ** (power + 1) * x**power / power for power in range(1, 21))
    return lower, lower + x**21 / 21


@cache
def balance_rebate(weight):
    ratio = max(1, Fraction(100, weight))
    multiple = 0
    while ratio > Fraction(3, 2):
        ratio *= Fraction(2, 3)
        multiple += 1
    base = log_series(Fraction(3, 2))
    reduced = log_series(Fraction(ratio))
    return tuple(Fraction(13, 100) * (multiple * b + z) + Fraction(max(0, 140 - weight), 8000)
                 for b, z in zip(base, reduced))


def clearance(rate):
    value = [Fraction(1)]
    for n in range(1, 5):
        single = 2 * n * value[n - 1] / (rate + 2 * n)
        double = n * value[n - 2] / (rate + n) if n >= 2 else 0
        value.append(max(single, double))
    return value


def private_service(values, family):
    return [sum(comb(r, j) * comb(family - r, 2 - j) * values[r - j]
                for j in range(min(2, r) + 1)) / comb(family + 8, 2)
            for r in range(len(values))]


def companion_fee(start, limit, fee):
    base = 6 * (start - fee) / 10
    return base + 9 * start * (1 - Fraction(65, 66) ** limit)


@cache
def guard_outside(outsiders, steps):
    if not steps:
        return Fraction(outsiders) / (outsiders + Fraction(14, 5))
    later = comb(outsiders, 2) * guard_outside(outsiders + 4, steps - 1)
    return (8 * outsiders + later) / comb(outsiders + 8, 2)


@cache
def triple_double(size, steps):
    if not steps:
        return Fraction(3, 5 * (size - 2))
    later = comb(size - 3, 2) * triple_double(size + 4, steps - 1)
    return (3 + later) / comb(size, 2)


def grouped_gain(size, balance, opening, bill):
    singles = 4 * (size - 4)
    expense = 6 * (bill * guard_outside(size - 4, 2) - balance)
    rebate = singles * (balance - opening) * triple_double(size + 4, 2)
    return max(Fraction(0), expense - rebate) / (6 + singles)


def main():
    q = Fraction(24, 455)
    ordinary_child = Fraction(599, 5460)
    assert Fraction(3, 4) + 2 * ordinary_child + 2 * q / 4 == Fraction(5437, 5460)
    assert 2 * ordinary_child + q / 4 == Fraction(127, 546) < Fraction(1, 4)

    possible = Fraction(5, 16) * Fraction(45, 153) * Fraction(3, 4)
    assert possible == Fraction(75, 1088)
    c, j = Fraction(206, 100), Fraction(436, 100)
    theta = q * j
    assert 4 * theta < c and 2 * c + theta < Fraction(4351, 1000)
    total_g = (c + theta) / 4 + possible * 2 * (c + theta) + Fraction(3, 32)
    assert total_g < Fraction(984, 1000)
    assert Fraction(164, 100) + balance_rebate(5)[1] < Fraction(2047, 1000)

    for r, senior_fee in zip((3, 4, 5), (1103, 1562, 482)):
        limits = []
        for weight in range(r - 2, 144):
            others = weight - r + 2
            g_min = Fraction(3 * weight, 2)
            cross_rate = max(0, g_min * (g_min - 6), 3 * r * others)
            before_lower, _ = balance_rebate(weight)
            after_double_upper = balance_rebate(weight - min(others, 4))[1]
            after_cross_upper = balance_rebate(weight + 2)[1]
            cost = (Fraction(15 * others, 2) * (after_double_upper - before_lower)
                    - cross_rate * (before_lower - after_cross_upper))
            limits.append((Fraction(senior_fee, 1000) + cost / (r * (r - 1)) - before_lower, weight))
        worst, weight = max(limits)
        assert worst < Fraction(164, 100)
        print(f"phase {r} worst at W={weight}, bound {float(worst):.9f}")

    for rate, expected in ((Fraction(8), Fraction(353, 103488)),
                           (Fraction(88, 9), Fraction(1529555, 553172928))):
        values = clearance(rate)
        values = private_service(private_service(values, 14), 10)
        total = Fraction(5, 16) * values[4] * Fraction(3, 4)
        assert total == expected

    theta = q * Fraction(43, 20)
    balance = 4 * theta
    h = Fraction(7, 4) + theta
    for count, expected in enumerate((216083, 33206603, 188224931, 508481023, 7133788957)):
        gain, size = max((Fraction(3, 2 * size - 5) * (h * guard_outside(size - 4, 1) - balance), size)
                         for size in range(4, 40, 2))
        assert gain > Fraction(3, 75) * (h - 4 * theta)
        balance += gain
        assert balance.numerator == expected
        print(f"own-small use {count + 1} at {size}, balance {balance}")

    balance = 4 * theta
    for count, expected_size in enumerate((8, 10, 12, 12, 14, 14, 16, 16), 1):
        gain, size = max((grouped_gain(size, balance, theta, h), size) for size in range(4, 80, 2))
        assert size == expected_size
        assert gain > Fraction(3, 155) * (h - 4 * theta)
        balance += gain
        print(f"grouped own-small use {count} at {size}, balance {float(balance):.9f}")
    assert balance == Fraction(12944400276658784763603107659907931871, 12983651907708034966500653288378906250)
    assert balance < Fraction(997, 1000)
    ninth = balance + grouped_gain(18, balance, theta, h)
    assert ninth > 1
    print(f"ninth at 18, balance {float(ninth):.9f}")

    a = companion_fee(4 * theta, 46, theta)
    expense = Fraction(3, 2) * (h - 4 * theta)
    assert a > Fraction(226, 100) > Fraction(212, 100) > expense
    assert companion_fee(Fraction(1), 46, theta) < 10
    # For c >= 50(D+4), (c+4+D) / (c-4) < 103/100 with D >= 6.
    assert expense * Fraction(103, 100) < a
    print(f"guard budget {total_g}")


if __name__ == "__main__":
    main()
