import numpy as np
def line_knots(L):
    K = []
    for i in range(L-1):
        a,b,c = 3*i, 3*i+1, 3*i+2; A,B,C = 3*i+3, 3*i+4, 3*i+5
        K += [(b,B,C),(c,A,C),(a,A,B)]
    return K
for L in range(2, 8):
    n = 3*L; S = np.arange(1<<n, dtype=np.int64); ok = np.ones(len(S), bool)
    for a,b,c in line_knots(L):
        x=(S>>a)&1; y=(S>>b)&1; z=(S>>c)&1; ok &= ~((x==y)&(y==z))
    print('blocks', L, 'names', n, 'states', int(ok.sum()), '3^L-1 =', 3**L-1, '3^(L+1)-1 =', 3**(L+1)-1)
