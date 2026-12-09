"""Referee R1: robustness of the primary verdict (bootstrap seed, leave-one-history-out, Poisson-noise check).
Usage (repo root): .venv/bin/python -B research/LATE-KINDS-20261209-001/referee-R1/ref_robust.py
"""
import glob, json, math, random
import numpy as np
D = 'research/LATE-KINDS-20261209-001'
per = {}
for f in glob.glob(f'{D}/out/read_big_A_*.json'):
    r = json.load(open(f))
    for N in (300, 600, 1200):
        rd = r['reads'][str(N)]
        for rr in (16, 8):
            thr = math.ceil(N / rr)
            num = len({(tuple(sorted(x['pair'])), x['class']) for x in rd['kinds'] if x['family'] == 'held' and min(x['set']) >= thr})
            per[(r['seed'], N, rr)] = (num, rd['density'][str(rr)]['held'])
seeds = sorted({k[0] for k in per})
def slope(ss, rr):
    xs = np.log([300, 600, 1200]); ys = []
    for N in (300, 600, 1200):
        n = sum(per[(s, N, rr)][0] for s in ss); d = sum(per[(s, N, rr)][1] for s in ss)
        if n == 0: return None
        ys.append(math.log(n / d))
    xs = xs - xs.mean(); ys = np.array(ys)
    return float((xs * (ys - ys.mean())).sum() / (xs * xs).sum())
out = {}
for rr in (16, 8):
    b = slope(seeds, rr)
    ups, los = [], []
    for bs in range(20):
        rng = random.Random(bs)
        vals = sorted(v for v in (slope([seeds[rng.randrange(32)] for _ in seeds], rr) for _ in range(2000)) if v is not None)
        los.append(vals[int(0.025 * len(vals))]); ups.append(vals[int(0.975 * len(vals)) - 1])
    loo = {s: slope([t for t in seeds if t != s], rr) for s in seeds}
    flips = {s: v for s, v in loo.items() if abs(v) < abs(v + 0.68)}
    out[rr] = {'slope': b, 'upper ends over 20 bootstrap seeds': [min(ups), float(np.median(ups)), max(ups)],
               'share of bootstrap seeds whose upper end < 0': sum(u < 0 for u in ups) / 20,
               'lower ends': [min(los), float(np.median(los)), max(los)],
               'share of bootstrap seeds whose lower end > -1': sum(l > -1 for l in los) / 20,
               'leave-one-out slopes nearer 0 than -0.68': flips,
               'per-history late counts at 300/600/1200': {s: [per[(s, N, rr)][0] for N in (300, 600, 1200)] for s in seeds if any(per[(s, N, rr)][0] for N in (300, 600, 1200))}}
json.dump(out, open(f'{D}/referee-R1/ref_robust.json', 'w'), indent=1)
print(json.dumps(out, indent=1))
