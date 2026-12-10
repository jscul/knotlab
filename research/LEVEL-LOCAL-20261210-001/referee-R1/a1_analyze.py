"""Referee: A1 from a grid of totals (mine, or the authors' stored outputs), with alternative separations of stage and filling.

Usage: a1_analyze.py mine|theirs ARM
"""
import sys, json, glob, random, statistics
from math import log2
import numpy as np
from scipy.stats import spearmanr

src, arm = sys.argv[1], sys.argv[2]
D = 'research/LEVEL-LOCAL-20261210-001'
SETS = (75, 100, 150, 300)
SIZES = (150, 300, 600, 1200)
grid = {}
if src == 'theirs':
    for f in glob.glob(f'{D}/out/a1_{arm}_*.json'):
        x = json.load(open(f)); tag = f"{arm}_{x['seed']}"
        g = grid.setdefault(tag, {})
        for N in SIZES:
            r = x['result'].get(str(N))
            for s in (75, 150):
                w = r and r['windows'].get(f'from {s}')
                g[(s, N)] = w['total'] if (w and not (arm == 'T')) else None
    for f in glob.glob(f'research/EMERGENT-RATE-20261210-001/out/win_{arm}_*.json'):
        x = json.load(open(f)); tag = f"{arm}_{x['seed']}"
        g = grid.setdefault(tag, {})
        for N in SIZES:
            r = x['reads'].get(str(N))
            for s in (100, 300):
                w = r and r['windows'].get(f'from {s}')
                g[(s, N)] = w['total'] if w else None
else:
    for f in glob.glob(f'{D}/referee-R1/a1_grid_{arm}*.json'):
        for tag, r in json.load(open(f)).items():
            g = grid.setdefault(tag, {})
            for N in SIZES:
                for s in SETS:
                    n = r.get(str(N)) and r[str(N)].get(f'from {s}')
                    g[(s, N)] = (16 - log2(n)) if n else None
tags = sorted(grid)
print(src, arm, 'histories', len(tags))
dbl = list(zip(SIZES, SIZES[1:]))


def cells(g, N1, N2):
    return {s: (g[(s, N1)], g[(s, N2)] - g[(s, N1)]) for s in SETS if g.get((s, N1)) is not None and g.get((s, N2)) is not None}


# 1. within-doubling Spearman, and whether starting bits are ordered as the sets' ages
for N1, N2 in dbl:
    rho, age_order = [], 0
    for t in tags:
        c = cells(grid[t], N1, N2)
        if len(c) >= 3:
            st = [c[s][0] for s in sorted(c)]; ga = [c[s][1] for s in sorted(c)]
            rho.append(spearmanr(st, ga).statistic)
            age_order += all(a > b for a, b in zip(st, st[1:]))
    if rho:
        print(f'{N1}->{N2}: Spearman(gain, starting bits) median {np.median(rho):.2f}, negative {sum(r < 0 for r in rho)}/{len(rho)};'
              f' starting bits strictly ordered by age (older holds more) on {age_order}/{len(rho)}')

# 2. the study's stage ratio (interpolation in the previous doubling)
def interp(pts, x):
    pts = sorted(pts)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= x <= x1 and x1 > x0:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return None


sr, why = [], []
for t in tags:
    own = cells(grid[t], 600, 1200).get(100); prev = cells(grid[t], 300, 600)
    if own and len(prev) >= 2:
        y = interp(list(prev.values()), own[0])
        if y:
            sr.append(own[1] / y)
        else:
            why.append(own[0] > max(v[0] for v in prev.values()))
rng = random.Random(1)
boot = sorted(statistics.median(rng.choices(sr, k=len(sr))) for _ in range(4000)) if sr else []
print(f'stage ratio (study rule): {len(sr)} histories, median {np.median(sr):.3f}, 95% {boot[100]:.3f}-{boot[3899]:.3f};'
      f' left out because the set from 100 at 600 lies above every set at 300: {sum(why)} of {len(why)}' if sr else 'no stage ratio')

# 3. matched pair built into A2b: names 150-165 over 600->1200 against names 100-115 over 300->600
pr, ds = [], []
for t in tags:
    g = grid[t]
    if None in (g.get((150, 600)), g.get((150, 1200)), g.get((100, 300)), g.get((100, 600))):
        continue
    ga = g[(150, 1200)] - g[(150, 600)]; gb = g[(100, 600)] - g[(100, 300)]
    pr.append(ga / gb); ds.append(g[(150, 600)] - g[(100, 300)])
