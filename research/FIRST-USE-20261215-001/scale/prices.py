"""Rational checks for the waiting account. No sampling or empirical cutoffs."""
from fractions import Fraction as Q
from functools import cache

@cache
def small_log(x):
    assert 1 <= x <= 2
    t = (x - 1) / (x + 1)
    # log(x) = 2 atanh(t). Bound the rest by a geometric series.
    n = 13
    lo = sum(2*t**j/j for j in range(1, 2*n, 2))
    return lo, lo + 2*t**(2*n+1)/((2*n+1)*(1-t*t))

@cache
def h(w):
    assert w >= 1
    n = 0
    x = max(Q(1), Q(100, w))
    while x > 2:
        x /= 2
        n += 1
    return tuple(Q(13,100)*(z + n*y) + max(0,140-w)*Q(1,8000)
                 for y,z in zip(small_log(Q(2)),small_log(x)))

def main():
    C,J,q = Q('2.06'),Q('4.36'),Q(24,455)
    th = q*J
    L = Q(5,16)*Q(45,153)*Q(3,4)
    assert L == Q(75,1088) and th < Q('.231')
    assert C > 4*th and 2*C + th < Q('4.351')
    assert (C+th)/4 + L*(2*C+2*th) + Q(3,32) < Q('.984')
    v3 = Q(3,11)
    assert (4*v3/12 == Q(1,11) and 3 < 66*Q(1,11))
    assert 6*Q('.14')*Q(2,5) > Q(3,11)+Q('.001')
    assert 6*Q(7,130)*Q(2,5) > Q(15,143)+Q('.001')
    assert Q('8.9')*Q(7,130)+Q('.002') < Q('.482')
    def bracket(c):
        return Q('.820')*(c+3) - Q(90,26) - 6*Q('.42')*(Q('.4')*(c-4)-3)
    assert bracket(58) < bracket(57) < 0
    top = max((bracket(c)*Q(c-3,6*(c+3)), c) for c in range(3,58))
    assert top[0] < Q('.87')
    print('triple coefficient and size', *top)
    assert Q('1.64')+h(5)[1] < Q('2.047')
    for r,k in enumerate(map(Q,('1.103','1.562','.482')),3):
        checks = []
        for w in range(r-2,144):
            others = w-r+2
            m = min(4,others)
            g = Q(3*w,2)
            B = max(0,g*(g-6),3*r*others)
            net = Q(15,2)*others*(h(w-m)[1]-h(w)[0])-B*(h(w)[0]-h(w+2)[1])
            need = k + net/(r*(r-1))-h(w)[0]
            checks.append((need,w))
        peak,worst = max(checks)
        assert peak < Q('1.64') and k < Q('1.64')
        print('phase',r,'worst W',worst,'upper thousandths',-(-peak*1000//1))
    print('rational inequalities passed')

if __name__ == '__main__':
    main()
