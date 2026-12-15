"""Exact verification of the phase and attached-stock bound."""

from fractions import Fraction as F
from functools import cache
from sys import argv


q = F(24, 455)
opening_price = F(43, 20)
theta = q * opening_price
guard_price = F(7, 4) + theta
base = F(23, 50)
slope = F(15, 2)
points = {
    3: (F(9567, 10000), F(8606, 10000)),
    4: (F(9912, 10000), F(9427, 10000)),
    5: (F(9889, 10000), F(8761, 10000)),
}


@cache
def balance(phase, stock):
    initial, at_eight = points[phase]
    if stock <= 8:
        return (initial * (8 - stock) + at_eight * (stock - 1)) / 7
    if stock < 24:
        at_twenty_four = base + slope / 24
        return (at_eight * (24 - stock) + at_twenty_four * (stock - 8)) / 16
    return base + slope / stock


@cache
def double_cost(phase, size, upper=False):
    if phase == 3:
        return theta
    if phase == 5:
        return F(0)
    if upper:
        return guard_price
    return guard_price * (size - 4) / (size - 4 + F(14, 5))


def rosters(stock):
    """Each other group contributes size minus two to the remaining stock."""
    for sixes in range(stock // 4 + 1):
        remaining = stock - 4 * sixes
        for fives in range(remaining // 3 + 1):
            rest = remaining - 3 * fives
            for fours in range(rest // 2 + 1):
                yield (rest - 2 * fours, fours, fives, sixes)


def expense(phase, stock, others):
    """Aggregate ordered pairs on the named groups, before the terminal double."""
    old = balance(phase, stock)
    internal = F(0)
    external = F(0)
    child_of_cross = (balance(phase - 1, stock + 3) if phase > 3 else
                      max(balance(k, stock + k + 1) for k in (3, 4, 5)))
    external += 2 * phase * child_of_cross
    size = phase
    for j, number in zip((3, 4, 5, 6), others):
        if not number:
            continue
        internal += number * j * (j - 1) * balance(phase, stock - (j - 2))
        if phase > 3:
            internal += 2 * phase * j * number * balance(phase - 1, stock + 2)
        elif j > 3:
            internal += 2 * phase * j * number * balance(j - 1, stock + 2)
        # Other pairs from two distinct marked groups, neither the candidate.
        earlier_other_names = size - phase
        internal += (2 * earlier_other_names * j * number +
                     j * j * number * (number - 1)) * balance(phase, stock + 2)
        external += 2 * j * number * balance(phase, stock + 3)
        size += j * number
    internal_credit = size * (size - 1) * old - internal
    credit_per_outsider = 2 * size * old - external
    return size, internal_credit, credit_per_outsider


def check(limit):
    count = 0
    smallest = 1
    for phase in (3, 4, 5):
        for stock in range(phase - 2, limit + 1):
            assert balance(phase, stock) >= balance(phase, stock + 1) >= 4 * theta
            for others in rosters(stock - phase + 2):
                g, before_double, per_outsider = expense(phase, stock, others)
                assert per_outsider >= 0, (phase, stock, others, per_outsider)
                first, last = g % 2, 16 + g % 2
                for x in range(first, last + 1, 2):
                    c = g + x
                    assert c >= 4 and c % 2 == 0
                    # For any larger x the available credit increases, while
                    # the comparison on this last row already pays full price.
                    bill = phase * (phase - 1) * double_cost(phase, c, x == last)
                    excess = before_double + x * per_outsider - bill
                    assert excess >= 0, (phase, stock, others, x, excess)
                    smallest = min(smallest, excess / (g * (g - 1 + 2 * x)))
                    count += 1
    return count, smallest


if __name__ == "__main__":
    limit = int(argv[1]) if len(argv) > 1 else 27
    assert base > 4 * theta
    assert (2 + theta) / opening_price < F(984, 1000)
    launch = max(balance(r, r + 2) for r in (3, 4, 5))
    assert launch < F(957, 1000)
    # The least single gain on the reciprocal tail, less all other doubles.
    w = 28
    tail_gain = slope * ((F(9, 2) * w - 18) / (w + 2) - F(30, w - 4))
    assert tail_gain > 12 * (guard_price - base)
    cases, minimum = check(limit)
    print(f"{cases} full comparisons through stock {limit}.")
    print(f"Least normalized slack {minimum}.")
    print(f"Maximum launch {launch}. Tail surplus {tail_gain - 12 * (guard_price - base)}.")
