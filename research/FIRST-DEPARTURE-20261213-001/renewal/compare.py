"""Exact first-entry, menu, and turnover comparisons accompanying the proofs."""
from fractions import Fraction as F
from itertools import product
from math import comb, prod


def first(e):
    p = e / 4
    a3 = max((1+p)/3, 3*e/36)
    b2 = max((8+2*e+6*p)/14, F(24, 75))
    a4 = max(4*a3/10, 6*b2/45)
    b3 = (3*b2+6*a3)/15
    a5 = max(5*a4/11, 10*b3/55)
    price = max(F(15, 66), max(p, a5+p, e) +
                max(p, e, b2, b3, a3+a5, a4+a5, a5+p))
    print("entry", e, "A", a3, a4, a5, "B", b2, b3, "total", price)
    return price


def depletion(r):
    return min(F(1), F(192, (r+2)*(r+4)*(r+6)))


if __name__ == "__main__":
    assert first(F(7, 32)) == F(757, 896)
    assert first(F(881, 6240)) == F(26135, 34944) < F(3, 4)
    assert F(12, 75) < F(440, 721) and F(12, 33) < F(80, 103)
    avoid = lambda size: prod(F(comb(n-6, 2), comb(n, 2))
                              for n in (size, size+4, size+8))
    assert 10*avoid(12) == F(1365, 3344)
    assert F(5, 66)*F(6, 120)*F(12, 190) == F(1, 4180)
    for r in range(7):
        assert depletion(r) <= F(7-r, 5)
    prices = [sum(map(depletion, remaining))
              for remaining in product(*(range(r+1) for r in (5,5,6,6,6)))
              if sum(remaining) == 22]
    assert len(prices) == 208 and max(prices) == F(13, 5)
    total = F(1, 5) + (max(prices)+F(11,5))*avoid(16)
    assert total == F(59249, 87400) < 1
    print("unrestricted successor means bounded by", 10*avoid(12), total)
