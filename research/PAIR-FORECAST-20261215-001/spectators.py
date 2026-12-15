"""Exact absolute selection and observation prices for common parts, no sampling."""
from collections import defaultdict
from pathlib import Path
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations_with_replacement, product
from math import comb, factorial, prod
import json
import sys


@lru_cache(None)
def issued_score(q, p, counts):
    # Each of q untouched sixes is mixed. Bit j is ONE PLUS its parity modulo two.
    tests = []
    base = 0
    for count in counts:
        tests.append(((1 << count) - 1) << base)
        base += count
    H = {w for w in range(1 << q) if w.bit_count() % 2 == p and all(w & z for z in tests)}
    assert H and base <= q
    def mask(i,j):
        return (1<<i) ^ (1<<j)
    def legal(i,j):
        return any(w ^ mask(i,j) in H for w in H)
    def joins(i,j,k):
        needed = {mask(i,j), mask(i,k), mask(j,k)}
        return any(all(w ^ d in H for d in needed) for w in H)
    d = [sum(6 for j in range(q) if legal(i,j))-1 for i in range(q)]
    out = 0
    for i,j in combinations_with_replacement(range(q),2):
        if legal(i,j):
            assert d[i] == d[j]
            host = 5 + sum(6-(k==i)-(k==j) for k in range(q) if joins(i,j,k))
            out += Q(30 if i==j else 72,d[i]*host)
    return out


def census(free, groups, parity, pilot=False):
    n = free+sum(groups)
    q = n//2
    assert q*2 == n
    first = (free,tuple(sorted((s,0) for s in groups)))
    masses = {first:Q(1)}
    rows = []
    for t in range(q):
        new = defaultdict(Q)
        for (f,cells),mass in masses.items():
            tiny = [z==(2,0) for z in cells]
            split6 = sum(r<2 and k==1 for r,k in cells)
            main = n + 4*t - 2*sum(tiny) - 6*split6
            amounts = [r for r,k in cells]+[f]
            for i,j in combinations_with_replacement(range(len(amounts)),2):
                num = comb(amounts[i],2) if i==j else amounts[i]*amounts[j]
                if not num:
                    continue
                own = i < len(cells) and tiny[i]
                if i!=j and (own or (j < len(cells) and tiny[j])):
                    continue
                den = 1 if own else main-1
                assert den > 0
                nxt = tuple(sorted((r-(g==i)-(g==j),k+(g==i==j))
                                   for g,(r,k) in enumerate(cells)))
                assert all(r>=2 or k>=1 for r,k in nxt)
                key = f-(j==len(cells))-(i==len(cells)),nxt
                new[key] += mass*Q(2*num,den)
        masses = new
        rows.append(len(masses))
        if pilot and t==3:
            return rows
    total = sum(masses.values())
    assert total > 0
    late = sum(w*issued_score(q,parity,tuple(sorted(k for r,k in cells)))
               for (f,cells),w in masses.items())/total
    # Price the first payment directly by how many slots leave the main part.
    # Only a single hit on a triple or a double inside a triple separates anything.
    # Here there is at most one triple.
    assert groups.count(3)<=1 and 4 not in groups
    triple = 3 in groups
    doubles = 3*triple
    singles = 3*(n-3)*triple
    regular = comb(n,2)-singles-doubles
    near = Q(2,n-1)*(Q(doubles,5)+Q(singles,n+1)+Q(regular,n+3))
    return dict(orders=rows, weight=str(total/factorial(q)), immediate=str(near), later=str(late))


def summary(specs, targets, nom):
    n = sum(count*size for count,size in targets)
    assert n==nom and all(c>=0 for c,s in targets)
    # q! / (N(N+4)...(3N-4)) is shared across all ordered interleavings.
    q = n//2
    prob = Q(factorial(q),prod(range(n,3*n,4)))
    scores = []
    for mult,key in targets:
        entry = specs[key]
        prob *= Q(entry['weight'])**mult
        scores.append((mult,entry))
    px = 30*sum(c*Q(row['immediate']) for c,row in scores)/(n*(n+4))
    py = 30*sum(c*Q(row['later']) for c,row in scores)/(3*n*(3*n+4))
    return dict(P_D=str(px), P_E=str(prob), P_D_given_E=str(py), P_D_and_E=str(prob*py))


if __name__=='__main__':
    specs = {6:(0,[6],0),20:(2,[6]*3,0),26:(1,[3,5,5,6,6],0)}
    if '--pilot' in sys.argv:
        for args in specs.values():
            print(census(*args,pilot=True))
        print('terminal pilot',issued_score(13,0,(1,1,1,1,1)))
        raise SystemExit
    results = {i:census(*x) for i,x in specs.items()}
    data=json.loads(Path(__file__).with_name('prices').joinpath('results.json').read_text())
    answers = {}
    for case,n,filters,sixes in [('six_plus_eight',264,7,8),('eight_plus_eight',304,8,10)]:
        answers[case] = {}
        for arm,pair in data['comparisons'][case]['by_opening'].items():
            chosen = dict(results)
            unit = n - 20 - filters*26 - sixes*6
            chosen[unit] = dict(weight=pair['special_interleaving_factor'],
                                immediate=pair['immediate_special_score'],
                                later=pair['mean_terminal_special_score'])
            answers[case][arm] = summary(chosen,[(1,20),(filters,26),(sixes,6),(1,unit)],n)
    print(json.dumps(dict(common=results,absolute=answers),indent=2))
