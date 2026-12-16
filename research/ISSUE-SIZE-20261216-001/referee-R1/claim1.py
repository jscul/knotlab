"""Claim 1: the origin record (0,0),(1,1),(1,2),(0,0),(4,4),(4,5) from four names
missing all even or all odd words, pooled old names, q = 4, 6, 8 (also 10)."""
from fractions import Fraction as Q
import wt

RECORD = [(0, 0), (1, 1), (1, 2), (0, 0), (4, 4), (4, 5)]


def follow(q, b, record=RECORD, m=4):
    T = wt.symmetric(m, {w for w in range(m + 1) if w % 2 == b})
    sizes = [m]
    labels = [0]
    out = []
    for t, (x, y) in enumerate(record):
        L, deg, e = wt.menu(T, sizes)
        a, c = labels.index(x), labels.index(y)
        p = wt.class_prob(L, deg, e, sizes, a, c)
        named = wt.pair_prob(L, deg, e, a, c)
        out.append((p, named, e, deg[a], deg[c]))
        if not p:
            break
        T, ns, drop = wt.pay(T, sizes, a, c, q)
        labels = [l for k, l in enumerate(labels) if k not in drop] + [t + 1]
        sizes = ns
    return out


if __name__ == '__main__':
    from math import prod
    for q in (4, 6, 8, 10):
        res = []
        for b in (0, 1):
            r = follow(q, b)
            five = prod(s[0] for s in r[:5])
            six = prod(s[0] for s in r) if len(r) == 6 else Q(0)
            last = r[5][0] if len(r) == 6 else None
            res.append((five, six, last, r[5][1:] if len(r) == 6 else None))
        print(f'q={q}: five even/odd {res[0][0]} {res[1][0]}; six even {res[0][1]} odd {res[1][1]};'
              f' last pooled even {res[0][2]} odd {res[1][2]}; last (named, e, d1, d2) even {res[0][3]} odd {res[1][3]}')
