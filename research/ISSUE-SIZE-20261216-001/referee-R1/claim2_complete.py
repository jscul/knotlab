"""Claim 2 hypothesis check: in every state reachable within n payments from four names
(q=4, even draw, odd rival watched), every differing part is one complete part on the
drawing side (all pairs legal), as the proof's equal-pair step requires; also report the
largest differing part. usage: claim2_complete.py q n"""
import sys
import numpy as np
import joint, wt

q, n = int(sys.argv[1]), int(sys.argv[2])
fac, K = joint.start_symmetric(4, 0, 1, q)
frontier = {tuple(sorted(joint.key_of(f) for f in fac)): fac}
bad = 0; checked = 0; biggest = 0
for d in range(n):
    nxt = {}
    for key, fac in frontier.items():
        for k, f in enumerate(fac):
            s, TH, TJ = f
            L, deg, e = wt.menu(TH, s)
            c = sum(s)
            checked += 1
            biggest = max(biggest, c)
            if not all(deg[a] == c - 1 for a in range(len(s))):
                bad += 1
            for a in range(len(s)):
                for b in range(a, len(s)):
                    if L[a, b] and wt.legal(TJ, s, a, b):
                        nH, ns, _ = wt.pay(TH, s, a, b, q); nJ, _, _ = wt.pay(TJ, s, a, b, q)
                        new, dK = joint.split(ns, nH, nJ)
                        nf = fac[:k] + fac[k + 1:] + new
                        nxt[tuple(sorted(joint.key_of(g) for g in nf))] = nf
    frontier = nxt
    print(f'depth {d + 1}: {len(frontier)} distinct differing configurations', flush=True)
print(f'differing parts checked: {checked}; not complete on the drawing side: {bad}; largest differing part: {biggest} names')
