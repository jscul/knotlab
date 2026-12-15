"""Upper chance of six original issue slots expiring before three original-five touches."""

import argparse
from fractions import Fraction
from functools import cache
from itertools import product


def extreme_inverses(n):
    size = max(2, n + n % 2)
    return (Fraction(0), Fraction(1, size - 1))


@cache
def price(g, c, touches, common, kill_double):
    if touches == 0:
        return Fraction(0)
    if c == 0 or g == 0:
        return Fraction(1)
    endpoints = [(z, z, z) for z in extreme_inverses(g + c)]
    if not common:
        endpoints.extend((x, y, 0) for x, y in product(extreme_inverses(g), extreme_inverses(c)))
    values = []
    for x, y, z in endpoints:
        gd = g * (g - 1) * x
        cd = c * (c - 1) * y
        joint = 2 * g * c * z
        gs = 2 * g - 2 * gd - joint
        cs = 2 * c - 2 * cd - joint
        rate = gd + cd + joint + gs + cs
        score = 0
        if gd and not kill_double:
            score += gd * price(g - 2, c, touches - 1, False, kill_double)
        if cd:
            score += cd * price(g, c - 2, touches, False, kill_double)
        if gs:
            score += gs * price(g - 1, c, touches - 1, common and g > 3, kill_double)
        if cs:
            score += cs * price(g, c - 1, touches, common and c > 3, kill_double)
        if joint:
            score += joint * price(g - 1, c - 1, touches - 1,
                                   common and g > 3 and c > 3, kill_double)
        values.append(score / rate)
    return max(values)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot:
        print(price(3, 2, 1, False, True))
    else:
        for common, kill in product((False, True), (True, False)):
            bound = price(5, 6, 3, common, kill)
            print("common", common, "kill on original-five double", kill, bound, float(bound))
        for kill in (True, False):
            first = 0 if kill else 10 * price(3, 6, 2, False, kill)
            first += 15 * price(5, 4, 3, False, kill)
            first += 30 * price(4, 5, 2, True, kill)
            first += 25 * price(4, 6, 2, True, kill)
            first += 30 * price(5, 5, 3, True, kill)
            first += 10 * price(5, 6, 3, True, kill)
            print("both sides after paying the actual first service", kill, 2 * first / 120)
