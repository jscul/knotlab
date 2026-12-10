"""Referee R1: starts in the W x W window [0, W)^2 (endless reading: closure on a larger region), for rung 1, the
doubling counter alone, rung 2, rung 3 and the control; against L1's bound sum_T (|d_i| + |d_j|) W."""
import json
from rmed import MEDIA, Closure
MEDIA['doubling'] = dict(dirs={'H': (1, 0), 'D': (1, 1), 'V': (0, 1), 'R': (1, -1)},
                         meets=[('V', 'D', 'R'), ('R', 'H', 'V')], middle=['H'], seeds=[('H', 0, 0), ('D', 0, 0), ('V', 1, 0)])
out = {}
for name in ('rung1', 'doubling', 'rung2', 'rung3', 'control'):
    med = MEDIA[name]; row = []
    for W in (64, 256, 1024):
        C = Closure(med, -8, 2 * W + 8, -8, W + 8)
        n = sum(1 for T in C.kinds for (i, j) in C.starts(T) if 0 <= i < W and 0 <= j < W)
        bound = sum(abs(a) + abs(b) for a, b in med['dirs'].values()) * W
        row.append((W, n, bound))
    out[name] = row; print(name, row)
json.dump(out, open('out/counts.json', 'w'), indent=1)
