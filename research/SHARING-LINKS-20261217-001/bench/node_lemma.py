"""Every local table a rule of the law can have, twisted by one of its rows, is a Pfaffian support (exact check).

A rule node has p <= 8 places (its exposed letters and one bit per block it meets; each block uses at least one of the
rule's eight slots).  Its table is the even rows except zero and the mask m; twisted by a row r of the table it is every
even set except Z1 = r and Z2 = r xor m (one set when m = 0).  Up to renaming places this depends only on
(|Z1 - Z2|, |Z1 & Z2|, |Z2 - Z1|, p).  For every such case a rational skew matrix is built and its support checked over
every even subset.  Block nodes and E rules need every even set: the matrix with every entry above the diagonal equal to
one has every principal Pfaffian equal to one (checked here up to size 12).
"""
import sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fflib import support_matrix, pf_one

rng = random.Random(20261217)
cases = 0
for p in range(1, 9):
    for a in range(p + 1):
        for b in range(p + 1 - a):
            for c in range(p + 1 - a - b):
                z1 = a + b; z2 = b + c
                if z1 == 0 or z1 % 2 or z2 % 2:
                    continue
                if z2 == 0:          # r xor m = 0 means r = m, impossible for a row of the table
                    continue
                Z1 = sum(1 << k for k in range(0, a + b))            # places 0..a+b-1
                Z2 = sum(1 << k for k in range(a, a + b + c))        # places a..a+b+c-1
                zeros = {Z1, Z2}
                A = support_matrix(p, zeros, rng)                    # raises if none found; checks every even set
                cases += 1
print('rule-node cases checked:', cases)
for n in range(0, 13):
    J = [[(1 if i < j else -1 if i > j else 0) for j in range(n)] for i in range(n)]
    assert all(pf_one(J, [k for k in range(n) if m >> k & 1]) == 1 for m in range(1 << n) if bin(m).count('1') % 2 == 0)
print('all-ones skew matrix: every principal Pfaffian is 1 up to size 12')
