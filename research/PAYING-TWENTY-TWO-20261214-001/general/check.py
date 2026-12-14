"""Check the two changes of parental support on the indicated parity sections."""

import argparse
from fractions import Fraction
from itertools import product
from math import comb


def support(k, ports, m):
    odd = [index for index, value in enumerate(ports) if value]
    if k == 0:
        return len(odd) == 1
    return not odd or len(odd) == 2 and odd[0] // m != odd[1] // m


def cross(table, first, second):
    """Each surviving state needs both orientations. The receipt side is new."""
    rows = set()
    for word in table:
        other = list(word)
        other[first] ^= 1
        other[second] ^= 1
        if tuple(other) in table:
            remaining = tuple(v for i, v in enumerate(word) if i not in (first, second))
            rows.add((1 ^ word[first] ^ word[second],) + remaining)
    return rows


def check_sections(m):
    terminals = 3 * m
    all_ports = list(product(range(2), repeat=terminals))
    before = [set(), set()]
    for q, a, b, k in product(range(2), repeat=4):
        if (a ^ b ^ k) != 1 ^ q or a == b == k == 1:
            continue
        before[q].update((a, b) + ports for ports in all_ports if support(k, ports, m))
    paid = [cross(table, 0, 1) for table in before]
    assert paid[0] == {(0,) + ports for ports in all_ports if support(0, ports, m)}
    assert paid[1] == {
        (1 ^ k,) + ports
        for k in (0, 1)
        for ports in all_ports
        if support(k, ports, m)
    }

    outside = [{ports for ports in all_ports if support(k, ports, m)} for k in (0, 1)]
    actual, omission = [cross(table, 0, m) for table in outside]
    assert actual == {tuple(0 for _ in range(terminals - 1))}
    # Input groups are from classes one and two. Reindex the survivors.
    survivors = [i for i in range(terminals) if i not in (0, m)]
    predicted = {(1,) + (0,) * len(survivors)}
    predicted.update((0,) + tuple(int(i == marked) for i in survivors)
                     for marked in survivors if marked // m == 2)
    assert omission == predicted
    print(f"{m=} root sections {len(paid[0])},{len(paid[1])}; after cross {len(actual)},{len(omission)}")


def check_prices():
    per_six = (Fraction(6, 22) * Fraction(10, 26) * Fraction(14, 30)
               * Fraction(6, 45) * Fraction(36, 91))
    assert per_six == Fraction(24, 9295)
    assert Fraction(25, 77) + Fraction(45, 98) == Fraction(845, 1078)
    assert Fraction(845, 1078) + 3125 * Fraction(3, 5) ** 25 < Fraction(4, 5)
    for m in (1, 2, 3):
        assert Fraction(36 * 3 * m * m, comb(18 * m, 2)) == Fraction(12 * m, 18 * m - 1)
    ell = 8
    tail = (Fraction(3 * (3 * ell + 95), 14 * (2 * ell + 1) * (2 * ell + 3))
            + Fraction(9, 28 * (2 * ell + 3)))
    assert tail < Fraction(96, 1000)
    print("per six", per_six, "paid route", tail)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument("--pilot", action="store_true")
    options = parser.parse_args()
    for width in (1,) if options.pilot else (1, 2, 3):
        check_sections(width)
    check_prices()
