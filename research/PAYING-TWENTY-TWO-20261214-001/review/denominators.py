"""Count centered trees and placements of terminal sixes without listing the trees."""
from collections import Counter
from itertools import combinations
from math import comb

C,P,Q=range(3)


def permits(parent,child):
    return parent != child or parent == C


def at_site(size,kind,half,branches,mode,parent):
    # Restrict parts to half at a whole-tree center. At a planted root any
    # smaller available branch is permitted, with the other side already attached.
    states=Counter({(0,0,0,0):1})
    choices=Counter()
    for (width,subkind,helpers),count in branches.items():
        if width<=half and permits(kind,subkind) and not (kind==Q and width%2):
            choices[width,helpers]+=count
    for (width,h),colors in sorted(choices.items()):
        after=states.copy()
        for (used,degree,odd,helpers),ways in states.items():
            for k in range(1,(size-used)//width+1):
                key=used+k*width,degree+k,odd+k*(width%2),helpers+k*h
                after[key]+=ways*comb(colors+k-1,k)
        states=after
    result=Counter()
    for (used,degree,odd,helpers),ways in states.items():
        direct=size-used
        degree+=int(parent)
        odd+=int(parent)*(size%2)
        arity=direct+degree
        changing=direct+odd
        if arity<3:
            continue
        if kind==Q and (direct or odd):
            continue
        if kind==C and (direct+2*degree+odd>8 or (arity==3 and changing)):
            continue
        if kind==C and mode!="raw" and changing==2:
            continue
        if kind==C and mode=="contract" and arity==3:
            continue
        result[helpers+int(kind==C and direct==6 and degree==1)]+=ways
    return result


def count(size,mode):
    kinds=(C,P,Q) if mode=="contract" else (C,P)
    b={}
    for w in range(2,size//2+1):
        for k in kinds:
            for h,n in at_site(w,k,w-1,b,mode,True).items():
                b[w,k,h]=n
    center=Counter()
    for k in kinds:
        center+=at_site(size,k,size//2,b,mode,False)
    halves=[(k,h,n) for (s,k,h),n in b.items() if 2*s==size]
    # Nonisomorphic halves give two centered encodings, even when they have
    # the same kind and helper count. Equal halves give only one.
    for k,h,n in halves:
        if permits(k,k):
            center[2*h]-=comb(n,2)
    for (k,h,n),(q,j,m) in combinations(halves,2):
        if permits(k,q):
            center[h+j]-=n*m
    assert all(n>=0 for n in center.values())
    return +center


if __name__=="__main__":
    for s in range(6,23,2):
        for mode in ("raw","normalized","contract"):
            counts=count(s,mode)
            total=sum(counts.values())
            marks=sum(h*n for h,n in counts.items())
            print(s,mode,total,marks,dict(sorted(counts.items())))
