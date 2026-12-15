"""Exact upper expectations before all six outputs pay.

One name is charged at rate two. An old-old payment spends two old slots.
Retain arbitrary outside competition. Exact rationals, no simulated draws.
"""
from fractions import Fraction as F
from functools import cache
from sys import argv


@cache
def upper(r, k):
    if r < 5:
        return F()
    if k == 0:
        return F((r-1)//3)
    best = F()
    for c in range(0, 2*min(r, k)+1, 2):
        for a in {0, min(2*(r//2), r-c//2)}:
            for d in {0, min(2*(k//2), k-c//2)}:
                cuts = ((a,2,0), (d,0,2), (c,1,1),
                        (2*r-2*a-c,1,0), (2*k-2*d-c,0,1))
                price = sum(p*upper(r-i,k-j) for p,i,j in cuts if p)
                best = max(best,price/(2*(r+k)-a-d-c))
    return best


if __name__ == '__main__':
    for n in range(6, int(argv[1])+1, 2):
        v = upper(n-2, 6)
        print(n, v, f"{float(v):.8f}")
