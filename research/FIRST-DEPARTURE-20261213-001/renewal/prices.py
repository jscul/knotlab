"""Rational induction certificate. An entry is an upper bound, not a rate."""
from fractions import Fraction as F
from math import comb


def certificate(even=F(16, 103)):
    pair = even / 4
    costs = {}
    for separate in (True, False):
        b = 3 if separate else 6
        a = {}
        h = {}
        for s in (3, 4, 5):
            cross = 1 + pair if s == 3 else a[s-1]
            double = even if s == 3 else h[s-2]
            base = comb(s, 2) + 3 * (s-1) if separate else comb(s+6, 2)
            a[s] = max(F(s, s+b) * cross, F(comb(s, 2), base) * double)
            if s == 3:
                h[2] = (2 * (1 + even) + 6 * (1 + pair)) / (8 + b)
                h[3] = (3 * h[2] + 6 * a[3]) / (9 + b)
        costs[separate] = a, h
    assert costs[True][0][4] / 2 <= even
    a, h = costs[False]
    releasing = (pair, even, a[5] + pair)
    other = (*releasing, *a.values(), *h.values(), a[5]+a[3], a[5]+a[4], F(0))
    return costs, max(releasing) + max(other)


if __name__ == "__main__":
    costs, rho = certificate()
    for s, (a, h) in costs.items():
        print("apart" if s else "together", *(str(v) for v in (*a.values(), *h.values())))
    assert rho == F(552, 721) < 1
    print("rho", rho)
    try:
        certificate(F(16, 103) - F(1, 1000000))
    except AssertionError:
        print("smaller even-six budget rejected")
    else:
        raise AssertionError("negative control did not fail")
