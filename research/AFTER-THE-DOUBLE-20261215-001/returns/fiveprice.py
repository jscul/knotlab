"""Upper price of paying the first same-original-five double at its current size."""

import argparse
from collections import Counter
from functools import cache
from itertools import combinations
from math import comb

SCALE = 10**8


def ceiling(n, d):
    return -(-n//d)


def first(cap, horizon, rewards):
    @cache
    def transitions(r, aux):
        groups = (r,) + aux
        internal, external = Counter(), Counter()

        def take(indices, double=False):
            if double and 0 in indices:
                return -r, ()
            s = r - (0 in indices)
            if s == 2:
                return 0, ()
            remaining = [a - (i in indices) for i, a in enumerate(aux, 1)
                         if not (double and i in indices)]
            if not double:
                remaining.append(6)
            return s, tuple(sorted((a for a in remaining if a >= 3),
                                   reverse=True)[:cap])
        for i, n in enumerate(groups):
            internal[take((i,), True)] += comb(n, 2)
            external[take((i,))] += n
        for i, j in combinations(range(len(groups)), 2):
            internal[take((i, j))] += groups[i]*groups[j]
        m = sum(groups)
        return ((internal, comb(m, 2)), (external, m))

    @cache
    def value(r, a, n):
        if r <= 0:
            return rewards[-r]*SCALE
        if n == 0:
            return max(rewards[3:r+1])*SCALE
        return max(ceiling(sum(k*value(s, b, n-1) for (s,b),k in table.items()), d)
                   for table,d in transitions(r, a))

    return value(5, (6,5), horizon)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("cap", type=int)
    parser.add_argument("horizon", type=int)
    parser.add_argument("fees", nargs="+", type=int, help="fees at sizes 3,4,5")
    args = parser.parse_args()
    assert len(args.fees) == 3
    print(first(args.cap, args.horizon, (0,0,0,*args.fees)), "/", SCALE)
