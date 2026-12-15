"""First exposure charge after a finite number of touches, exact rational arithmetic."""
import sys
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache


@lru_cache(None)
def cost(groups, n):
    w=sum(groups)-2*len(groups)
    if w>=38:
        return F(15,2)*F(4,5)**(w-20)
    if not n:
        if any(x!=4 for x in groups):
            return F(5,2)
        return F(15, 2) if len(groups)==1 else F(45, 8)
    a=sum(groups)
    c=Counter(groups)
    def remaining(*sizes):
        g=list(groups)
        for x in sizes:
            g.remove(x)
        return tuple(sorted(g))
    def hit(*sizes):
        shortened=[x-1 for x in sizes if x>=4]
        return cost(tuple(sorted(remaining(*sizes)+tuple(shortened)+ (6,))), n-1)
    def limit(dilute):
        num=0
        for r,t in c.items():
            if dilute:
                num+=2*t*r*hit(r)
                if len(groups)==1:
                    num+=r*(r-1)
            else:
                num+= t*r*(r-1)*(cost(remaining(r), n-1) if len(groups)>1 else a+4)
                for q,j in c.items():
                    if r<q or (q==r and j>=2):
                        num+= (2 if r<q else 1)*t*(j-(r==q))*r*q*hit(r,q)
        return F(num,(2*a+2 if dilute else (a-1)*(a+2)))
    v=min(cost(groups,0),max(limit(False),limit(True)))
    return F(-(-v*10**7//1),10**7)


if __name__=='__main__':
    for n in map(int,sys.argv[1:]):
        for g in [(4,6,6),(5,5,6),(5,6),(4,6),(3,6),(6,6),(4,5),(3,5)]:
            v=cost(g,n)
            print(n,g,float(v), len(str(v)))
        print(cost.cache_info())