if pr:
    boot = sorted(statistics.median(rng.choices(pr, k=len(pr))) for _ in range(4000))
    close = [p for p, d in zip(pr, ds) if abs(d) <= 0.5]
    lower = [p for p, d in zip(pr, ds) if d <= 0]
    print(f'matched pair (150-165 at 600->1200 over 100-115 at 300->600): {len(pr)} histories, median ratio {np.median(pr):.3f}'
          f' (95% {boot[100]:.3f}-{boot[3899]:.3f}); median starting-bit difference {np.median(ds):+.2f};'
          f' below 1 on {sum(p < 1 for p in pr)}; |diff|<=0.5: {len(close)} hist, median {np.median(close) if close else float("nan"):.3f};'
          f' set from 150 starting no higher: {len(lower)} hist, median {np.median(lower) if lower else float("nan"):.3f}')
# 3b. set from 300 at 600->1200 against set from 100 at 150->300 (both start near half a bit)
pr2, ds2 = [], []
for t in tags:
    g = grid[t]
    if None in (g.get((300, 600)), g.get((300, 1200)), g.get((100, 150)), g.get((100, 300))):
        continue
    pr2.append((g[(300, 1200)] - g[(300, 600)]) / (g[(100, 300)] - g[(100, 150)])); ds2.append(g[(300, 600)] - g[(100, 150)])
if pr2:
    print(f'matched pair (300-315 at 600->1200 over 100-115 at 150->300, two doublings apart): median ratio {np.median(pr2):.3f},'
          f' per doubling {np.median(pr2) ** 0.5:.3f}; median starting-bit difference {np.median(ds2):+.2f}; below 1 on {sum(p < 1 for p in pr2)}/{len(pr2)}')

# 4. one linear model over every cell: gain = a_history + b * starting bits + c * doubling index
X, y, H = [], [], []
for hi, t in enumerate(tags):
    for di, (N1, N2) in enumerate(dbl):
        for s, (st, ga) in cells(grid[t], N1, N2).items():
            X.append((st, di)); y.append(ga); H.append(hi)
X = np.array(X); y = np.array(y); H = np.array(H)
Z = np.zeros((len(y), len(tags)))
Z[np.arange(len(y)), H] = 1
A = np.column_stack([Z, X])
coef, *_ = np.linalg.lstsq(A, y, rcond=None)
b, c = coef[-2], coef[-1]
# the shrink of names 100-115 from 300->600 to 600->1200, split by the model
sh = []
for t in tags:
    g = grid[t]
    if None in (g.get((100, 300)), g.get((100, 600)), g.get((100, 1200))):
        continue
    sh.append(((g[(100, 1200)] - g[(100, 600)]) - (g[(100, 600)] - g[(100, 300)]), b * (g[(100, 600)] - g[(100, 300)])))
tot = np.mean([a for a, _ in sh]); fill = np.mean([f for _, f in sh])
print(f'linear model over {len(y)} cells with a constant per history: slope on starting bits {b:.3f}, per doubling {c:.3f};'
      f' names 100-115 last shrink {tot:.3f} bits = filling {fill:.3f} + stage {c:.3f} (+ rest {tot - fill - c:.3f})')
# leave-one-set-out robustness of the doubling coefficient
for drop in SETS:
    m = np.array([True] * len(y))
    idx = 0
    keep = []
    for hi, t in enumerate(tags):
        for di, (N1, N2) in enumerate(dbl):
            for s in cells(grid[t], N1, N2):
                keep.append(s != drop)
    keep = np.array(keep)
    cf, *_ = np.linalg.lstsq(A[keep], y[keep], rcond=None)
    print(f'   without the set from {drop}: slope {cf[-2]:.3f}, per doubling {cf[-1]:.3f}')
# 5. the matched-age medians
for lab, s, N1, N2 in (('born 75, 2->4', 75, 150, 300), ('born 150, 2->4', 150, 300, 600), ('born 300, 2->4', 300, 600, 1200),
                       ('born 75, 4->8', 75, 300, 600), ('born 150, 4->8', 150, 600, 1200)):
    v = [grid[t][(s, N2)] - grid[t][(s, N1)] for t in tags if grid[t].get((s, N1)) is not None and grid[t].get((s, N2)) is not None]
    st = [grid[t][(s, N1)] for t in tags if grid[t].get((s, N1)) is not None and grid[t].get((s, N2)) is not None]
    print(f'  matched age {lab}: median gain {np.median(v):.3f} from median starting bits {np.median(st):.3f} ({len(v)} hist)')
