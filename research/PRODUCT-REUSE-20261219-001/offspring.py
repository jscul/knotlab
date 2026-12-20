"""Finite upper envelopes for crossings by one of the remaining originals."""
import json,sys
from collections import Counter
from fractions import Fraction
from math import comb
from time import perf_counter

SCALE=10**12
# Plain mixed groups 3..6, double with s remainder 6+s.
# A once-more internally paid group (12,13,14), 113 denotes two weak places.
def size(g):return g%100

def weak(g):return 3 if g==3 else 2 if g==113 else 0

def order(g):return {6:10,5:9,4:8,10:7,9:6,8:5,3:4,12:3,13:2,14:1,18:1,22:1,113:0}[g]

def single(g):
    if g<=6:return [(g,(g-1,) if g>3 else ())]
    if g<=10:
        s=g-6
        return [(s,(g-1,) if s>2 else ()),(6,(5,s) if s>2 else (5,))]
    return [(size(g),())]

def internal(g,level):
    n=size(g)
    if g<=6:return [(comb(g,2),(g+4,) if g>=4 else ())]
    if level>=3 and g==14:return [(91,(18,))]
    if level>=4 and g==18:return [(72,()),(81,(22,))]
    if level==1 or g>=12:return [(comb(n,2),())]
    s=g-6
    return [(15+comb(s,2),(g+4,)),(6*s,{2:(),3:(113,),4:(14,)}[s])]

initial=[(4,(6,)),(1,(6,)),(1,(6,5)),(3,(6,)),(3,(6,5))]

def solve(cap,horizons,level,mode):
    start=perf_counter()
    # states 0 and 1 are absorbing payoffs zero and one.
    pos={}; defs=[];queue=[]
    def add(r,S):
        if not S:return add(3,(6,)) if r==4 and mode!="first" else 1
        S=tuple(sorted(S,key=order,reverse=True)[:cap])
        key=(r,S)
        if key not in pos:
            pos[key]=2+len(queue)
            queue.append(key)
        return pos[key]
    targets=[add(*x) for x in initial]
    for r,S in queue:
        N=r+sum(map(size,S))
        loc=Counter()
        ext=Counter()
        if r>1:loc[add(1,S) if r==3 else 0]+=comb(r,2)
        ext[add(3,S+(6,)) if r==4 else 0]+=r
        for i,g in enumerate(S):
            other=S[:i]+S[i+1:]
            for w,ret in internal(g,level):
                loc[add(r,other+ret)]+=w
            for w,ret in single(g):
                ext[add(r,other+ret+(6,))]+=w
                if r==4:loc[add(3,other+ret+(6,))]+=4*w
            if r<4:
                bad=0 if other else weak(g)
                loc[1]+=r*bad
                loc[0]+=r*(size(g)-bad)
            for j in range(i):
                remain=other[:j]+other[j+1:]
                for n,L in single(g):
                    for m,R in single(S[j]):
                        loc[add(r,remain+L+R+(6,))]+=n*m
        assert sum(loc.values())==comb(N,2) and sum(ext.values())==N
        if level>=3 and N%2:loc.update(ext) # at least one unmonitored partner
        defs.append([(list(x.items()),sum(x.values())) for x in (loc,ext)])
    v=[0,SCALE]+[SCALE]*len(queue)
    out={}
    for step in range(1,max(horizons)+1):
        prev=v
        v=[0,SCALE]
        for model in defs:
            v.append(max((sum(prev[j]*w for j,w in terms)+d-1)//d for terms,d in model))
        if step in horizons:
            p=[v[j] for j in targets]
            p4,p1,p15,p3,p35=[Fraction(x,SCALE) for x in p]
            lo=Fraction(6,45)*(1+24*(1-p15))/91
            if mode=="full":
                lo+=Fraction(270,45*91)*Fraction(33,153)*(1-p1)
            double=0 if mode=="first" else Fraction(17,588)
            out[step]={'upper_scaled':p,'mean_max':str(1+double+p4-lo),'decimal':float(1+double+p4-lo)}
    print(len(queue),'states',round(perf_counter()-start,4),'seconds',file=sys.stderr)
    return {'cap':cap,'level':level,'states':len(queue),'scale':SCALE,'bounds':out}
if __name__=='__main__':
    mode=sys.argv[1]
    assert mode in ("first","race","full")
    cap,level,*times=map(int,sys.argv[2:])
    print(json.dumps(solve(cap,times,level,mode),indent=2))
