"""A finite inequality for actual paired comparisons. No random draws."""
from fractions import Fraction as F
from math import comb


def check(r):
    m = 16+12*r
    p = m+2
    k = p//100
    pairs = 18*comb(r,2)
    q = F(pairs,comb(m,2))
    both = F(144*k*(k-1),p**2)+F(72*k,p*(p-12*k-1))
    live = (p+4*k)*(1-both)
    assert both < F(16,1000) and live > F(102,100)*p
    conservative = (1-F(12,m))*(m+4)+q*(F(102,100)*p-(m+4))
    print(r,m,p,k,pairs,"joint expiry <=",both,"gain >",conservative-m)
    assert conservative > m+7


if __name__ == "__main__":
    check(512)
    check(513)
