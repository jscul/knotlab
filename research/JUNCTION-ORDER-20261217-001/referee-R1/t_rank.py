import random
from fractions import Fraction as Fr
from rlaw import rank_exact
def rk_frac(M):
    A=[[Fr(v) for v in r] for r in M]; r=0
    rows=len(A); cols=len(A[0])
    for c in range(cols):
        p=next((i for i in range(r,rows) if A[i][c]!=0),None)
        if p is None: continue
        A[r],A[p]=A[p],A[r]
        for i in range(rows):
            if i!=r and A[i][c]!=0:
                f=A[i][c]/A[r][c]; A[i]=[a-f*b for a,b in zip(A[i],A[r])]
        r+=1
    return r
rng=random.Random(1)
bad=0
for t in range(3000):
    m=rng.randint(1,9); n=rng.randint(1,9); k=rng.randint(0,min(m,n))
    U=[[rng.randint(-3,3) for _ in range(k)] for _ in range(m)]
    V=[[rng.randint(-3,3) for _ in range(n)] for _ in range(k)]
    M=[[sum(U[i][l]*V[l][j] for l in range(k)) for j in range(n)] for i in range(m)]
    if rng.random()<0.3:
        for i in range(m):
            if rng.random()<0.3: M[i]=[0]*n
    if rank_exact(M)!=rk_frac(M): bad+=1
print('mismatches', bad)
