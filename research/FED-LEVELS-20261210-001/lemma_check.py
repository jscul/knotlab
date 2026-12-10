"""Lemmas 1 and 2 of proof.md, for counters of ratio r (2: doubling, 3: tripling) and B advancing (1, s), checked on the
exact closure (courseclose.py) of the window [0, N)^2: every A stream (course c, first block (ia, ja)) has a B child,
a first block resting on it, at (r^n, r^n - c) for every n with r^n >= max(ia, c) and c > r^(n-1) (r - s(r - 1)); every
B stream (course b = s i - j, first block (ib, jb)) has an A child at (x, r^m) for every m with r^m >= jb,
s x = b + r^m, 0 <= x < (r - 1) r^(m-1). Prints predicted children found and missing, and the children counts.
Usage: lemma_check.py r s N [seed_i seed_j]"""
import json, sys, time
import courseclose as cc
from media import fed
r, s, N = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
seedA = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (1, 0)
t = time.time()
dirs, meets, seeds = fed(dB=(1, s), kind={2: 'double', 3: 'triple'}[r], seedsAB=(('A',) + seedA,))
fs = cc.close(dirs, meets, seeds, 0, N); ch = cc.children(fs, dirs, meets, seeds)
found = missing = 0; bad = []; kA = []; kB = []
for c, (ia, ja) in fs['A'].items():
    k = 0; n = 0
    while r ** n < N:
        p = r ** n
        if p >= max(ia, c) and c > r ** (n - 1) * (r - s * (r - 1)) and 0 <= p - c < N:
            kid = ('B', s * p - (p - c))
            if fs['B'].get(kid[1]) == (p, p - c) and kid in ch.get(('A', c), ()): found += 1; k += 1
            else: missing += 1; bad.append(('A', c, n))
        n += 1
    kA.append(k)
for b, (ib, jb) in fs['B'].items():
    k = 0; m = 0
    while r ** m < N:
        q = r ** m
        if q >= jb and (b + q) % s == 0:
            x = (b + q) // s
            if 0 <= x < (r - 1) * r ** (m - 1) and x < N:
                kid = ('A', x - q)
                if fs['A'].get(kid[1]) == (x, q) and kid in ch.get(('B', b), ()): found += 1; k += 1
                else: missing += 1; bad.append(('B', b, m))
        m += 1
    kB.append(k)
print(json.dumps(dict(r=r, s=s, N=N, seedA=seedA, A_streams=len(fs['A']), B_streams=len(fs['B']), predicted_found=found,
                      missing=missing, first_missing=bad[:5], max_children_A=max(kA, default=0), max_children_B=max(kB, default=0),
                      secs=round(time.time() - t, 1))))
