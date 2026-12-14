"""Exact finite bounds for one-odd mixed-six sources. No physical growth is sampled."""

import argparse
from decimal import Decimal
from fractions import Fraction as F
from math import comb, prod


def ceiling_ratio(numerator, denominator):
    return -(-numerator // denominator)


def rising_four(size, count):
    return prod(size + 4 * step for step in range(count))


def allocation_tails(size, family, horizon):
    """One initial daughter's service-count tails, over a common integer denominator."""
    denominator = rising_four(family, horizon)
    weight = rising_four(family - size, horizon)
    weights = [weight]
    for used in range(horizon):
        weight = (
            weight * (horizon - used) * (size + 4 * used)
            // ((used + 1) * (family - size + 4 * (horizon - used - 1)))
        )
        weights.append(weight)
    assert sum(weights) == denominator
    tails = [0] * (horizon + 2)
    for used in reversed(range(horizon + 1)):
        tails[used] = weights[used] + tails[used + 1]
    return tails, denominator


def first_six_gate():
    """Upper envelope from the sixteen before the third (or fourth) leaf service."""
    three = F(128, 455)

    def transform(rate):
        first_three = prod(F(size, size + rate) for size in (6, 10, 14))
        return first_three * (three + (1 - three) * F(18, 18 + rate))

    return F(24, 19) * transform(16) + F(23, 171) * transform(8) - F(68, 171) * transform(20)


def count_bound(groups, horizon):
    releases = groups - 2
    family = 6 * groups + 4
    total = F(0)
    for size, deficit, multiplicity, gate in (
        (6, 0, releases, first_six_gate()),
        (16, 2, 1, F(114281, 1590680)),
    ):
        tails, denominator = allocation_tails(size, family, horizon)
        for copies in range(1, 2 + (size + 4 * horizon) // family):
            required = max(
                ceiling_ratio(copies * family - size, 4),
                ceiling_ratio(5 * ((releases + 1) * copies - 1) - deficit, 2),
            )
            if required > horizon:
                break
            total += multiplicity * min(gate, F(tails[required], denominator))
    return total


def boundary(groups, cap):
    """The bound is nondecreasing, even though the mean it bounds need not be."""
    top = 1
    while top < cap and count_bound(groups, top) < 1:
        top = min(cap, 2 * top)
    if count_bound(groups, top) < 1:
        return top, None
    low = 0
    while low + 1 < top:
        middle = (low + top) // 2
        if count_bound(groups, middle) < 1:
            low = middle
        else:
            top = middle
    return low, top


def local_success(groups):
    """A prescribed chain of split cells. Credits every distinct final cross."""
    cuts = groups - 3
    length = 4 + 7 * cuts
    # The first three doubles run in one menu, each on unused original slots.
    chance = F(6, 45) * F(1, 91)
    for cell in range(cuts):
        current_groups = cell + 3
        choices = (15 * current_groups, 6, 1, 45, 6, 36, 32)
        for row, pairs in enumerate(choices):
            service = 3 + 7 * cell + row
            population = 6 + 4 * service
            maximum_menu = 6 * current_groups + 4 * row
            chance *= F(2 * pairs, population * (maximum_menu - 1))
    width = 6 * groups
    last_size = 6 + 4 * (length - 1)
    chance *= F(width, last_size) * F(6 * (groups - 1), width - 1)
    return length, chance


def two_copy_event(groups):
    releases = groups - 2
    assert releases >= 2
    family = 6 * groups + 4
    length, chance = local_success(groups)
    horizon = 2 * length
    allocation = F(comb(horizon, length) * rising_four(6, length) ** 2, rising_four(family, horizon))
    probability = comb(releases, 2) * allocation * chance**2
    return horizon, probability


def source_entrance(groups):
    length, chance = local_success(groups)
    return F(1, 9) * chance * F(rising_four(6, length), rising_four(22, length))


def two_from_original(groups):
    length, _ = local_success(groups)
    later_rank, both = two_copy_event(groups)
    entrance_rank = length + 1
    family_share = F(rising_four(6 * groups + 4, later_rank), rising_four(18 + 4 * entrance_rank, later_rank))
    return entrance_rank + later_rank, source_entrance(groups) * family_share * both


def single_arm_mean(releases, target_groups, horizon):
    family = 6 * releases + 16
    length, chance = local_success(target_groups)
    if horizon < length:
        return F(0)
    allocation = F(
        comb(horizon, length) * rising_four(6, length) * rising_four(6 * (releases - 1), horizon - length),
        rising_four(family, horizon),
    )
    return releases * allocation * chance


def decimal_string(value):
    return f"{Decimal(value.numerator) / Decimal(value.denominator):.10E}"


def large_groups_pigeonhole(releases, moment):
    leaf_factor = prod(F(3, 2) + i for i in range(moment))
    core_factor = prod(4 + i for i in range(moment))
    ratio = F(14) / (F(3, 2) * (F(5, 2) * releases - moment))
    return 10 * (releases * leaf_factor + core_factor) * ratio**moment


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    groups_to_check = (3, 4) if args.pilot else (3, 4, 5, 8, 16, 32)
    cap = 80 if args.pilot else 1600
    print("first six gate", first_six_gate())
    for groups in groups_to_check:
        low, high = boundary(groups, cap)
        print("groups, last rank priced, upper there, first unpriced:", groups, low, float(count_bound(groups, low)), high)
        releases = groups - 2
        local_length, _ = local_success(groups)
        best_rank = max(local_length, local_length * (3 * releases + 6) // 11)
        print("strongest one-arm lower rank and mean:", best_rank, decimal_string(single_arm_mean(releases, groups, best_rank)))
        if groups >= 4:
            horizon, both = two_copy_event(groups)
            print("two-copy rank, lower probability, unrestricted mean upper:", horizon, decimal_string(both), float(count_bound(groups, horizon)))
    print("four-draw small-copy chance", local_success(3)[1])
    print("opening prices at 3 and 4 sixes", source_entrance(3), source_entrance(4))
    rank, both_from_35 = two_from_original(4)
    print("from 35, two four-six copies at a common original rank:", rank, decimal_string(both_from_35))
    if not args.pilot:
        small_cases = [(count_bound(r + 2, 14 * r - 6), r) for r in range(2, 48)]
        worst, at = max(small_cases)
        assert worst < 1 and large_groups_pigeonhole(48, 9) < 1
        print("all two-copy horizons, worst ceiling below 48 arms at r:", float(worst), at)
        print("large-arm ceiling at r=48:", float(large_groups_pigeonhole(48, 9)))


if __name__ == "__main__":
    main()
