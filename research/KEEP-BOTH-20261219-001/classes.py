"""Count the distinct truth tables in the proved classes. Check matched roles.
Independent upper bound for a four-crossing race by exact expectations.
"""
from functools import cache
from fractions import Fraction
from itertools import product
from math import comb, prod
import json, sys

def readings(n):
    settings = list(product([False, True], repeat=n))
    def response(required, any_of=()):
        return tuple(int(all(a[j] for j in required)
                         and (not any_of or any(a[j] for j in any_of))) for a in settings)
    zero = (0,)*len(settings)
    whole, one, neither = {zero},{zero},{zero}
    for tags in product(range(3), repeat=n):
        must = [i for i,t in enumerate(tags) if t==1]
        some = [i for i,t in enumerate(tags) if t==2]
        whole.add(response(must,some))
        if not some:
            one.add(response(must))
            if len(must)!=1:
                neither.add(response(must))
    assert len(whole)==3**n-n*2**(n-1)+1
    assert len(one)==2**n+1 and len(neither)==2**n-n+1
    if n==4:
        other = tuple(int((a or b) and (c or d)) for a,b,c,d in settings)
        assert other not in whole
    if n%2==0:
        rows=[i for i,a in enumerate(settings) if all(a[j]!=a[j+1] for j in range(0,n,2))]
        def restrict(tt):
            return tuple(tt[i] for i in rows)
        both_or=restrict(response([], list(range(0,n,2))))
        one_read={restrict(f) for f in one}
        assert (both_or in one_read)==(n==2)
        assert restrict(response([0])) not in {restrict(f) for f in neither}
    return {'both':len(whole),'one':len(one),'neither':len(neither)}

@cache
def upper(p,q,need):
    if need==0:
        return Fraction(1)
    if min(p,q)<need:
        return Fraction(0)
    remove=(p*upper(p-1,q,need)+q*upper(p,q-1,need))/(p+q)
    pair=(comb(p,2)*upper(p-2,q,need)+comb(q,2)*upper(p,q-2,need)
          +p*q*upper(p-1,q-1,need-1))/comb(p+q,2)
    assert remove<=pair
    return max(remove,pair)

def matching(n):
    counts={str(j):comb(n,j)**2*prod(range(1,j+1))*prod(range(1,n-j,2))**2
            for j in range(n%2,n+1,2)}
    assert sum(counts.values())==prod(range(1,2*n,2))
    threshold=n-2
    bound=upper(n,n,threshold)
    assert bound==Fraction(sum(w for j,w in counts.items() if int(j)>=threshold),sum(counts.values()))
    return dict(matching_counts=counts,at_least=threshold,upper_bound=str(bound))

if __name__=='__main__':
    h=int(sys.argv[1])
    print(json.dumps(dict(forms={j:readings(j) for j in range(1,h+1)},
                          race=matching(h+2)),indent=2))
