"""Referee: robustness of the stage-versus-filling split (law A, my grid): cells with starting bits >= 1 only; a model on
log gain; and the A2b pair restricted to histories where the set from 150 starts higher (filling then favours the 300 read)."""
import sys, json, glob
from math import log2, log
import numpy as np
SETS = (75, 100, 150, 300); SIZES = (150, 300, 600, 1200)
grid = {}
for f in glob.glob('research/LEVEL-LOCAL-20261210-001/referee-R1/a1_grid_A*.json'):
    for tag, r in json.load(open(f)).items():
        grid[tag] = {(s, N): (16 - log2(r[str(N)][f'from {s}'])) if r[str(N)][f'from {s}'] else None for s in SETS for N in SIZES}
tags = sorted(grid)
def fit(minstart, logy):
    rows, y, H = [], [], []
    for hi, t in enumerate(tags):
        g = grid[t]
        for di, (a, b) in enumerate(zip(SIZES, SIZES[1:])):
            for s in SETS:
                if g[(s, a)] is None or g[(s, b)] is None or g[(s, a)] < minstart: continue
                ga = g[(s, b)] - g[(s, a)]
                if logy and ga <= 0: continue
                rows.append((g[(s, a)], di)); y.append(log(ga) if logy else ga); H.append(hi)
    X = np.array(rows); y = np.array(y); Z = np.zeros((len(y), len(tags))); Z[np.arange(len(y)), H] = 1
    c, *_ = np.linalg.lstsq(np.column_stack([Z, X]), y, rcond=None)
    return len(y), c[-2], c[-1]
for ms in (0, 1.0, 2.0):
    n, b, c = fit(ms, False); print(f'gain, starting bits >= {ms}: {n} cells, per bit {b:.3f}, per doubling {c:.3f}')
    n, b, c = fit(ms, True); print(f'log gain, starting bits >= {ms}: {n} cells, per bit x{np.exp(b):.3f}, per doubling x{np.exp(c):.3f}')
# names 100-115's own shrink over its last two doublings, and the split implied by the log model
n, b, c = fit(0, True)
own = [((grid[t][(100, 1200)] - grid[t][(100, 600)]) / (grid[t][(100, 600)] - grid[t][(100, 300)]), grid[t][(100, 600)] - grid[t][(100, 300)]) for t in tags]
print(f'names 100-115: median last-over-previous gain ratio {np.median([o for o, _ in own]):.3f}; log model: stage x{np.exp(c):.3f}, filling x{np.median([np.exp(b * d) for _, d in own]):.3f}')
