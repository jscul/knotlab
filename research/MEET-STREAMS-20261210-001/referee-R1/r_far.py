"""Referee R1, point 5 (far triples): with E empty (every ray and middle block 'not one-colour' in its sign frame), can
 (i) every single name take both values, with only its own site's statuses fixed;
 (ii) every pair of names in different parts, at sites s1 = (0,0) and s2 with |s2 - s1| <= 2 (L-infinity), be equal,
     with only the statuses of s1 and s2 fixed (links between s1 and s2 when adjacent; a two-step gap left free)?
Every such local solution combines with others at distance >= 3 into an endless state (report, combination lemma)."""
import json, itertools, random
from pysat.solvers import Solver
from r_medium import Med
from r_faith import status_cnf, part_of, site_of

def local(sites):
    M = Med(None, None, sites=sites, all_middles=True)
    cl, e = status_cnf(M, top_unsafe=False, force_N=True)
    cl = [list(t) for t in M.K] + [[-t[0], -t[1], -t[2]] for t in M.K] + cl
    return M, Solver(name='g4', bootstrap_with=cl)

out = {'singles_bad': [], 'pairs_checked': 0, 'pairs_bad': []}
for base in ((0, 0), (0, 1)):                         # both sign parities of the first site
    M, s = local([base])
    for k, v in M.var.items():
        for sg in (1, -1):
            if not s.solve(assumptions=[sg * v]): out['singles_bad'].append((str(k), sg))
    s.delete()
    for di, dj in itertools.product(range(-2, 3), repeat=2):
        s2 = (base[0] + di, base[1] + dj)
        sites = [base] if s2 == base else [base, s2]
        M, s = local(sites)
        names = [(k, v) for k, v in M.var.items() if site_of(k) == base]
        others = [(k, v) for k, v in M.var.items() if site_of(k) == s2]
        for (k1, v1), (k2, v2) in itertools.product(names, others):
            if part_of(k1) == part_of(k2) or (s2 == base and v1 >= v2): continue
            out['pairs_checked'] += 1
            if not (s.solve(assumptions=[v1, v2]) or s.solve(assumptions=[-v1, -v2])):
                out['pairs_bad'].append((str(k1), str(k2), (di, dj)))
        s.delete()
out['n_singles_bad'] = len(out['singles_bad']); out['n_pairs_bad'] = len(out['pairs_bad'])
print(json.dumps({k: out[k] for k in ('n_singles_bad', 'pairs_checked', 'n_pairs_bad')}))
print(json.dumps(out['pairs_bad'][:60]))
json.dump(out, open('out/far_local.json', 'w'), indent=1)
