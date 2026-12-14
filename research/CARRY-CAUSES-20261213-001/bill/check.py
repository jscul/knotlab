"""Rational finite obstruction to charging two independent futures by size."""
from fractions import Fraction as F
from math import comb


def phi(m):
    return m * (m + 4)


def grant(m):
    # Price one external ten. Allocate the remaining 12..20 to the two sixes.
    z = (m - 8) // 10
    assert 12 <= m + 4 - 10 * z <= 20
    return F(comb(m - 6, 2), comb(m, 2)) * z


def finite(start, rounds):
    # Start from an unresolved exterior twelve. Allow the maximal service
    # competition before a first narrow division, then each further one.
    budget = F(0)
    for i in reversed(range(rounds)):
        n = start + 2*i
        assert phi(n+4) - phi(n+2) - phi(2) == 4*(n+2)
        assert (n+2)*F(4, n+10) >= 2
        budget = F(n, n+8) * (grant(n+2) + budget)
        assert budget <= F(phi(n), 40)
    for n in reversed(range(12, start, 4)):
        budget *= F(n, n+8)
    return budget


if __name__ == "__main__":
    for m, rounds in ((60, 120), (300, 600), (1200, 2400)):
        price = finite(m, rounds)
        transfer = F(10,18)*F(14,22)*F(18,26)
        lower = lambda x: (10**6 * x) // 1
        print(m, rounds, lower(price), lower(transfer*price))
    assert price > F(9, 2)
    assert transfer * price > 1
    assert transfer * F(24,5) == F(168,143)
