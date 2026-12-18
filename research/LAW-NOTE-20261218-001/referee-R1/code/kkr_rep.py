# Is the arity-6 even delta-matroid of Kazda-Kolmogorov-Rolinek (Appendix A, Lemma 60) Pfaffian-representable over Q?
from fractions import Fraction as F
from itertools import combinations
rows = """000000 100100 011000 001100 001010 000101 001001 010001 100010 011011 100111 110011 110101 111010 001111
101101 101011 111100 111111""".split()
M = {frozenset(i+1 for i,c in enumerate(r) if c=='1') for r in rows}
assert len(M) == 19
def pf(A, S):
    S = sorted(S)
    if not S: return F(1)
    if len(S) % 2: return F(0)
    i = S[0]; tot = F(0)
    for k, j in enumerate(S[1:]):
        if A[i][j]:
            tot += (-1)**k * A[i][j] * pf(A, [t for t in S[1:] if t != j])
    return tot
n = 6
A = [[F(0)]*(n+1) for _ in range(n+1)]
vals = {(1,4):1,(3,4):1,(3,5):1,(1,5):1,(2,3):1,(2,6):1,(4,6):-1,(3,6):1}
for (i,j),v in vals.items(): A[i][j]=F(v); A[j][i]=F(-v)
supp = {frozenset(S) for r in range(0,7) for S in combinations(range(1,7), r) if pf(A, S) != 0}
print('support == KKR M:', supp == M, len(supp))
# exchange (delta-matroid) sanity check on M
ok = all(any((f ^ {x, y}) in M for y in (f ^ g)) for f in M for g in M for x in (f ^ g))
print('M satisfies symmetric exchange:', ok)
