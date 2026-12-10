"""Negative control for the certificate reader: with seed knots on H(0,0), D(0,0), V(1,0) the uncertified block triples
in a 3 x 3 core must be exactly the closure's blocks there (forbidden blocks cannot be certified)."""
import json
import r_faith
from r_faith import status_cnf, cover_check, part_of, site_of
from r_medium import Med
L, MG, T = 3, 1, 8
M = Med(range(-MG, L + MG), range(-MG, L + T), all_middles=True)
r_faith.part_of_v.update({v: part_of(k) for k, v in M.var.items()})
seeds = [('H', 0, 0), ('D', 0, 0), ('V', 1, 0)]
cl, e = status_cnf(M)
cl = [list(t) for t in M.K] + [[-t[0], -t[1], -t[2]] for t in M.K] + cl
cl += [list(M.blk[x]) for x in seeds] + [[-a for a in M.blk[x]] for x in seeds]
core = {v for k, v in M.var.items() if 0 <= site_of(k)[0] < L and 0 <= site_of(k)[1] < L}
imp, info = cover_check(M, cl, len(M.var) + len(e), core, nrand=100, label='negative control')
blocks = {tuple(sorted(t)): k for k, t in M.blk.items()}
unc_blocks = sorted(str(blocks[tuple(sorted(t))]) for t in imp if tuple(sorted(t)) in blocks)
F = {k for k in M.closure(seeds) if all(x in core for x in M.blk[k])}
info['uncertified_total'] = len(imp); info['uncertified_block_triples'] = len(unc_blocks)
info['closure_blocks_in_core'] = len(F); info['equal'] = set(unc_blocks) == {str(k) for k in F} - {str(s) for s in seeds}
print(json.dumps(info)); print(unc_blocks)
