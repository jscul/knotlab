"""Node lemma, referee's own construction: every even set of p places except at most two given nonempty even sets
is the principal-Pfaffian support of a skew matrix (over GF(P1)); all types up to renaming, p <= PMAX."""
import sys, random, time
from rlib import node_matrix, P1, pf_all_vec, ppt, det_nz
import numpy as np

PMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 10
rng = random.Random(1217)
t0 = time.time()
cases = 0
for p in range(2, PMAX + 1):
    types = [()]
    for s in range(2, p + 1, 2):
        types.append(((1 << s) - 1,))
    for a in range(0, p + 1):
        for b in range(0, p + 1 - a):
            for c in range(b, p + 1 - a - b):
                if (a + b) % 2 or (a + c) % 2 or a + b < 2 or a + c < 2 or (b, c) == (0, 0):
                    continue
                z1 = (1 << (a + b)) - 1                     # places 0..a+b-1 ; overlap = first a
                z2 = ((1 << a) - 1) | (((1 << c) - 1) << (a + b))
                types.append((z1, z2))
    for zs in types:
        B = node_matrix(p, set(zs), rng, P1)
        cases += 1
    print('p=%d types so far %d (%.1fs)' % (p, cases, time.time() - t0), flush=True)

# sanity of the pivot identity on a random 6x6: det(B[S]) = det(A[S^X]) / det(A[X]) up to nonzero-ness
A = np.zeros((6, 6), dtype=np.int64)
for i in range(6):
    for j in range(i + 1, 6):
        v = rng.randrange(1, P1); A[i, j] = v; A[j, i] = (-v) % P1
B = ppt(A, [0, 1], P1)
pa, pb = pf_all_vec(A, 6, P1), pf_all_vec(B, 6, P1)
assert all((pb[m] == 0) == (pa[m ^ 3] == 0) for m in range(64))
print('pivot identity ok; total cases', cases)
