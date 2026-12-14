"""First direct successor of the standard two-double cross, in either daughter."""

from collections import defaultdict
from fractions import Fraction as F
from functools import cache
from math import comb, prod


@cache
def first_shortening(left, right):
    """Allow success as soon as either original five has at most two names."""
    if min(left, right) <= 2:
        return F(1)
    all_nearby = left + right + 6
    no_outside = (
        comb(left, 2) * first_shortening(left - 2, right)
        + comb(right, 2) * first_shortening(left, right - 2)
        + left * right * first_shortening(left - 1, right - 1)
    ) / comb(all_nearby, 2)
    many_outside = (
        left * first_shortening(left - 1, right)
        + right * first_shortening(left, right - 1)
    ) / all_nearby
    return max(no_outside, many_outside)


def through_three_services():
    states = {(5, 5): F(1)}
    for population in (16, 20, 24):
        following = defaultdict(F)
        for (left, right), mass in states.items():
            others = population - 6 - left - right
            for take_left in range(3):
                for take_right in range(3 - take_left):
                    take_other = 2 - take_left - take_right
                    ways = (
                        comb(left, take_left)
                        * comb(right, take_right)
                        * comb(others, take_other)
                    )
                    if ways:
                        following[left - take_left, right - take_right] += (
                            mass * F(ways, comb(population, 2))
                        )
        states = following
    return states


def early_time_transform(rate):
    """First possible pair-family loss, allowing any fourth draw if needed."""
    three = F(128, 455)
    first_four = prod(F(size, size + rate) for size in (2, 6, 10, 14))
    return first_four * (three + (1 - three) * F(18, 18 + rate))


states = through_three_services()
assert sum(states.values()) == F(13923, 139840)
principal = sum(mass * first_shortening(*row) for row, mass in states.items())
pair = (
    F(24, 19) * early_time_transform(16)
    + F(23, 171) * early_time_transform(8)
    - F(68, 171) * early_time_transform(20)
)
assert principal == F(114281, 1590680)
assert pair == F(75569447, 10781205435)
assert principal + pair == F(22346422313, 283391685720)
for label, cost in (("sixteen", principal), ("opposite pair", pair),
                    ("either daughter", principal + pair)):
    print(label, cost, f"{float(cost):.10f}")
