"""Free mixed six through four private payments. A pattern records mixedness and parity."""
from itertools import product,combinations_with_replacement
from math import comb
from collections import Counter
import json,sys
# 0 all zero, 1 all one, 2 mixed even, 3 mixed odd
def ranges(k):
    return (0,) if k==0 else (0,1) if k==1 else (0,1,3) if k==2 else (0,1,2,3)
def extend(k,t,b):
    if not k:return b
    if t==b:return t
    return 2+((t if t>=2 else t*k)^b)%2
def parity(k,t):return (t if t>=2 else t*k)%2
def pay(ns,old,a,b):
    left=list(ns)
    left[a]-=1;left[b]-=1
    out=set()
    for row in product(*map(ranges,left)):
        for total in (0,1):
            for x in (0,1):
                rr=list(row)
                rr[a]=extend(left[a],rr[a],x)
                rr[b]=extend(left[b]+(a==b),rr[b],x^total)
                if tuple(rr) not in old:break
            else:out.add(row+(3-total,))
    return tuple(left)+(6,),out
def status(ns,old):
    both={sum(parity(n,t) for n,t in zip(ns,row))%2 for row in old}
    if len(both)<2:return 0
    active=0
    for i,k in enumerate(ns):
        if not k:continue
        l=list(ns);l[i]-=1
        for row in product(*map(ranges,l)):
            if all(row[:i]+(extend(k-1,row[i],x),)+row[i+1:] in old for x in (0,1)):
                active+=k
                break
    return active
def calc(pilot):
    states=[((6,),{(2,),(3,)},1)]
    counts={}
    for step in range(1,(3 if pilot else 4)+1):
        nxt=[]
        counter=Counter()
        worst=0
        for ns,old,m in states:
            failed=0
            for i,j in combinations_with_replacement(range(len(ns)),2):
                w=(comb(ns[i],2) if i==j else ns[i]*ns[j])*m
                if not w:continue
                nn,O=pay(ns,old,i,j)
                a=status(nn,O)
                counter[a]+=w
                if not a:failed+=w//m
                if step==1:assert len(O)==6
                if a==sum(nn):nxt.append((nn,O,w))
            worst=max(worst,failed)
        states=nxt
        counts[step]=dict(totals_by_active_size=dict(counter),worst_failed=worst)
    return counts
if __name__=='__main__':print(json.dumps(calc('--pilot' in sys.argv)))
