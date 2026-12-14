"""One bill for every physical loss before the last of several comparison clocks."""

from argparse import ArgumentParser
from fractions import Fraction as F
from functools import cache
from math import comb

from one import C, size, prepare, all_shapes, layout
from signatures import signatures


@cache
def growth(k):
    if not k:
        return F(1)
    return growth(k-1) * F(2*k, 2*k-1)


@cache
def depletion(r, k):
    if r <= 2:
        return F(1)
    if not k:
        return F(0)
    return max(((2*r-2*d)*depletion(r-1,k) + d*depletion(r-2,k)
                + 8*k*depletion(r,k-1))/(2*r-d+8*k)
               for d in (0, 2*(r//2)))


@cache
def new_sites(k):
    if not k:
        return F(0)
    return (depletion(6,k) + 8*k*new_sites(k-1))/(8*k-4)


@cache
def floor_prices(c,k,terminal):
    raw = c*(growth(k)-1)/4
    if c == 6 and terminal:
        # A fresh isolated receipt is either mixed-even or the unrestricted odd class.
        return min(raw, depletion(6,k) + c*new_sites(k))
    if c <= 12:
        rows = []
        for shape in all_shapes(c):
            counts, kinds, neighbors = layout(shape)
            if terminal and not any(r == 6 and kind == C and len(ns) == 1
                                    for r,kind,ns in zip(counts,kinds,neighbors)):
                continue
            rows.append(sum(depletion(r,k) for r,kind in zip(counts,kinds) if kind == C))
        if rows:
            raw = min(raw, max(rows) + c*new_sites(k))
    return raw


@cache
def envelope(c,k,depth,terminal=False):
    if not k:
        return F(0)
    cap = floor_prices(c,k,terminal)
    if k == 1:
        base = size.known(c,8,8) if terminal else size.outside(c,8,8)
        if c == 6 and terminal:
            base = min(base, size.fresh(8))
        return min(cap,F(base,size.SCALE))

    # A pair's first service silently yields the fresh even six.
    if c == 2:
        return ((8*k)*envelope(c,k-1,depth) + 2*envelope(6,k,depth,True))/(2+8*k)

    if not depth:
        return cap

    use_shapes = c <= 12 or (terminal and c <= 16)
    if use_shapes:
        # The fresh six by itself has no single attachment. Use the unflagged cover there.
        tag = 2 if terminal and c > 6 else 0
        def bill(key):
            lost, _, fresh, others, remainders = key
            split = envelope(fresh,k,depth-1,True)
            split += sum(envelope(t,k,depth-1) for t in others)
            charged = sum(depletion(r,k) for r in remainders) + depletion(6,k)
            charged += (c+4)*new_sites(k) - len(others)
            return lost + min(split,charged)
        by_service = max(sum(ways*bill(key) for key,ways in law)
                         for law in signatures(c,tag)) / comb(c,2)
    else:
        return cap
    # The next event is either a local service or one of the k independent comparison deaths.
    estimate = (8*k*envelope(c,k-1,depth,terminal) + c*by_service)/(8*k+c)
    return min(cap,estimate)


@cache
def ordinary_rank(suppliers, k, step):
    """Start immediately after an independent even six has made its first double."""
    if not k:
        return F(0)
    mass = sum(suppliers)
    cap = sum(depletion(r,k) for r in suppliers) + mass*new_sites(k)
    if step == 5 or (step >= 2 and min(suppliers) <= 2):
        return cap
    total = F(0)
    for i,r in enumerate(suppliers):
        for j,t in enumerate(suppliers):
            ways = r * (t-int(i==j))
            if ways:
                surviving = [x-int(v==i)-int(v==j) for v,x in enumerate(suppliers)]
                following = tuple(sorted(surviving + [6]))
                total += ways * ordinary_rank(following,k,step+1)
    local = total / (mass*(mass-1))
    return min(cap,(8*k*ordinary_rank(suppliers,k-1,step)+mass*local)/(mass+8*k))


def upward(x, digits):
    units = 10**digits
    return -((-x*units)//1)/units


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--k", type=int, default=3)
    parser.add_argument("--depth", type=int, default=3)
    args = parser.parse_args()
    prepare(8)
    for k in range(1,args.k+1):
        raw = 10*(growth(k)-1)/4
        value = min(k*F(981255694,10**9), envelope(10,k,args.depth))
        print(k, upward(value,6), upward(raw,6), flush=True)
    for k in range(1,min(4,args.k)+1):
        print("ordinary", k, upward(ordinary_rank((4,6),k,0),6))
    for k in (8,32,64):
        print("asymptotic", k, upward((new_sites(k)+F(1,4))/growth(k),6))
