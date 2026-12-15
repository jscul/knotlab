"""Exact arithmetic for the independent private-delivery and clock review."""

from fractions import Fraction as F
import sys


EXPIRY = F(3999, 2000)
LARGE = 10000


def check_delivery():
    growth_ratio = F(501, 500)
    assert growth_ratio**13 < F(41, 40)**5
    assert F(91, 10) + F(2, 5) - EXPIRY - 8 + F(363, 10 * (LARGE - 1)) < 0
    assert F(91, 10) + F(41, 20) - F(9, 20) * LARGE < 0
    assert 10**13 < 2500**5  # 100000/(10 * 10^(13/5)) > 4

    cross_rate = F(8 * (LARGE - 4), LARGE - 1)
    assert cross_rate > F(799, 100)
    # The power factor is rounded up to (1.002)^3 for both early stages.
    promotion = F(182 * 18, 100000) * F(7, 20) * F(LARGE, LARGE - 1) * growth_ratio**3
    assert promotion < 1 and F(28, 5) + 1 < cross_rate
    assert F(30 * LARGE, LARGE - 1) < 60  # z+2 <= s and (z+2)^(3/5) <= z+2

    safe_next_size = 10004
    safe_next_z = 4000
    assert 1000 + F(safe_next_size, 4) < safe_next_z
    next_reserve = max(
        10**15 * safe_next_z,
        10**10 * safe_next_z**2,
        10**5 * safe_next_size * safe_next_z**3,
    )
    assert LARGE * (next_reserve + safe_next_size**4 + safe_next_size**2) < EXPIRY * 10**40
    assert 60 * 10**15 < EXPIRY * 10**40
    print("delivery endpoints, promotion, and small-size reserves passed")


def check_pieces():
    power = F(8, 5)
    assert power * 14 + 20 * power * (power - 1) == F(208, 5)
    assert 200000 * F(1, 100) / 50 == 40 and 40**5 > 10**8
    assert F(201, 101) > F(199, 100)  # for k=3, its smallest decrement numerator ratio
    assert F(199, 100)**2 > F(39, 10)
    assert F(4 * (300 - 3), 300 - 1) > F(39, 10)
    assert EXPIRY + F(49, 50) * F(39, 10) > F(28, 5)
    assert (F(28, 5) * 25 + F(208, 15)) / 1000 < F(1, 5)
    print("piece reserve, fees, both cross rates, and both drift margins passed")


def check_clock():
    tilting = 2 - EXPIRY
    eta = tilting / 4
    assert tilting == F(1, 2000) and eta == F(1, 8000)
    assert (3 + 2 * eta) / 24002 == eta
    rate = F(6, 5)
    small_power = rate / 2
    assert -rate * (1 - small_power) + (2 - rate) * small_power == 0
    earlier_price = max(F(107, 10), 8 + 12 / (12 + rate) * F(107, 10)) / (2 + rate)
    assert earlier_price == F(975, 176)
    assert 2 * (F(25, 42) + earlier_price) < 20
    assert 3**18 < 81**5
    assert F(23, 5) - F(8, 5) == 3

    dilation = 2 / EXPIRY
    general = max(300, 200 + 12 / (12 + EXPIRY) * 300) / (2 + EXPIRY)
    assert general < F(114303, 1000) < 120
    assert 120 * dilation**48 * F(6532453, 10000000) < F(79336, 1000)
    assert dilation**5 * F(1311307, 1343680) < F(977129, 1000000)
    assert 300 - (F(101, 100) * 200 + F(19, 25) * 120) == F(34, 5)
    print("expiration tilt, earlier interpolation, and balanced rank exponent passed")


if __name__ == "__main__":
    if "--pilot" in sys.argv[1:]:
        assert F(8 * (LARGE - 4), LARGE - 1) > F(799, 100)
        print("pilot cross-rate inequality passed")
    else:
        check_delivery()
        check_pieces()
        check_clock()
