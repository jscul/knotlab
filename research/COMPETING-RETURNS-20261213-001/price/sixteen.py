"""Rational supersolutions for mixed 5+5+6, and a separate fresh-six check."""

from collections import Counter
from fractions import Fraction as F
from functools import cache
from itertools import combinations_with_replacement
from math import comb


UNIT = 10**12


def ceil_ratio(x, y):
    return -(-x // y)


def values(rate):
    out = [F(1)] * 3
    for r in range(3, 7):
        out.append(max(((2*r-2*d)*out[r-1] + d*out[r-2])/(2*r+rate-d)
                       for d in (0, 2*(r//2))))
    return out


@cache
def endpoint_rows(s, cap):
    inside, single = Counter(), Counter()

    def update(drop, shorten, issue):
        names = [r-(i in shorten) for i, r in enumerate(s) if i != drop]
        return tuple(sorted(r for r in names + ([6] if issue else []) if r >= 3)[-cap:])

    for i, r in enumerate(s):
        inside[update(i, (), False)] += r*(r-1)
        single[update(None, (i,), True)] += 2*r
        for j in range(i+1, len(s)):
            inside[update(None, (i, j), True)] += 2*r*s[j]
    return inside, single


def tilted(sizes, cap, steps, rate, mass):
    estimates = {s: UNIT for s in sizes}
    rows = {}
    for s in sizes[1:]:
        g = sum(s)
        kill = F((rate-4)*max(mass, g), max(mass, g)+4)
        inside, single = endpoint_rows(s, cap)
        # Since c is even we can use z=g mod 2 at its smaller endpoint.
        t = g % 2
        low = Counter(inside)
        low.update({state: t*n for state, n in single.items()})
        rows[s] = []
        for moves, scale in ((low, g+t-1), (single, 1)):
            weights = [(state, n*kill.denominator) for state, n in moves.items()]
            den = sum(w for state, w in weights) + scale*kill.numerator
            rows[s].append((weights, den))
    for _ in range(steps):
        old = estimates
        estimates = {(): UNIT}
        for s in sizes[1:]:
            estimates[s] = max(ceil_ratio(sum(w*old[state] for state, w in weights), den)
                               for weights, den in rows[s])
    return estimates


def sixteen(rate, cap=5, depth=8):
    sizes = [s for k in range(cap+1) for s in combinations_with_replacement(range(3, 7), k)]
    vs = values(rate)
    slope = max((vs[6]-vs[r])/(r-6) for r in range(6))
    coeff = (vs[6]+2*slope)/4+vs[6]/(rate-4)
    saving = vs[6]+6*slope

    def charge(m):
        price = (coeff*m-saving)*UNIT
        return ceil_ratio(price.numerator, price.denominator)

    m = 16+4*depth
    hit = tilted(sizes, cap, 64, rate, m)
    end = {s: ceil_ratio((coeff*m).numerator*hit[s], (coeff*m).denominator) for s in sizes}
    end[()] = charge(m)
    for j in reversed(range(depth)):
        m = 16+4*j
        prev = {(): charge(m)}
        for s in sizes[1:]:
            g = sum(s)
            if g > m:
                continue
            inside, single = endpoint_rows(s, cap)
            options = (m-g,) if j <= 1 else (g % 2, m-g)
            vals = []
            for z in options:
                if z < g % 2:
                    continue
                scale = g+z-1
                untouched = m*scale-g*(g-1+2*z)
                num = untouched*end[s]
                num += sum(w*end[t] for t, w in inside.items())
                if z:
                    num += z*sum(w*end[t] for t, w in single.items())
                vals.append(ceil_ratio(num, (m+rate)*scale))
            prev[s] = max(vals)
        end = prev
    return F(end[(5,5,6)], UNIT)


@cache
def fresh(s, j, depth):
    m = sum(s)
    v = values(8)
    if j == depth or (j >= 3 and min(s) <= 2):
        return sum(v[r] for r in s) + F(m,4)*v[6]
    total = F(0)
    for i, a in enumerate(s):
        for k in range(i, len(s)):
            ways = comb(a,2) if i == k else a*s[k]
            if ways:
                new = [r-(t == i)-(t == k) for t, r in enumerate(s)]+[6]
                total += ways*fresh(tuple(sorted(new)), j+1, depth)
    return F(m, (m+8)*comb(m,2))*total


if __name__ == "__main__":
    for cap, depth in ((4,0),(5,0),(5,8)):
        a, b = sixteen(8,cap,depth), sixteen(12,cap,depth)
        print(cap, depth, a, b, (5*a+6*b)/11)
    for depth in (0,3,6):
        x = fresh((6,),0,depth)
        print("fresh", depth, x, float(x))
