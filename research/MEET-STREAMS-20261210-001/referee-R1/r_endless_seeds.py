"""Referee R1, point 3: the exactness theorem read directly in the endless medium (not through windows).
Region = core [0, L) x [0, L) with margin 1 and T rows above; certificate states (status CNF + seed knots) extend to
endless states (extension lemma), so a core block one-colour in a certificate state is NOT forbidden by the endless
medium; the closure inside the region gives the blocks it does forbid. Usage: r_endless_seeds.py L T NSETS SEED"""
import sys, json, random, time
from pysat.solvers import Solver
from r_medium import Med
from r_faith import status_cnf, site_of
L, T, N, sd = (int(a) for a in sys.argv[1:5])
M = Med(range(-1, L + 1), range(-1, L + T), all_middles=True)
cl, e = status_cnf(M)
base = [list(t) for t in M.K] + [[-t[0], -t[1], -t[2]] for t in M.K] + cl
core_blocks = [k for k in M.blk if 0 <= k[1] < L and 0 <= k[2] < L] if True else []
core_blocks = [k for k in M.blk if (0 <= k[1] < L and 0 <= k[2] < L) if len(k) == 3] + [k for k in M.blk if len(k) == 4 and 0 <= k[1] < L and 0 <= k[2] < L]
rays_core = [k for k in core_blocks if len(k) == 3]
rng = random.Random(sd); t0 = time.time(); results = []
sets = [[('H', 0, 0), ('D', 0, 0), ('V', 1, 0)], [('H', 0, 0), ('D', 0, 0), ('V', 3, 0)]] + [rng.sample(rays_core, rng.randint(1, 6)) for _ in range(N)]
for seeds in sets:
    s = Solver(name='g4', bootstrap_with=base + [list(M.blk[x]) for x in seeds] + [[-a for a in M.blk[x]] for x in seeds])
    assert s.solve()
    seen = set(); notforb = set()
    def absorb(m):
        val = {abs(l): l > 0 for l in m}
        for k in core_blocks:
            if k not in seen:
                a, b, c = M.blk[k]
                if val[a] == val[b] == val[c]: seen.add(k)
    for k in core_blocks:
        if k in seen: continue
        a, b, c = M.blk[k]
        for sg in (1, -1):
            if s.solve(assumptions=[sg * a, sg * b, sg * c]): absorb(s.get_model()); break
    s.delete()
    F = M.closure(seeds) & set(core_blocks)
    cert_forb = set(core_blocks) - seen
    results.append({'seeds': list(map(str, seeds)), 'closure': len(F), 'uncertified': len(cert_forb), 'equal': F == cert_forb,
                    'closure_but_certified': sorted(map(str, F - cert_forb))[:8], 'uncertified_not_closure': sorted(map(str, cert_forb - F))[:8]})
out = {'L': L, 'T': T, 'sets': len(sets), 'blocks_read_per_set': len(core_blocks), 'all_equal': all(r['equal'] for r in results),
       'mismatching_sets': sum(not r['equal'] for r in results), 'first_two': results[:2], 'mismatches': [r for r in results if not r['equal']][:5], 'secs': round(time.time() - t0, 1)}
print(json.dumps({k: v for k, v in out.items() if k not in ('first_two',)}))
print(json.dumps(out['first_two'])[:1500])
json.dump(out, open(f'out/endless_seeds_{L}.json', 'w'), indent=1)
