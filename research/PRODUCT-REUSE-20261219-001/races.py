"""Exact short local supports, ordered races and the mean bound."""
from fractions import Fraction as Q
from itertools import combinations,product
from math import comb
import json,sys

def table(n):
    def mixed(w):
        return 0<sum(w)<len(w)
    H=set()
    for x in product([0,1],repeat=n):
        if n==10:
            r,a=x[:4],x[4:]
            ok=mixed(r) and mixed(a) and sum(x)%2
        else:
            r,a,b=x[:2],x[2:8],x[8:]
            ok=mixed(a) and mixed(b) and sum(x)%2==0 and (mixed(r) or sum(a)%2==0 or sum(b)%2==0)
        if ok:H.add(sum(s<<i for i,s in enumerate(x)))
    outcomes={}
    for i,j in combinations(range(n),2):
        s={1^((w>>i^w>>j)&1) for w in H if w^(1<<i)^(1<<j) in H}
        assert s
        howmany=int(i<(14-n or 2))+int(j<(14-n or 2))
        outcomes.setdefault(str(howmany),[]).append(sorted(s))
        if howmany==2:assert s=={0,1}
    return dict(words=len(H),pairs=comb(n,2),by_original={k:len(v) for k,v in outcomes.items()})

def race(old,r,k):
    if not k:return Q(1)
    return Q(old,r+old)*race(old-1,r,k-1)

def calculate(pilot):
    out={10:table(10)}
    if not pilot:out[14]=table(14)
    upper=race(6,4,5)+race(6,4,4)**2
    lower=Q(6,45)*Q(25,91)
    assert upper<lower
    out['bound']={'two_at_most':str(upper),'zero_at_least':str(lower),'mean_at_most':str(1+upper-lower)}
    return out
if __name__=='__main__': print(json.dumps(calculate('--pilot' in sys.argv),indent=2))
