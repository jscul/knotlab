"""All inequalities use integers or exact fractions."""
from functools import cache
from math import comb
from fractions import Fraction as Q


@cache
def splits(total, least=2):
    if total == 0:
        return ((),)
    return tuple((s,) + tail for s in range(least, total + 1, 2)
                 for tail in splits(total - s, s))


def F(n):
    assert n % 2 == 0 and n >= 2
    return ((0, 39515, 100641, 197374, 301723, 460340, 596795,
             794801, 994459)[n//2] if n < 18 else 100000*n-551227)


def I(n):
    assert n % 2 == 0 and n >= 6
    return {6: 0, 8: 0, 10: 51458, 12: 140169, 14: 384438,
            16: 543490}.get(n, F(n))


def entry(n, own):
    return (I(n) if own else F(n)) + 6100 if n <= 12 else 0


def bill(new, detached):
    charge = F(new) + sum(map(F, detached))
    if int(new > 6) + len(detached) >= 2:
        charge += entry(new, True) + sum(entry(s, False) for s in detached)
    return charge


def protected(old, new, rest, survivors):
    # new=0 when the two receipts are in the same child.
    rem = 0 if old == 6 else (I(old) + (F(new) if new else 0) + sum(map(F, rest)))
    if survivors >= 2:
        rem += entry(old, not new) + (entry(new, True) if new else 0)
        rem += sum(entry(s, False) for s in rest)
    return rem

def check():
    for n in range(2, 18, 2):
        good, special = [], []
        for y in range(6, n+5, 2):
            for others in splits(n+4-y):
                costs = special if (n, y, others) == (16, 8, (12,)) else good
                costs.append(bill(y, others))
        worst = max(good + special)
        avg = Q(worst) if n != 16 else Q(18*worst + 102*max(good), 120)
        assert n*avg <= (n+8)*F(n)
        print(n, 'external', len(good+special), 'margin', (n+8)*F(n)-n*avg)
        if n < 10:
            continue
        safe = []
        for i in range(0, n-7, 2):
            for rest in splits(n-8-i):
                safe.append(protected(12+i, 0, rest, (i > 0)+len(rest)))
            for j in range(0, n-7-i, 2):
                for rest in splits(n-8-i-j):
                    safe.append(protected(6+i, 6+j, rest, (i > 0)+(j > 0)+len(rest)))
        margin = comb(n, 2)*I(n) - comb(n-6, 2)*max(safe)
        print(n, 'internal', len(safe), 'margin', margin)
        assert margin >= 0

    slope, offset = 100000, 551227
    for n in range(2, 19, 2):
        assert F(n) + entry(n, False) <= slope*n
        if n >= 6:
            assert I(n) <= F(n)
            assert 18*(F(n)+entry(n, True)-slope*n-4*slope)+26*offset <= 0
    vals = [entry(n, own) for n in range(2, 13, 2) for own in (0,1)
            if not own or n >= 6]
    assert (min(vals), max(vals)) == (6100, 602895)
    assert Q(596795,602895) < Q(99,100)
    assert Q(602895,6100)*Q(99,100)**500 < Q(2,3)
    print('contraction', Q(596795, 602895))


if __name__ == '__main__':
    check()
