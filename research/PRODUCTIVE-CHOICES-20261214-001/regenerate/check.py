"""Check local guards and exact prices in proof.md. No history search."""

import argparse
from fractions import Fraction


def mixed(word, size):
    return 0 < word < (1 << size) - 1


def parity(word):
    return word.bit_count() % 2


def split(word, sizes):
    pieces = []
    for size in sizes:
        pieces.append(word & ((1 << size) - 1))
        word >>= size
    return pieces


def guard(kind, word):
    if kind == "H":
        a, u, v = split(word, (2, 6, 6))
        return mixed(u, 6) and mixed(v, 6) and (a in (1, 2) or not parity(u) or not parity(v))
    if kind == "J8":
        a, v = split(word, (2, 6))
        return mixed(v, 6) and (a in (1, 2) or not parity(v))
    u, v = split(word, (6, 6))
    return mixed(u, 6) and mixed(v, 6) and not (parity(u) and parity(v))


def single_expected(kind, place, word):
    if kind == "H" and place == 0:
        _, u, v = split(word, (1, 6, 6))
        return mixed(u, 6) and mixed(v, 6) and not (parity(u) and parity(v))
    if kind == "H" and place == 2:
        a, u, v = split(word, (2, 5, 6))
        return mixed(u, 5) and mixed(v, 6) and (a in (1, 2) or not parity(v))
    if kind == "J8" and place == 0:
        _, v = split(word, (1, 6))
        return mixed(v, 6) and not parity(v)
    if kind == "J8" and place == 2:
        a, v = split(word, (2, 5))
        return mixed(v, 5) and a in (1, 2)
    u, v = split(word, (5, 6))
    return mixed(u, 5) and mixed(v, 6) and not parity(v)


def insert(word, index, bit):
    low = (1 << index) - 1
    return (word & low) | ((word & ~low) << 1) | (bit << index)


def check_single(kind, size, place):
    for word in range(1 << (size - 1)):
        actual = all(guard(kind, insert(word, place, bit)) for bit in (0, 1))
        assert actual == single_expected(kind, place, word), (kind, place, word)
    return 1 << (size - 1)


def check_double(first, second):
    """For each old survivor find a common receipt allowing its two values."""
    size = 12
    witnessed = set()
    for receipt in (0, 1):
        table = set()
        for word in range(1 << size):
            if all(
                guard("H", insert(insert(word, first, b), second, 1 ^ receipt ^ b))
                for b in (0, 1)
            ):
                table.add(word)
        for i in range(size):
            if any((word ^ (1 << i)) in table for word in table):
                witnessed.add(i)
    assert len(witnessed) == size, (first, second, witnessed)
    return 2 * (1 << size)


def check_prices():
    d, rho = Fraction(15, 2), Fraction(999, 1000)
    q3 = 6 / (6 + d)
    q5 = q3 * 8 / (8 + d) * 10 / (10 + d)
    scores = (16 / (16 + d) + 2 * q5, 24 / (24 + d) + q5, q3 + q5)
    assert max(scores) == Fraction(32, 47) + Fraction(512, 1953) < Fraction(189, 200)
    assert 400 * (1 - Fraction(189, 200) / rho) > 144 / (d * rho) + Fraction(30, 500)
    assert Fraction(400011, 101000) / rho < 4
    assert Fraction(6 * 200000, 14 * 21450 + 8) / rho <= 4
    assert 14 * 87000 + 10 >= 1 + 101000 * 12
    local = Fraction(6, 45) * Fraction(36, 91)
    raw = Fraction(6, 42) * Fraction(10, 46) * Fraction(14, 50)
    assert local == Fraction(24, 455)
    assert local * raw == Fraction(24, 52325)
    assert local * Fraction(6, 18) * Fraction(10, 22) * Fraction(14, 26) == Fraction(8, 1859)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    pilot = parser.parse_args().pilot
    cases = [("J8", 8, 0), ("J8", 8, 2)]
    if not pilot:
        cases += [("H", 14, 0), ("H", 14, 2), ("J12", 12, 0)]
    single_words = sum(check_single(*case) for case in cases)
    doubles = [(0, 1), (0, 2), (2, 3), (2, 8)] if not pilot else []
    double_words = sum(check_double(*pair) for pair in doubles)
    check_prices()
    print(f"single words {single_words}, double words with receipt {double_words}, prices verified")


if __name__ == "__main__":
    main()
