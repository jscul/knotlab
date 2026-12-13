"""Rational price checks for repeated fresh returns. No simulated draws."""
from fractions import Fraction as F
from math import comb

PAIR, INSIDE12, INSIDE16 = F(1, 8), F(1, 8), F(1, 3)
EXTRA = INSIDE16 - INSIDE12


def values(high, low):
    """Prices before expiry for 0,...,12 surviving supplier names."""
    v = [high, high]
    for r in range(2, 13):
        def price(d):
            death = 6 * low if r == 2 else 0
            return ((2*r-2*d)*v[-1]+d*v[-2]+death)/(2*r+6-d)
        v.append(max(price(0), price(r-r%2)))
    assert all(a >= b for a,b in zip(v, v[1:]))
    return v


def choices(s):
    for i, a in enumerate(s):
        if a >= 2:
            t = s.copy()
            t[i] -= 2
            yield t + [6], comb(a, 2)
        for j, b in enumerate(s[:i]):
            if a*b:
                t = s.copy()
                t[i] -= 1
                t[j] -= 1
                yield t + [6], a*b


def price(s, k, v, inside=False, skip=0):
    m = sum(s)
    if k == 0:
        return sum(v[r] for r in s[skip:]) + F(m, 2)*v[6]
    options = list(choices(s))
    assert sum(n for _,n in options) == comb(m, 2)
    safe = F(comb(m,2), comb(m+6,2)) if inside else F(m,m+6)
    return safe * sum(n*price(t,k-1,v,inside,skip) for t,n in options) / comb(m,2)


def main():
    a = values(1+INSIDE12, PAIR+INSIDE12)
    b = values(1+INSIDE12, PAIR+INSIDE16)
    print("Two price lists", *[list(map(str,x[:7])) for x in [a,b]])
    special = F(6,45)*F(14,20)*F(36,91)
    ten = price([4,6],2,a) + 5*special*EXTRA
    outside = price([1,5,6],3,a,skip=1) + 6*special*EXTRA
    inside = price([1,5],3,b,inside=True,skip=1)
    sixteen = price([5,5],3,b,inside=True)
    assert ten == F(97203,104000)
    rows = [('ten',ten,1), ('twelve outside',outside,1),
            ('twelve inside',inside,INSIDE12), ('sixteen',sixteen,INSIDE16),
            ('pair',ten/8,PAIR), ('even six',ten/2,1)]
    for m in [4,6,8,10,12]:
        rows.append((f'one parity less up to two at {m}',b[m]+m*b[6]/2,1))
    for label,x,w in rows:
        print(label,x,'relative',f'{float(x/w):.9f}')
        assert x < F(99,100)*w
    print("Maximum",max(x/w for _,x,w in rows))


if __name__ == "__main__":
    main()
