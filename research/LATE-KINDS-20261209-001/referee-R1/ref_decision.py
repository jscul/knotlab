"""Referee R1: recompute rho(N, r), the primary slope, its bootstrap and the verdict rule from the stored reads.

Own code; reads out/read_*.json as data and recomputes the held-pair denominators from the histories.
Usage (repo root): .venv/bin/python -B research/LATE-KINDS-20261209-001/referee-R1/ref_decision.py
"""
from itertools import combinations
from pathlib import Path
import glob
import gzip
import json
import math
import random

import numpy as np

D = Path('research/LATE-KINDS-20261209-001')
OUT = D / 'referee-R1'
GAMMA = 0.32
TARGETS = {'0 (self-similar)': 0.0, 'gamma-1 (first names)': GAMMA - 1, '-1 (start)': -1.0}


def stage_at(h, N):
    kn = [tuple(sorted(k)) for k in h['start']] + [tuple(sorted(k)) for k in h['accepted']]
    for i, k in enumerate(kn):
        if k[2] >= N:
            return kn[:i]
    return None


def load(sample, arm='A'):
    rows = {}
    for f in sorted(glob.glob(str(D / f'out/read_{sample}_{arm}_*.json'))):
        r = json.load(open(f))
        rows[r['seed']] = r
    return rows


def late_parities(rd, N, r, oriented=False):
    thr = math.ceil(N / r)
    out = set()
    for x in rd['kinds']:
        if x['family'] != 'held' or min(x['set']) < thr:
            continue
        pr = tuple(x['pair']) if (oriented and x['class'] == 'neq') else tuple(sorted(x['pair']))
        out.add((pr, x['class']))
    return out


def held_above(kn, N, r):
    thr = math.ceil(N / r)
    return len({p for k in kn for p in combinations(k, 2) if p[0] >= thr})


def slope(xs, ys):
    x = np.log(xs); y = np.log(ys)
    x = x - x.mean()
    return float((x * (y - y.mean())).sum() / (x * x).sum())


def main():
    big, small = load('big'), load('small')
    res = {'histories': {'big': len(big), 'small': len(small)}}
    # per-history numerators and my own denominators
    per = {}   # (sample, seed, N, r) -> (num, den, num_oriented)
    den_mismatch = []
    for sample, rows in (('big', big), ('small', small)):
        for sd, r in rows.items():
            h = json.loads(gzip.decompress((D / f'histories/A_{sd}.json.gz').read_bytes()))
            for N in (150, 300, 600, 1200):
                rd = r['reads'].get(str(N))
                if rd is None:
                    continue
                kn = stage_at(h, N)
                assert len(kn) == rd['knots'], (sd, N, len(kn), rd['knots'])
                for rr in (16, 8, 4):
                    den = held_above(kn, N, rr)
                    if den != rd['density'][str(rr)]['held']:
                        den_mismatch.append([sample, sd, N, rr, den, rd['density'][str(rr)]['held']])
                    per[(sample, sd, N, rr)] = (len(late_parities(rd, N, rr)), den,
                                                len(late_parities(rd, N, rr, oriented=True)))
    res['denominator_mismatches'] = den_mismatch

    def rho(keys, idx=0):
        num = sum(per[k][idx] for k in keys); den = sum(per[k][1] for k in keys)
        return num / den if den else float('nan'), num, den

    table = {}
    for N in (150, 300, 600, 1200):
        for rr in (16, 8, 4):
            kb = [k for k in per if k[0] == 'big' and k[2] == N and k[3] == rr]
            ks = [k for k in per if k[0] == 'small' and k[2] == N and k[3] == rr]
            rb = rho(kb)
            rp = rho(kb + ks)
            table[f'{N} {rr}'] = {'big': {'rho': rb[0], 'late pinned parities': rb[1], 'held pairs': rb[2],
                                          'histories holding': sum(1 for k in kb if per[k][0]),
                                          'oriented count': sum(per[k][2] for k in kb)},
                                  'pooled': {'rho': rp[0], 'late pinned parities': rp[1], 'held pairs': rp[2],
                                             'histories': len(kb) + len(ks)}}
    res['rho'] = table

    seeds = sorted(big)
    rng = random.Random(0)
    dec = {}
    for rr in (16, 8):
        for label, sizes in (('300-1200', (300, 600, 1200)), ('150-1200', (150, 300, 600, 1200))):
            def fn(sample_seeds):
                ys = []
                for N in sizes:
                    num = sum(per[('big', s, N, rr)][0] for s in sample_seeds)
                    den = sum(per[('big', s, N, rr)][1] for s in sample_seeds)
                    ys.append(num / den)
                if min(ys) <= 0:
                    return None
                return slope(sizes, ys)
            b = fn(seeds)
            vals, zero = [], 0
            for _ in range(2000):
                smp = [seeds[rng.randrange(len(seeds))] for _ in seeds]
                v = fn(smp)
                if v is None:
                    zero += 1
                else:
                    vals.append(v)
            vals.sort()
            lo, hi = np.percentile(vals, [2.5, 97.5])
            near = min(TARGETS, key=lambda k: abs(TARGETS[k] - b))
            jack = sorted(fn([s for s in seeds if s != d]) for d in seeds)
            # leave-out the history holding the most late parities at 1200
            top = max(seeds, key=lambda s: per[('big', s, 1200, rr)][0])
            dec[f'r={rr} {label}'] = {
                'slope': b, 'interval (percentile, draws with a zero cell dropped)': [lo, hi],
                'draws with a zero cell': zero, 'nearest': near,
                'distance to each': {k: abs(v - b) for k, v in TARGETS.items()},
                'excluded': [k for k, v in TARGETS.items() if not lo <= v <= hi],
                'jackknife range': [jack[0], jack[-1]],
                'drop top history': {'seed': top, 'slope': fn([s for s in seeds if s != top])},
                'counts per size (big)': {N: sum(per[('big', s, N, rr)][0] for s in seeds) for N in sizes},
                'histories holding per size': {N: sum(1 for s in seeds if per[('big', s, N, rr)][0]) for N in sizes}}
    res['decision'] = dec
    # what "bound to the start" would need: late count per history flat. Per-history late count growth 600 -> 1200
    for rr in (16, 8):
        c = {N: sum(per[('big', s, N, rr)][0] for s in seeds) for N in (300, 600, 1200)}
        res[f'late count growth r={rr}'] = c
    json.dump(res, open(OUT / 'ref_decision.json', 'w'), indent=1, default=str)
    print(json.dumps(res, indent=1, default=str))


if __name__ == '__main__':
    main()
