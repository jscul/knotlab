"""Exact chance that both names drawn next are among the six issued now."""
from choices import local
from fractions import Fraction
from functools import cache
from itertools import combinations_with_replacement
import json, sys

tables = [local(11, mode)[0] for mode in (False, True)]

@cache
def signs(mode, a, b):
    t = tables[mode]
    return {v for w, v in t.items() if w^a in t and w^b in t and w^a^b in t}

def partner(modes, i, j, h):
    # i,j pay, then h and one new letter. The total must be odd.
    touched = {i//11, j//11, h//11}
    support = {0}
    for g in touched:
        def change(z):
            return 1 << (z%11) if g == z//11 else 0
        can = signs(modes[g], change(i)^change(j), change(i)^change(h))
        if not can:
            return False
        support = {v^w for v in support for w in can}
    return len(touched) < len(modes) or 1 in support

def event(modes):
    k = len(modes)
    main = 66*k
    outside = 6*(k-2)
    total = main+outside
    degrees = {}
    for i,j in combinations_with_replacement(range(11*k),2):
        degree = 5+sum(6-(i==h)-(j==h) for h in range(11*k) if partner(modes,i,j,h))
        degrees[degree] = degrees.get(degree,0)+(15 if i==j else 36)
    assert sum(degrees.values()) == main*(main-1)//2
    rate = Fraction(6*5,total+4)*(Fraction(outside,total*9)+sum(
        Fraction(2*c,total*(main-1)*d) for d,c in degrees.items()))
    simple = Fraction(6*5,total+4)*(Fraction(outside,total*9)+Fraction(main,total*(main+3)))
    return dict(degree_counts=dict(sorted(degrees.items())), exact=str(rate),
                probability=float(rate), partition_only=str(simple))

if __name__ == '__main__':
    data={}
    for k in ([2] if '--pilot' in sys.argv else [2,4]):
        rows=[]
        for count in range(k):
            modes = (1,)*count+(0,)*(k-count)
            row = event(modes)
            if count:
                assert row==event(modes[::-1])
                assert row['partition_only']==rows[-1]['partition_only']
                assert Fraction(row['exact'])<Fraction(rows[-1]['exact'])
            rows.append(row)
        data[k]=rows
    print(json.dumps(data,indent=2))
