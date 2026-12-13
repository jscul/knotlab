"""Exact upper bounds for an entire released family, including all waits."""
from fractions import Fraction as F
from collections import defaultdict
import sys


def clock(s, r):
    """Lower bounds s,r on two odd sides. Each state is (s,r)."""
    denom = s + r + 5
    kill = 12 + F(2*s*r - 30, denom)
    rates = {}
    if s > 1:
        rates[1, r] = F(s*(s-1), denom)
    if r > 1:
        rates[s, max(1, r-6)] = 5
    return kill, rates


def certify(stop, start=(5, 17), effective=False, tight=False):
    assert stop >= 16 and stop % 2 == 0
    states = [(s, r) for s in (start[0], 1) for r in range(start[1], 0, -6)]
    states += [(s, 1) for s in (start[0], 1)]
    states = sorted(set(states), reverse=True)
    live = defaultdict(F, {start: F(1)})
    chance = splits = second = total = F(0)
    prod = F(1)
    for j in range(stop):
        if j and j % 2 == 0:
            prod *= F(j, j-1) if effective else F(3*j, 3*j-4)
        m = 6 + 4*j
        later = defaultdict(F)
        out = F(0)
        for cell in states:
            rate, down = clock(*cell)
            w = live[cell] / (m + rate + sum(down.values()))
            later[cell] += m*w
            out += rate*w
            for child, x in down.items():
                assert child in states and child < cell
                live[child] += x*w
        live = later
        total += out
        factor = 0 if j < 3 else F(128,455) if j == 3 else 1
        price = (F(j) + F(m-4,4)*(prod-1))/2
        chance += factor*out
        splits += factor*out*price
        second += factor*out*max(0, price-1)
    tail = sum(live.values())
    assert tail + total == 1
    ell = stop//2
    prod *= F(2*ell, 2*ell-1) if effective else F(3*ell, 3*ell-2)
    assert not tight or effective
    multiplier = F((32*ell+48)*(2*ell+1), (4*ell+7)*(4*ell-1)) if tight else 8
    reserve = multiplier*(ell + F(3,4))*prod
    return chance+tail, splits+tail*reserve, second+tail*reserve, tail*reserve


def ceiling(x):
    return f"{-(-x.numerator*10**6//x.denominator)/10**6:.6f}"


if __name__ == "__main__":
    steps = int(sys.argv[1]) if sys.argv[1:] else 512
    effective = "--effective" in sys.argv
    a, b, c, d = certify(steps, effective=effective, tight="--tight" in sys.argv)
    if steps == 512:
        assert a < F(33,1000) and b < F(122,125) and c < F(943,1000)
        if effective:
            assert 2*b < F(869,1000) and 2*c < F(804,1000)
    print("Terms", steps)
    for key, value in zip(("first", "all", "second", "included tail"), (a,b,c,d)):
        print(key, ceiling(value))
    if effective:
        print("both, all", ceiling(2*b))
        print("both, second", ceiling(2*c))
