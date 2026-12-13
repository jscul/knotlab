"""Upper certificate for returns. Fractions, or integer upper roundings."""
from fractions import Fraction as F
from math import isqrt
import sys

SCALE = 10**20
THIRD = F(128, 455)


def up(a, b=1):
    return -(-a//b)


def rounded(x):
    return up(SCALE*x.numerator, x.denominator)


def values(pair=F(1,5)):
    """Pay 1 at 0,1 remaining names, pair price at 2. Check both rates."""
    v = [F(1), F(1)]
    for r in range(2, 7):
        v.append(max(((2*r-2*d)*v[r-1]+d*v[r-2]+8*int(r == 2)*pair)
                     / (2*r+8-d) for d in (0, 2*(r//2))))
    assert v[6] == (F(1,15) if pair == F(1,5) else F(1,7))
    return v


def fixed_count(j):
    """Bound the expected cumulative rank and chance of root depletion at j."""
    p = [SCALE]*3 + [0]*4
    total = 0
    for i in range(j-1, -1, -1):
        if i == 2:
            def hit(r):
                return F(r*(r-1)*p[r-2]+2*r*(14-r)*p[r-1]+(14-r)*(13-r)*p[r],
                         182*SCALE)
            root = (6 + 15*hit(4) + 24*hit(3))/45
        m = 6+4*i
        def one(r):
            return max(up(d*p[r-2]+(2*r-2*d)*p[r-1]+(m-2*r+d)*p[r], m)
                       for d in (max(0,2*r-m), 2*(r//2)))
        p = p[:3] + [one(r) for r in range(3,7)]
        total += p[6]
    return min(F(j//2), F(total, SCALE)), min(root, F(1))


def old_charges(v, pair=F(1,5)):
    line = []
    for k in range(16):
        a = [min(1, k*b) if k else (1 if r<=1 else pair if r==2 else 0)
             for r, b in enumerate(v)]
        slope = max(F(a[r]-a[6], 6-r) for r in range(6))
        line.append((a[6], a[6]+2*slope))
    return line


def fees(j, old, cutoff=15):
    """A + B k bounds all fees for a successful window ending first at j."""
    beta = F(7*j,100)+F(1,cutoff) if j < 90 else F(0)
    intercept = (max(min(j+1, x+j*y)-k*beta
                     for k, (x,y) in enumerate(old[:j//2+1])) if beta else j+1)
    x = max(F(1), F(isqrt(16*j//(10*cutoff)),4))
    return intercept+(4*j+2)*(x-1)/4, beta+(4*j+2)/(4*cutoff*x)

def certify(n, limit, raw=False):
    pair, cutoff = (F(1), 7) if raw else (F(1,5), 15)
    assert 16 <= limit < n and n >= 512
    rank = [0]*3
    opening = [0]*3
    for j in range(3, limit+1):
        r, p = fixed_count(j)
        rank.append(r if j > 3 else THIRD)
        opening.append(p if j > 3 else THIRD)
    a = 0
    b = cost = later_max = 0
    old = old_charges(values(pair), pair)
    for j in range(n-1, 2, -1):
        m = 4*j+6
        weight = F(60, (2*j+3)*(2*j+5)*(2*j+7))
        intercept, beta = fees(j, old, cutoff)
        a += rounded(weight*intercept*(opening[j] if j <= limit else 1))
        cost = rounded(weight*beta) + up((m-8)*cost, m)
        price = max(later_max, cost)
        b += up((price-later_max)*(rank[j] if j <= limit else j//2))
        later_max = price
    # w_j <= (15/2)j^-3. At j>=n old fees <= j+1,
    # new fees <= (4j+2)sqrt(j/(8*cutoff)) <= (41/10) j^(3/2)/sqrt(8*cutoff).
    z = n-1
    tail = F(15,2)*(F(1,z)+F(1,z*z)+F(41,5*isqrt(8*cutoff*z)))
    return F(a,SCALE), F(b,SCALE), tail


if __name__ == "__main__":
    pilot = "--pilot" in sys.argv
    raw = "--all-divisions" in sys.argv
    bounds = certify(512, 32, raw) if pilot else certify(16384, 512, raw)
    for label, x in zip(("intercepts", "live causes", "tail", "total"),
                        (*bounds, sum(bounds))):
        print(label, "upper millionths", up(x*10**6))
    if not pilot:
        assert up(sum(bounds)*10**6) == (1476089 if raw else 958115)
