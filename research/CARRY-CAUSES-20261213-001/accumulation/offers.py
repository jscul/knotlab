"""First-link upper estimate on *currently* qualifying offers from birth 35."""
from fractions import Fraction as F


def ceiling(n):
    size = 18 + 4*n
    max_pairs = 36*(size//14)
    gate = F(22346422313, 283391685720)
    live = F(35, (2*n+5)*(2*n+7))
    unit = F(2, 13*size)
    assert 0 <= unit*max_pairs <= 1
    return max_pairs * min(1, gate + (1-unit*max_pairs)*live)


if __name__ == "__main__":
    assert 16*(2-1) + 14*2 == 44
    assert 36*4 == 144 and ceiling(44) < F(3807, 100)
    first = next(i for i in range(389) if ceiling(i) > 117)
    greatest, where = max((ceiling(i), i) for i in range(first))
    print("At 44", ceiling(44))
    print("Greatest earlier allowance", greatest, "at", where)
    print("First unpaid", first, ceiling(first))
