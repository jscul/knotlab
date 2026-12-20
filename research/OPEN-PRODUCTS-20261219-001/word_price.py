"""Short arithmetic audit. Run with no arguments for both registered scales."""
from fractions import Fraction
from itertools import combinations
from math import log2, prod
from sys import argv


def moments(a):
    return [sum(map(prod, combinations(a, j))) for j in range(1, 5)]


def price(a, threshold):
    k = sum(a)
    n = 28 + 76 * (k-4)
    # Count unordered pairs of terminals of each relation.
    same = sum(m*(m-1)//2 for m in a if m-1 >= threshold)
    other = sum(m*l for m, l in combinations(a, 2) if m+l-2 >= threshold)
    first_then_second = Fraction(2*36*(same+other), n*(6*k-1))
    s, _, t, _ = moments(a)
    words = s * 32 * 30**(k-1) + t * 32**3 * 30**(k-3)
    reader = 30**2 * 62**2 // 2
    whole = 4 * (4 * reader**3)**(k-4) * words
    ref = 4 * (4 * (2*reader)**3)**(k-4) * 62**k // 2
    bit_cost = log2(ref) - log2(whole)
    print(a, 'N', n, 'moments', moments(a), 'terminal words', words,
          'deficit', round(bit_cost, 8), 'price', first_then_second)
    return whole, first_then_second


for u in range(1, 2 if 'pilot' in argv else 3):
    x = [i*u for i in (11, 1, 6, 6)]
    y = [i*u for i in (10, 2, 9, 3)]
    assert moments(x)[:3] == moments(y)[:3]
    a, p = price(x, 18*u-2)
    b, q = price(y, 18*u-2)
    assert a == b and p == 0 and q == Fraction(6480*u*u, (1824*u-276)*(144*u-1))
    assert price(y[::-1], 18*u-2) == (b, q)
for k in ([20] if 'pilot' in argv else [20, 24]):
    a, p = price([k-3, 1, 1, 1], k-5)
    b, q = price([k//4]*4, k-5)
    assert a != b and q == 0 and p == Fraction(36*(k*(k-1)-6), (76*k-276)*(6*k-1))
