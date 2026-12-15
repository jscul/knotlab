"""Rational certificate for any one of the seven stopping tests. No optimizer needed."""
from fractions import Fraction as F
from itertools import combinations_with_replacement as ch
from collections import Counter
def plus(a,b):return tuple(x+y for x,y in zip(a,b))
def scale(c,v):return tuple(c*x for x in v)
def dot(v,w):return sum(x*y for x,y in zip(v,w))
J=range(5)
h=(3,4,5,6,1)
unit=[tuple(int(i==j) for j in J) for i in J]
crossover=[(0,0,0,0,0),unit[0],unit[1],unit[2],(0,0,0,0,0)]
polys=[p for k in range(3) for p in ch(J,k)]
def pay():
 # Every tracked count is a number of groups, except the fifth (single names).
 for i,j in ch(J,2):
    old=plus(unit[i],unit[j])
    new=plus(plus(crossover[i],crossover[j]),unit[3])
    # number of ordered slots not counting the factor (s−1)^−1
    rate={(i,j):(2 if i!=j else 1)*h[i]*h[j]}
    if i==j: rate[(i,)]=-h[i]**2
    yield old,new,rate
 for i in range(4):
    yield unit[i],plus(unit[3],scale(h[i]-2,unit[4])),{(i,):h[i]*(h[i]-1)}

def shift(p,X):
 q={():1}
 for i in p:
    v=Counter()
    for t,c in q.items():
        v[t+(i,)]+=c
        v[t]+=c*X[i]
    q=dict(v)
 return q
def sub(p,q):
 z=Counter(p)
 z.subtract(q)
 return z
def mult(p,q):
 z=Counter()
 for i,c in p.items():
    for j,b in q.items():z[tuple(sorted(i+j))]+=b*c
 return z
def evaluate(q,x):
 from math import prod
 return sum(c*prod(x[i] for i in t) for t,c in q.items())
def add(p,q):
 z=Counter(p); z.update(q); return z
def aff(a,b=1):return {():a,**{(i,):b*h[i] for i in J}}
def system(k=F(51,280),offset=1,extra=1):
 R=mult(aff(extra*6,6),mult(aff(7),aff(offset+k,k)))
 tests=[]
 for p in polys:
    base={p:1}
    d=mult(aff(4,8),base)
    row={}
    for i,(old,new,rate) in enumerate(pay()):
        safe=sub(shift(p,new),shift(p,old))
        for t,c in safe.items():row[(i,t)]=c
        d=sub(d,mult(rate,sub(shift(p,subvec(new,old)),base)))
    for t,c in d.items():row[(-1,t)]=c
    tests.append(row)
 return tests,{(-1,t):c for t,c in R.items()}
def subvec(u,v):return plus(u,scale(-1,v))
X0=(0,0,1,4,0)

V=[F(x,100000) for x in (
 1592976,1449013,2413984,3199064,3904433,624576,
 509957,1786495,2451688,3068578,543735,
 1570205,4316467,5406726,959158,2968798,7440441,
 1320865,4662946,1656301,147223)]
def value(x):
    return dot(V,[evaluate({p:1},x) for p in polys])

def check():
    assert (F(9,25)+F(6,7)*F(43,100))/4==F(51,280)
    assert len(V)==len(polys) and min(V)>0
    M,R=system()
    idx=set.union(set(R),*(set(q) for q in M))
    slack={k:dot(V,[q.get(k,0) for q in M])-R.get(k,0) for k in idx}
    assert min(slack.values())>=0
    print('drift and increase tests, nonzero drift terms',len(idx),sum(slack[k]>0 for k in idx if k[0]==-1))
    print('initial',value(X0),'extra',7*value(X0)/55062)
    assert value(X0)<1278
    assert 7*value(X0)/55062<F(163,1000)

if __name__=='__main__':check()
