from faith import *
from itertools import product
def K3(p,q,r):
    A=list(range(p)); B=list(range(p,p+q)); C=list(range(p+q,p+q+r))
    return [tuple(sorted(t)) for t in product(A,B,C)], p+q+r, (A,B,C)
for (p,q,r) in [(2,2,2),(2,2,3),(3,3,3),(2,3,4),(4,4,4)]:
    K,n,parts=K3(p,q,r)
    ok,bad=faithful(K,n)
    si=self_implying(K,n)
    St=states(K,n)
    print((p,q,r),'knots',len(K),'states',len(St),'faithful',ok,bad[:3],'self-implying knots',len(si))
    # minus one triple
    K2=K[1:]
    ok2,bad2=faithful(K2,n); print('   minus one knot faithful',ok2,bad2[:2])
    # maximal? try adding each non-knot triple
    Ks=set(K); addable=[]
    for t in combinations(range(n),3):
        if t in Ks: continue
        ok3,_=faithful(K+[t],n)
        if ok3: addable.append(t)
    print('   triples addable keeping faithful:',len(addable), addable[:3])
