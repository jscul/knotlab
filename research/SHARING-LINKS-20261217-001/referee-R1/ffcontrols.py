"""Negative controls for ffcheck: (a) a base word that is not missing; (b) node matrices with no zeros imposed;
(c) a perturbed glued matrix.  Each must FAIL to reproduce the table; also times the exhaustive pass."""
import time, random, numpy as np
import rlib
from rlib import law, replay, living, bitmap, law_net, coupled, schur_all, pf_all_vec, P1
pairs = [(1, 2), (3, 9), (4, 10)]
rng = random.Random(3)
h = replay(pairs); names = living(h); n = len(names); net = law_net(pairs, h)
bm = bitmap(h, names).astype(bool)
t = time.time()
# a genuine base
w = {}; node = h
while node > 1:
    i, a, b = law.nodes[node]; c = 0 if a else 1; w[i] = c; node = b if c else a
M, ext, internal = coupled(net, w, rng, P1)
C = schur_all(M, ext, internal, P1); order = [net.ext.index(x) for x in names]; C = C[np.ix_(order, order)]
base = sum(w[x] << k for k, x in enumerate(names))
pf = pf_all_vec(C, n, P1)
sup = np.zeros(1 << n, bool); sup[np.nonzero(pf)[0] ^ base] = True
print('genuine: equal', (sup == bm).all(), 'support', sup.sum(), 'words', bm.sum(), '%.2fs' % (time.time() - t))
# (a) shift by a non-missing word
nm = int(np.nonzero(~bm)[0][5])
sup2 = np.zeros(1 << n, bool); sup2[np.nonzero(pf)[0] ^ nm] = True
print('(a) base not missing: equal', (sup2 == bm).all(), 'overlap', (sup2 & bm).sum())
# (b) no zeros at any node
orig = rlib.node_matrix
rlib.node_matrix = lambda pl, zeros, rng_, p, tries=50: orig(pl, set(), rng_, p)
M2, ext2, int2 = coupled(net, w, rng, P1)
C2 = schur_all(M2, ext2, int2, P1)[np.ix_(order, order)]
pf2 = pf_all_vec(C2, n, P1)
sup3 = np.zeros(1 << n, bool); sup3[np.nonzero(pf2)[0] ^ base] = True
print('(b) no zeros imposed: equal', (sup3 == bm).all(), 'support', sup3.sum())
rlib.node_matrix = orig
# (c) perturb one entry of C
C3 = C.copy(); C3[0, 5] = (C3[0, 5] + 1) % P1; C3[5, 0] = (-C3[0, 5]) % P1
pf3 = pf_all_vec(C3, n, P1)
sup4 = np.zeros(1 << n, bool); sup4[np.nonzero(pf3)[0] ^ base] = True
print('(c) one entry perturbed: equal', (sup4 == bm).all(), 'support', sup4.sum())
