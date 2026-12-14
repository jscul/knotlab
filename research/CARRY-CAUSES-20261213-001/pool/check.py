"""Exact return prices and the parity sections of the four selective controls."""

from fractions import Fraction as F
from itertools import product


def prices():
    root = (F(1, 35), F(5, 9) * (6 * F(1, 5) + 15 * F(1, 15)) / 45,
            F(7, 11) * (1 + 66 * F(1, 5)) / 91)
    assert root == (F(1, 35), F(11, 405), F(71, 715))

    reward = [F(1), F(1)]
    for r in range(2, 7):
        final_reward = F(1, 5) if r == 2 else 0
        outcomes = []
        for double in (0, 2 * (r // 2)):
            single = 2 * r - 2 * double
            value = (single * reward[r - 1] + double * reward[r - 2] + 8 * final_reward)
            outcomes.append(value / (2 * r + 8 - double))
        reward.append(max(outcomes))
    assert reward[2:] == [F(7, 15), F(11, 45), F(7, 45), F(29, 315), F(1, 15)]

    arm = []
    for advances in range(3):
        future_makers = advances + F(6 + 4 * advances, 4)
        high = root[advances] + future_makers * root[0]
        ordinary = reward[6 - 2 * advances] + future_makers * reward[6]
        arm.append(high + ordinary / 4)
        print("advances", advances, "high", high, "division", ordinary, "combined", arm[-1])
    worst = max(left + right for left, right in product(arm, repeat=2))
    assert worst == F(55829, 60060)
    assert arm[0] * 8 == arm[0] * F(1, 5) * 40 == F(19, 21) < worst
    assert arm[1] * 4 == F(727, 810) < worst
    repeat = F(6, 45) * F(36, 91)
    for size in (2, 6, 10, 14):
        repeat *= F(size, size + 16)
    assert repeat == F(8, 27885)
    print("contraction", worst, "successive paid pair route", repeat)


def all_daughter_prices():
    private_price = F(2, 5)
    sixteen_price = F(3, 20)
    outside_high = F(3, 7) * F(1, 35)
    inside_high = F(3, 7) * F(11, 225)
    outside_cross = F(3, 7) * F(2, 27) * F(36, 143)
    inside_cross = F(3, 7) * F(2, 15) * F(36, 91)
    assert (outside_high, inside_high, outside_cross, inside_cross) == (
        F(3, 245), F(11, 525), F(8, 1001), F(72, 3185)
    )

    starts_high = (outside_high, F(11, 405), F(71, 715))
    starts_cross = (outside_cross, F(2, 27) * F(36, 143), F(36, 143))
    start_division = (F(1, 15), F(7, 45), F(7, 15))
    arm_cost = []
    for a in range(3):
        rest = a + F(6 + 4 * a, 4)
        high = starts_high[a] + rest * outside_high
        cross = starts_cross[a] + rest * outside_cross
        divisions = start_division[a] + rest / 15
        arm_cost.append((1 + private_price) * high + sixteen_price * cross + divisions / 4)

    inside_per_six = (1 + private_price) * inside_high + sixteen_price * inside_cross
    private_makers = 1 + F(22, 4)
    private_divisions = 3 * F(29, 315) + private_makers / 15
    private = private_makers * inside_per_six + private_divisions / 4
    sixteen_makers = F(45, 120) * (1 + F(14, 4))
    sixteen_divisions = 2 * F(29, 315) + sixteen_makers / 15
    sixteen = sixteen_makers * inside_per_six + sixteen_divisions / 4
    ratios = (8 * arm_cost[0], 4 * arm_cost[1], 2 * arm_cost[2],
              private / private_price, sixteen / sixteen_price)
    assert max(ratios) == F(57343, 58800)
    print("all daughters, ratios at six, ten, two fourteens, private 28 and sixteen")
    print(*ratios, sep=", ")


def terminal_parities(enabled, omitted):
    possible = {0}
    for live, deleted in zip(enabled, omitted):
        later = set()
        for old in possible:
            for private, spectator, daughter in product((0, 1), repeat=3):
                if private == 0 and not (live and deleted):
                    continue
                if (private ^ spectator ^ daughter) != (1 ^ old):
                    continue
                if private == spectator == daughter == 1:
                    continue
                later.add(daughter)
        possible = later
    return possible


def odd_redemption(old_parity, retained_crosses):
    """Hold one exterior throughout all backward orientations of the paid crosses."""
    for a_tail, b_tail in product((0, 1), repeat=2):
        for sums in product((0, 1), repeat=retained_crosses):
            valid = True
            for a_values in product((0, 1), repeat=retained_crosses):
                a = a_tail ^ (sum(a_values) % 2)
                b = b_tail ^ (sum(x ^ y for x, y in zip(a_values, sums)) % 2)
                if (a ^ b) != old_parity or (old_parity == 0 and a == b == 1):
                    valid = False
                    break
            if valid:
                return True
    return False


def interventions():
    checked = 0
    for enabled in product((0, 1), repeat=4):
        for omitted in product((0, 1), repeat=4):
            sections = terminal_parities(enabled[:3], omitted[:3])
            crosses = (1 - omitted[3]) + (1 - enabled[3])
            restored = any(odd_redemption(q, crosses) for q in sections)
            assert restored == any(x and y for x, y in zip(enabled, omitted))
            checked += 1
    print(checked, "subset/control combinations agree on the post-redemption test")


if __name__ == "__main__":
    prices()
    all_daughter_prices()
    interventions()
