"""Verify scalar bounds using integer ratios, without approximating a root."""

from fractions import Fraction
from math import comb


def stock_radicand(start, threshold):
    q = 5 / (Fraction(3, 2) * threshold - 1)
    assert 2 * q <= Fraction(1, 4)
    return (2 * q) ** (start - threshold)


def exact_stock_upper(start, threshold, upper):
    assert stock_radicand(start, threshold) < upper ** 4
    return upper


def check():
    stock = sum((4, 14, 3 * 13, 4, 1, 4, 4))
    assert stock == 70
    epsilon35 = exact_stock_upper(stock, 35, Fraction(592, 10**9))
    epsilon59 = exact_stock_upper(stock, 59, Fraction(2568, 10**6))
    first_wy = Fraction(2 * 36, 242 * 241)
    lower = (1 + first_wy - epsilon35) / 2
    union_size = 12 + Fraction(3, 2) * 59
    no_outside = Fraction(66) / (12 * union_size - 78)
    upper = (1 + epsilon59 + no_outside) / 2
    assert lower > Fraction(500616, 10**6)
    assert upper < Fraction(530540, 10**6)

    earlier_stock = stock - 4
    epsilon50 = Fraction(5, 37) ** 4
    assert epsilon50 ** 4 == stock_radicand(earlier_stock, 50)
    early_part = 8 + 3 * 50 // 2
    initial_sums = 8 * early_part - 36
    early_lower = Fraction(6 * (early_part - 8) + 12, initial_sums) - epsilon50
    early_upper = 1 - Fraction(2 * (early_part - 8), initial_sums) + epsilon50
    paired = Fraction(1, 2 * (2 + 3 * 50 // 2) - 3) + epsilon50
    assert early_lower > Fraction(73533, 10**5)
    assert early_upper < Fraction(76149, 10**5)
    assert paired < Fraction(6956, 10**6)
    assert Fraction(3, 10) + Fraction(5, 2) * paired < Fraction(318, 1000)
    k = 1
    v = 23 * k + 8
    stock = 4 + 2 * (v + 2 * k) + 3 * (2 * v + 3) + 4 + 1 + 4 * k + 4 * k
    assert stock == 196 * k + 82
    assert stock_radicand(stock, stock // 2) < Fraction(1, 1000) ** 4
    read_probability = (1 - Fraction(1, 1000) - Fraction(1, 125)) / 2
    assert read_probability > Fraction(495, 1000)
    assert 3**17 < 2**27
    lower_information = Fraction(3, 2) - Fraction(3, 4) * Fraction(27, 17)
    lower_information -= Fraction(1, 2) - read_probability
    assert lower_information > Fraction(3, 10)
    for roster in (6, 18, 54):
        for part in (2 * roster, 2 * roster + 82):
            touched = 2 * roster * (part - 2 * roster) + comb(2 * roster, 2)
            signal = roster * (part - roster)
            assert Fraction(signal, touched) == Fraction(part - roster, 2 * (part - roster) - 1)
            assert Fraction(signal, touched) > Fraction(1, 2)
    print("Both actual F refusal intervals, the earlier G transfer bound, "
          "the earlier G mean time and the many-site free-use information "
          "bound passed by rational comparisons.")


if __name__ == "__main__":
    check()
