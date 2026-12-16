"""Sampled (seeded): from four names (or two), draw from even, watch odd; stop a run at the
first refusal, or when the differing part exceeds GMAX groups (censored: 'grown'), or at
nmax payments. usage: mc_cap.py q m runs nmax gmax seed"""
import sys, random, time
from collections import Counter
import joint, wt
import mc as M

q, m, runs, nmax, gmax, seed = map(int, sys.argv[1:7])
M.q, M.m, M.bH, M.bJ, M.g = q, m, 0, 1, q - 2
M.rng = random.Random(seed)
res = Counter()
tdist = []
t0 = time.time()
for r in range(runs):
    fac, K = joint.start_symmetric(m, 0, 1, q)
    t = 0
    out = None
    while t < nmax:
        el = [M.menu_of(f)[0] for f in fac]
        c = sum(el)
        if max((len(f[0]) for f in fac), default=0) > gmax:
            out = 'grown'; break
        w = M.sample_wait(K, c, 1 - M.rng.random())
        t += w; K += M.g * w
        if t >= nmax:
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
            out = 'refused'; tdist.append(t); break
        nH, ns, _ = wt.pay(TH, s, a, b, q); nJ, _, _ = wt.pay(TJ, s, a, b, q)
        new, dK = joint.split(ns, nH, nJ)
        fac = fac[:k] + fac[k + 1:] + new; K += dK
    res[out or 'undecided at nmax'] += 1
print(f'q={q} m={m} runs={runs} nmax={nmax} gmax={gmax} seed={seed} ({time.time()-t0:.1f}s):', dict(res),
      ' refusal times quartiles:', sorted(tdist)[len(tdist)//4:len(tdist)//4+1], sorted(tdist)[len(tdist)//2:len(tdist)//2+1], sorted(tdist)[3*len(tdist)//4:3*len(tdist)//4+1])
