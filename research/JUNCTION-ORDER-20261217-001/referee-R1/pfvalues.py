"""Does block rank r of the glued matrix (all-ones at the block) mean rank 2^r for the table of the matrix's own
principal Pfaffian values across the pairing?  Names re-listed side by side so that no reordering sign enters.
State (1,2),(3,4),(9,15), construction (B) of glue.py, cyclic order 0,1,2,3, seed 11."""
import json, random
import numpy as np
import rlib
from glue import rlib_glued, P
from rlaw import System


def rank_mod_np(M, p=P):
    A = (M % p).astype(np.int64)
    r = 0
    rows, cols = A.shape
    for c in range(cols):
        nz = np.nonzero(A[r:, c])[0]
        if len(nz) == 0:
            continue
        i = r + nz[0]
        A[[r, i]] = A[[i, r]]
        inv = pow(int(A[r, c]), p - 2, p)
        A[r] = (A[r] * inv) % p
        f = A[:, c].copy(); f[r] = 0
        nzr = np.nonzero(f)[0]
        if len(nzr):
            A[nzr] = (A[nzr] - (f[nzr, None] * A[r][None, :]) % p) % p
        r += 1
        if r == rows:
            break
    return r


pairs = [(1, 2), (3, 4), (9, 15)]
S = System(pairs)
C, base, names, brules = rlib_glued(pairs, (0, 1, 2, 3), random.Random(11))
n = len(names)
pos = {x: k for k, x in enumerate(names)}
out = {}
for G in [(0, 1), (0, 2), (0, 3)]:
    Lside = [pos[x] for v in G for x in S.living[v]]
    Rside = [k for k in range(n) if k not in Lside]
    order = Lside + Rside
    Cr = C[np.ix_(order, order)]
    pf = rlib.pf_all_vec(Cr, n, P)
    nl = len(Lside)
    T = pf.reshape(1 << (n - nl), 1 << nl).T        # rows: subsets of the L side (low bits), cols: R side
    blk = rank_mod_np(C[np.ix_(Lside, Rside)])
    out['%d%d|rest' % G] = dict(block_rank=int(blk), pfaffian_value_table_rank=int(rank_mod_np(T)))
print(json.dumps(out))
