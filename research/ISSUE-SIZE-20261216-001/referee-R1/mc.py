"""Sampled check (seeded): time of the first payment refused by the rival, drawing from
one table, using the same factor engine as joint.py. Waits in the common mass K are
sampled exactly by inverting the waiting-time law with log-gamma.
usage: mc.py q m bFrom bRival runs nmax seed"""
import sys
import math
import random
import time
import numpy as np
import joint
import wt

q, m, bH, bJ, runs, nmax, seed = (map(int, sys.argv[1:8]) if __name__ == '__main__' else (4, 4, 0, 1, 0, 0, 0))
g = q - 2
rng = random.Random(seed)
menu_cache = {}


def menu_of(f):
    k = joint.key_of(f)
    if k not in menu_cache:
        s, TH, TJ = f
        LH, dH, e = wt.menu(TH, s)
        pairs = []
        for a in range(len(s)):
            for b in range(a, len(s)):
                if LH[a, b]:
                    w = (s[a] * (s[a] - 1) // 2 * 2 / dH[a]) if a == b else s[a] * s[b] * (1 / dH[a] + 1 / dH[b])
                    pairs.append((w, a, b))
        menu_cache[k] = (e, pairs)
    return menu_cache[k]


def sample_wait(K, c, u):
    """smallest w with P(W > w) < u where P(W >= w) = prod_{k<w} (K+gk)/(K+gk+c)"""
    if K == 0:
        return 0
    a, b = K / g, (K + c) / g
    lg = lambda w: math.lgamma(a + w) + math.lgamma(b) - math.lgamma(a) - math.lgamma(b + w)
    lu = math.log(u)
    lo, hi = 0, 1
    while lg(hi) >= lu:
        hi *= 2
        if hi > 10 ** 12:
            return hi
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if lg(mid) >= lu:
            lo = mid
        else:
            hi = mid
    return lo  # P(W>=lo)>=u > P(W>=lo+1): W = lo


def one_run():
    fac, K = joint.start_symmetric(m, bH, bJ, q)
    t = 0
    while t < nmax:
        el = [menu_of(f)[0] for f in fac]
        c = sum(el)
        if c == 0:
            return None if K else ('stop', t)
        w = sample_wait(K, c, 1 - rng.random())
        t += w
        K += g * w
        if t >= nmax:
            return None
        # serve a differing factor
        x = rng.random() * c
        k = 0
        while x >= el[k]:
            x -= el[k]
            k += 1
        f = fac[k]
        e, pairs = menu_of(f)
        tot = sum(p[0] for p in pairs)
        x = rng.random() * tot
        for wgt, a, b in pairs:
            if x < wgt:
                break
            x -= wgt
        t += 1
        s, TH, TJ = f
        if not wt.legal(TJ, s, a, b):
            return t
        nH, ns, _ = wt.pay(TH, s, a, b, q)
        nJ, _, _ = wt.pay(TJ, s, a, b, q)
        new, dK = joint.split(ns, nH, nJ)
        fac = fac[:k] + fac[k + 1:] + new
        K += dK
    return None


if __name__ == '__main__':
    t0 = time.time()
    times = []
    for r in range(runs):
        times.append(one_run())
    done = [x for x in times if isinstance(x, int)]
    print(f'q={q} m={m} from={bH} rival={bJ} runs={runs} nmax={nmax} seed={seed} time={time.time() - t0:.1f}s')
    for n in [6, 8, 10, 12, 16, 20, 32, 64, 100, 128, 256, 512, 1000, 1024, 2048, 4096, 10000, 100000, 10 ** 6]:
        if n <= nmax:
            k = sum(1 for x in done if x <= n)
            p = k / runs
            se = math.sqrt(p * (1 - p) / runs)
            print(f'  P(distinction by {n}) ~ {p:.4f} +- {se:.4f}   n*(1-P) = {n * (1 - p):.2f}')
    print('  never by nmax:', sum(1 for x in times if x is None), ' stops:', sum(1 for x in times if isinstance(x, tuple)))
