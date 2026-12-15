"""Probability of one yes/no event. All eligible choices compete. No exchange data."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations
import json
from math import comb
import sys


def menu(L,swap):
    # Record only the route at each site that can reject a triple.
    groups=[('a',2),('b',54)]+[('x'+str(i),3) for i in range(4)]+[('y',20)]
    groups+=[('z'+str(i),2) for i in range(L)]
    X,Y={'x'+str(i) for i in range(4)},{'y'}
    if swap:
        X,Y=Y,X
    def routes(k,i):
        return (0 if k=='a' else 1 if k in X else 2,
                0 if k=='b' else 1 if k in Y else 2,
                int(k[1:]) if k[0]=='z' else L,
                *(i if k=='x'+str(j) else 3 for j in range(4)))
    return [routes(k,i) for k,n in groups for i in range(n)]


def score(types):
    counts=Counter()
    for x,y in combinations(types,2):
        # The tested payers satisfy the test themselves. Remove two and add six.
        checks=[(p,a,b) for p,(a,b) in enumerate(zip(x,y)) if a!=b]
        size=4+sum(all(z[p]==a or z[p]==b for p,a,b in checks) for z in types)
        counts[size]+=1
    assert sum(counts.values())==comb(len(types),2)
    return dict(sorted(counts.items()))


def study(L,swap):
    sizes=[(88+2*L,1),(26,3*L+1),(6,2*L-3),(2,2)]
    N=sum(s*k for s,k in sizes)
    rosters=[menu(L,swap), [(i if i<3 else 3,) for i in range(26)],[()]*6,[()]*2]
    allocations=[]
    distribution=Counter()
    for (s,mult),items in zip(sizes,rosters,strict=True):
        assert len(items)==s
        counts=score(items)
        allocations.append(counts)
        for t,n in counts.items():
            distribution[t]+=F(2*n*mult,N*(s-1))
    assert sum(distribution.values())==1
    D=sum(p*F(30,(N+4)*(t-1)) for t,p in distribution.items())
    return dict(rank=(N-8)//4,N=N,parts=sizes,issue_sizes=allocations,
        distribution={k:str(v) for k,v in sorted(distribution.items())},D=str(D),decimal=float(D))


if __name__=='__main__':
    out={}
    for L in map(int,sys.argv[1:]):
        a,b=study(L,False),study(L,True)
        out[L]=dict(left=a,right=b,difference=str(F(a['D'])-F(b['D'])))
    print(json.dumps(out,indent=2))
