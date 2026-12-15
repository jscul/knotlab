"""Exact coefficient and finite-menu checks for the own-turn bound."""
from fractions import Fraction


q = Fraction(24, 455)
opening = Fraction(43, 20)
theta = q * opening
guard = Fraction(7, 4) + theta
initial = 4 * theta


def exterior_upper(outsiders):
    return outsiders / (outsiders + Fraction(14, 5))


def one_step_upper(outsiders):
    outside_pairs = outsiders * (outsiders - 1)
    return (16 * outsiders + outside_pairs * exterior_upper(outsiders + 4)) / (
        (outsiders + 8) * (outsiders + 7)
    )


def additional_cost(size, balance):
    gap = guard * one_step_upper(size - 4) - balance
    return Fraction(3, 2 * size - 5) * max(0, gap)


balances = []
balance = initial
unlisted_upper = 3 * (guard - initial) / 75
for exposure in range(1, 6):
    gain, size = max((additional_cost(size, balance), size) for size in range(4, 40, 2))
    assert gain > unlisted_upper
    balance += gain
    balances.append(balance)
    print(exposure, size, balance)
assert balances[-1] == Fraction(7133788957, 7272886500)
assert balance < Fraction(981, 1000)
assert (2 + theta) / opening < Fraction(984, 1000)
assert 18 * theta > 2

retention = Fraction(1)
successive = []
for group_size in (6, 5, 4, 3):
    retention *= Fraction(2 * group_size, 10 + 2 * group_size)
    successive.append(retention)
assert sum(successive) == Fraction(65, 66)
assert 18 * successive[2] / 16 == Fraction(3, 22)

saving = Fraction(3, 5) * (initial - theta) + 9 * initial * (1 - sum(successive) ** 46)
required = Fraction(3, 2) * (guard - initial)
assert saving > Fraction(226, 100) > Fraction(212, 100) > required
print("All five exact prices and the uniform large-size margin verified.")


def guard_two_steps(z):
    return (16 * z + z * (z - 1) * one_step_upper(z + 4)) / ((z + 8) * (z + 7))


def triple_double_lower(size, steps):
    if steps == 0:
        return Fraction(3, 5 * (size - 2))
    outside_pairs = (size - 3) * (size - 4)
    return (6 + outside_pairs * triple_double_lower(size + 4, steps - 1)) / (
        size * (size - 1)
    )


def paired_increment(c, live):
    own_double = 6 * (guard * guard_two_steps(c - 4) - live)
    single_saving = 4 * (c - 4) * (live - theta) * triple_double_lower(c + 4, 2)
    return max(Fraction(0), own_double - single_saving) / (4 * c - 10)


live = initial
for exposure in range(1, 9):
    gain, size = max((paired_increment(c, live), c) for c in range(4, 80, 2))
    assert gain > 3 * (guard - initial) / 155
    live += gain
    print("paired", exposure, size, live)
assert live == Fraction(12944400276658784763603107659907931871, 12983651907708034966500653288378906250)
assert live < Fraction(997, 1000)
assert live + paired_increment(18, live) > 1
