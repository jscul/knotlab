"""Referee R1, point 4: pure closure vs SAT on random seed sets, every block read (rays, middles, inner blocks).
Usage: r_c2.py W NSETS SEED variant seedpool OUT.json
 seedpool: 'rays' (ray and middle blocks, the theorem's scope) or 'all' (inner blocks of meetings too, beyond the scope)."""
import sys, json, random, time
from r_medium import Med
VAR = {'bounce': dict(), 'Hdirect_DRmiddle': dict(middle=('D', 'R')), 'unbalanced': dict(middle=()),
       'D12': dict(dirs={'H': (1, 0), 'V': (0, 1), 'D': (1, 2), 'R': (1, -1)}, middle=('V',)),
       'D21': dict(dirs={'H': (1, 0), 'V': (0, 1), 'D': (2, 1), 'R': (1, -1)}, middle=('H',))}
if __name__ == '__main__':
    W, N, sd, var, pool, outp = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5], sys.argv[6]
    M = Med(range(W), range(W), **VAR[var]); rng = random.Random(sd); t0 = time.time()
    P = M.rays() if pool == 'rays' else list(M.blk)
    mism = []; sizes = []
    for n in range(N):
        seeds = rng.sample(P, rng.randint(1, 6))
        C = M.closure(seeds); S = M.forbidden(seeds)
        sizes.append(len(S))
        if C != S: mism.append({'seeds': list(map(str, seeds)), 'sat_not_closure': sorted(map(str, S - C))[:12], 'closure_not_sat': sorted(map(str, C - S))[:12]})
    res = {'W': W, 'sets': N, 'variant': var, 'pool': pool, 'balanced': M.sign() is not None, 'blocks': len(M.blk),
           'mismatches': len(mism), 'examples': mism[:6], 'mean_forbidden': sum(sizes) / N, 'max_forbidden': max(sizes), 'secs': round(time.time() - t0, 1)}
    json.dump(res, open(outp, 'w'), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != 'examples'})); print(json.dumps(mism[:2])[:3000])
