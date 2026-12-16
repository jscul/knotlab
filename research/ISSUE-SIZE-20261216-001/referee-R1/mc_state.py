"""Sampled (seeded): checkpoints of runs not yet distinguished: differing mass c,
number of differing groups, common mass K.  usage: mc_state.py q m runs seed"""
import sys, math, random, time
from collections import Counter
import joint, wt
import mc as M

q, m, runs, seed = map(int, sys.argv[1:5])
M.q, M.m, M.bH, M.bJ, M.g = q, m, 0, 1, q - 2
M.rng = random.Random(seed)
checks = [10 ** k for k in range(2, 8)]


def run():
    fac, K = joint.start_symmetric(m, 0, 1, q)
    t = 0
    snaps = {}
    ci = 0
    while ci < len(checks):
        el = [M.menu_of(f)[0] for f in fac]
        c = sum(el)
        w = M.sample_wait(K, c, 1 - M.rng.random())
        while ci < len(checks) and t + w >= checks[ci]:
            snaps[checks[ci]] = (c, sum(len(f[0]) for f in fac), tuple(sorted(sum(f[0]) for f in fac)))
            ci += 1
        t += w; K += M.g * w
        if ci >= len(checks):
            break
        x = M.rng.random() * c; k = 0
        while x >= el[k]:
            x -= el[k]; k += 1
        f = fac[k]; e, pairs = M.menu_of(f)
        x = M.rng.random() * sum(p[0] for p in pairs)
        for wgt, a, b in pairs:
            if x < wgt: break
            x -= wgt
        t += 1
        s, TH, TJ = f
        if not wt.legal(TJ, s, a, b):
            return t, snaps
        nH, ns, _ = wt.pay(TH, s, a, b, q); nJ, _, _ = wt.pay(TJ, s, a, b, q)
        new, dK = joint.split(ns, nH, nJ)
        fac = fac[:k] + fac[k + 1:] + new; K += dK
    return None, snaps

t0 = time.time()
res = [run() for _ in range(runs)]
print(f'q={q} m={m} runs={runs} seed={seed} {time.time()-t0:.1f}s')
for n in checks:
    alive = [s[n] for d, s in res if (d is None or d > n) and n in s]
    print(f'n={n:>9}: undistinguished {len(alive)/runs:.4f}  differing sizes (top):', Counter(a[2] for a in alive).most_common(5))
