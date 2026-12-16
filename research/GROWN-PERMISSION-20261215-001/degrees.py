"""Exact two-payment probabilities from the five component predicates. Python 3."""
from itertools import combinations_with_replacement, product
from fractions import Fraction as F
from math import comb, prod
import sys

sizes = {"AB": (3, 5, 6), "AA": (2, 6, 6), "BB": (4, 4, 6),
         "R0": (6, 6, 6, 6), "R1": (4, 6, 6, 6)}
left = {"AA": 139, "R0": 1, "R1": 137}
right = {"AB": 27, "BB": 112, "R0": 1, "R1": 137}


def missing(t, w):
    if sum(w) % 2 != int(t.startswith("R")):
        return False
    mix = [0 < x < n for x,n in zip(w,sizes[t])]
    if t in ("AA", "BB") and w[2] % 2 == 0:
        mix[int(t=="BB")] = True
    return all(mix)


def permitted_weights(t, i, j):
    # z counts the ones of each surviving group. Find both required fillings.
    r = [n-(k==i)-(k==j) for k,n in enumerate(sizes[t])]
    exterior = set()
    for z in product(*(range(n+1) for n in r)):
        parity = (sum(z) + t.startswith("R")) % 2
        for a in (0,1):
            w = list(z)
            w[i] += a
            w[j] += a ^ parity
            if not missing(t,w):
                break
        else:
            exterior.add(z)
    assert exterior
    return r,exterior


def audit(t, i, j):
    r,X = permitted_weights(t,i,j)
    has = [False]*len(r)
    def changed(z,k,step):
        return tuple(v+step*(k==l) for l,v in enumerate(z))
    for k,n in enumerate(r):
        if n==0:
            continue
        # Exactly one survivor letter reverses along with a fixed fresh one.
        has[k] = any(changed(z,k,1) in X for z in X)
        # Check for a partner of every survivor even without a fresh offer.
        if not has[k]:
            same = n>=2 and any(0<z[k]<n for z in X)
            other = any(changed(changed(z,k,1),l,d) in X
                        for l in range(len(r)) if l!=k for d in (-1,1) for z in X)
            assert same or other
    d = 5 + sum(n for n,ok in zip(r,has) if ok)
    # Check that no survivor outside the fresh component meets one inside it.
    for k,n in enumerate(r):
        if not n or has[k]:
            continue
        for l,ok in enumerate(has):
            if ok:
                assert not any(changed(changed(z,k,1),l,a) in X for a in (-1,1) for z in X)
    # Any two old members in this component can meet. When they share a
    # supplying group, exchange opposite letters at an intermediate weight.
    for k,l in combinations_with_replacement([b for b,v in enumerate(has) if v],2):
        if k==l:
            if r[k]>1:
                assert any(0<z[k]<r[k] or changed(z,k,2) in X for z in X)
        else:
            assert any(changed(changed(z,k,1),l,a) in X for a in (-1,1) for z in X)
    a,b=sizes[t][i],sizes[t][j]
    return (comb(a,2) if i==j else a*b),d


def main():
    if sys.argv[1:]==['pilot']:
        print("R0, internal", audit("R0",0,0))
        return
    h={}
    for t,ns in sizes.items():
        tab=[(i,j,*audit(t,i,j)) for i,j in combinations_with_replacement(range(len(ns)),2)]
        assert sum(m for i,j,m,d in tab)==comb(sum(ns),2)
        h[t]=sum(F(m,d) for i,j,m,d in tab)/comb(sum(ns),2)
        print(t, "pairs and fresh degrees", [(m,d) for i,j,m,d in tab], "average",h[t])
    D=[]
    for counts in (left,right):
        N=sum(n*sum(sizes[t]) for t,n in counts.items())
        assert N==4984
        terms={t:F(n*sum(sizes[t]),N)*h[t] for t,n in counts.items()}
        double=F(30,N+4)*sum(terms.values())
        single=F(12,N+4)-2*double
        assert min(1-single-double,single,double)>=0
        print("two",double,float(double),"one",single,"zero",1-single-double)
        D.append(double)
    delta=F(14*30,4984*4988)*(139*h["AA"]-27*h["AB"]-112*h["BB"])
    assert D[0]-D[1]==delta
    print("left less right",delta,float(delta))


if __name__=="__main__":
    main()
