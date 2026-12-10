"""C2: the pure closure against SAT on random seed sets (every block: rays, middle blocks, meetings' inner blocks).
Usage: closure_check.py W NSETS SEED OUT.json [variant]"""
import json, random, sys, time
from medium import Medium, forbidden
VARIANTS = {
    'bounce': {},
    'Hdirect_DRmiddle': {'double': ('D', 'R')},          # the advisor's control: H linked directly, middle blocks on D and R
}
if __name__ == '__main__':
    W, N, seed = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]); var = sys.argv[5] if len(sys.argv) > 5 else 'bounce'
    M = Medium(W, **VARIANTS[var]); rng = random.Random(seed); t0 = time.time()
    rays = [k for k in M.blocks if isinstance(k[0], str)]
    mism = []
    for n in range(N):
        seeds = rng.sample(rays, rng.randint(1, 5))
        F = M.closure(seeds); S = forbidden(M, seeds)
        if F != S: mism.append({'seeds': seeds, 'closure_not_sat': sorted(map(str, F - S))[:10], 'sat_not_closure': sorted(map(str, S - F))[:10]})
    res = {'W': W, 'sets': N, 'variant': var, 'balanced': M.balanced(), 'blocks': len(M.blocks), 'mismatches': len(mism), 'examples': mism[:5], 'secs': round(time.time() - t0, 1)}
    json.dump(res, open(sys.argv[4], 'w'), indent=1); print(json.dumps({k: v for k, v in res.items() if k != 'examples'}))
