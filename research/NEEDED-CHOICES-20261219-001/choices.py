"""All local sign lists and exact product counts for the two versions of the matching."""
from itertools import combinations, product
from math import log2
from functools import cache
import json, sys

def bit(w,i):
    return w>>i & 1

def triple(a,b,c):
    return 1^a^b^c

def opening(w,n):
    a,b,c,d,e,*other=[bit(w,i) for i in range(n)]
    if n==7:
        x,y=other
    else:
        if all(other[:3]) or all(other[3:]):
            return None
        x=triple(*other[:3])
        y=triple(*other[3:])
    return a,b,c,d,e,x,y

def signs(w,n,within):
    data=opening(w,n)
    if data is None:
        return None
    p,q,r,s,d,x,y=data
    if (p and q and (x or not within)) or (r and s and (y or not within)):
        return None
    u,v=p^q^x,r^s^y
    if d and (not (u or v) if within else u==v):
        return None
    return 1^u^v^d

def xor_support(T,i):
    return {w:h for w,h in T.items() if (w^i) in T}

def masks(T,n):
    # The two across flips induce the same sign change. Within acts as identity.
    return xor_support(T, (1<<5)+(1<<(6 if n==7 else 8)))

def local(n,within):
    T={w:signs(w,n,within) for w in range(1<<n) if signs(w,n,within) is not None}
    assert all(h==1^(w.bit_count()%2) for w,h in T.items())
    for length in [1,2]:
        for c in combinations(range(n),length):
            m=sum(1<<j for j in c)
            assert xor_support(T,m)
    W=[sum(30**(n-w.bit_count())*32**w.bit_count() for w,h in T.items() if h==b)
       for b in range(2)]
    return T,W

def parity_count(X,Y):
    return [X[0]*Y[a]+X[1]*Y[1-a] for a in range(2)]

def weight(X,Y,m,k):
    W=[1,0]
    for j in range(k):
        W=parity_count(W,Y if j<m else X)
    return W[1]

def check(n,sizes):
    C,A=local(n,False)
    W,B=local(n,True)
    assert C.items()<W.items() and masks(C,n)==masks(W,n) and len(masks(C,n))>0
    assert A[0]<B[0] and A[1]<B[1]
    def read(T):
        return {(h,bit(w,4)) for w,h in T.items()}
    expected={(0,0),(1,0),(1,1)}
    assert read(C)==read(masks(C,n))==expected
    assert read(W)==expected|{(0,1)}
    assert any(bit(w,4) and h==0 for w,h in W.items() if w not in masks(W,n))
    # Operate on actual supported bits. No formula for final trial in this loop.
    opts={(inside,erase):read(masks(t,n) if erase else t) for inside,t in enumerate((C,W)) for erase in (0,1)}
    out={'sign_counts':[len(C),len(W),len(masks(C,n))],'word_counts_by_input':[A,B]}
    for k in sizes:
        rows=set()
        for z in range(1<<(k-1)):
            row=[]
            for f in range(1<<(k-1)):
                poss={0}
                for j in range(k-1):
                    poss={total^b for total in poss for b,d in opts[bit(z,j),bit(f,j)] if d}
                assert poss and any((b^1,d) in opts[0,0] for b in poss for d in (0,1))
                row.append(int(any((b^1,1) in opts[0,0] for b in poss)))
                assert row[-1]==bool(z & ~f)
            rows.add(tuple(row))
        assert len(rows)==1<<(k-1)
        N=[weight(A,B,m,k) for m in range(k)]
        assert all(a<b for a,b in zip(N,N[1:]))
        R=(62**(n*k)-(-2)**(n*k))//2
        assert R>N[-1]
        out[k]={'distinct_rows':len(rows),'distinct_unmarked_counts':len(set(N)),
                'main_first_last':[N[0],N[-1]],
                'deficit_mixed_total_first_last':[log2(R/x) for x in (N[0],N[-1])],
                'D_sign_loss_bits':-log2(1-2**(-k)),
                'D_word_loss_bits':-log2(1-(32/62)**k)}
    return out

if __name__=='__main__':
    pilot='--pilot' in sys.argv
    print(json.dumps({n:check(n,[2] if pilot else [2,4,6,8]) for n in ([7] if pilot else [7,11])},indent=2))
