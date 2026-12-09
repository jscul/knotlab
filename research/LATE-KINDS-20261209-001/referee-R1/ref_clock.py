"""Referee R1: the read-clock scaffold on the big law-A arm alone (the primary's histories), against the study's
births_clock (which pools the small arm at 150 and 300). Threshold s = names present after births(N) // r births.
Usage (repo root): .venv/bin/python -B research/LATE-KINDS-20261209-001/referee-R1/ref_clock.py
"""
import glob, gzip, json, math, random
from itertools import combinations
import numpy as np
D = 'research/LATE-KINDS-20261209-001'
per = {}
for f in sorted(glob.glob(f'{D}/out/read_big_A_*.json')):
    r = json.load(open(f)); sd = r['seed']
    h = json.loads(gzip.decompress(open(f'{D}/histories/A_{sd}.json.gz', 'rb').read()))
    acc = [tuple(sorted(k)) for k in h['accepted']]; start = [tuple(sorted(k)) for k in h['start']]
    for N in (150, 300, 600, 1200):
        rd = r['reads'][str(N)]
        kn = start + acc[:rd['births']]
        for rr in (16, 8):
            s = len({v for k in start + acc[:rd['births'] // rr] for v in k})
            num = len({(tuple(sorted(x['pair'])), x['class']) for x in rd['kinds'] if x['family'] == 'held' and min(x['set']) >= s})
            den = len({p for k in kn for p in combinations(k, 2) if p[0] >= s})
            per[(sd, N, rr)] = (num, den, s)
seeds = sorted({k[0] for k in per})
def slope(ss, rr, sizes=(300, 600, 1200)):
    ys = []
    for N in sizes:
        n = sum(per[(s, N, rr)][0] for s in ss); d = sum(per[(s, N, rr)][1] for s in ss)
        if n == 0: return None
        ys.append(math.log(n / d))
    x = np.log(sizes); x = x - x.mean(); y = np.array(ys)
    return float((x * (y - y.mean())).sum() / (x * x).sum())
for rr in (16, 8):
    b = slope(seeds, rr); rng = random.Random(0)
    v = sorted(x for x in (slope([seeds[rng.randrange(32)] for _ in seeds], rr) for _ in range(2000)) if x is not None)
    thr = {N: (min(per[(s, N, rr)][2] for s in seeds), max(per[(s, N, rr)][2] for s in seeds), math.ceil(N / rr)) for N in (300, 600, 1200)}
    cnt = {N: sum(per[(s, N, rr)][0] for s in seeds) for N in (300, 600, 1200)}
    print(rr, 'big-only births-clock slope', round(b, 3), 'interval', round(v[50], 3), round(v[1949], 3), 'draws', len(v),
          'thresholds (min, max, N/r)', thr, 'late counts', cnt)
