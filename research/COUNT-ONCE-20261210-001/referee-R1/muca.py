"""Referee R1's check of the ladder by a different estimator: a flat-histogram walk over the knot count.

The walk moves on single-write faithful stages using every name with lo <= m <= hi by adds, removals and swaps, with
resting law proportional to exp(-lnG(m)) on each stage. Phase 1 (Wang-Landau) learns lnG; phase 2 holds lnG fixed and
records the histogram H(m) and the shape (tau 1, 2, >= 3) of the stages visited. Then
    ln N(m) = lnG(m) + ln H(m) + C,
with C fixed by the exact base N(lo). The walk crosses levels, so unlike the fixed-count ladder it can pass from one
family to another through the low levels. Two checks are exact: N(5) at 12 names (32,501,700, by enumeration) and,
at every level, (one-name share) x N(m) against the exact one-name count N1(m).
Usage: python muca.py N SEED LO HI INIT.json WL_SECONDS PROD_SECONDS OUT.json
INIT.json: a ladder result whose logN seeds lnG (levels above its last are seeded by the larger of its last slope
and the one-name count).
"""
from collections import Counter
from itertools import combinations
from math import comb, exp, lgamma, log, log2
import json
import random
import sys
import time

sys.path.insert(0, __file__.rsplit('/', 1)[0])
import rgate  # noqa: E402


def N1(n, m):
    s = n * sum((-1) ** k * comb(n - 1, k) * comb(comb(n - 1 - k, 2), m) for k in range(n))
    return s - (comb(n, 2) if m == n - 2 else 0)


def tau3(K, n):
    full = (1 << len(K)) - 1
    H = [0] * n
    for i, k in enumerate(K):
        for v in k:
            H[v] |= 1 << i
    if any(h == full for h in H):
        return 1
    for a in range(n):
        for b in range(a + 1, n):
            if H[a] | H[b] == full:
                return 2
    return 3


def main():
    n, seed, lo, hi = map(int, sys.argv[1:5])
    init, wl_s, prod_s, out = sys.argv[5], float(sys.argv[6]), float(sys.argv[7]), sys.argv[8]
    rng = random.Random(seed)
    T = list(combinations(range(n), 3))
    N = len(T)
    L = {int(k): v * log(2) for k, v in json.load(open(init))['logN'].items()}
    top = max(L)
    slope = L[top] - L[top - 1]
    lnG = {}
    for m in range(lo, hi + 1):
        if m in L:
            lnG[m] = L[m]
        else:
            lnG[m] = max(L[top] + slope * (m - top), log(max(1, N1(n, m))))
    names = list(range(n)); rng.shuffle(names)
    K = [tuple(sorted(names[i:i + 3])) for i in range(0, n, 3)]
    assert len(K) == lo
    have = set(K)
    deg = Counter(v for k in K for v in k)
    tally = Counter()

    def step():
        nonlocal K
        m = len(K)
        u = rng.random()
        if u < 1 / 3:  # add
            if m + 1 > hi:
                return
            t = T[rng.randrange(N)]
            if t in have:
                return
            if rng.random() >= exp(min(0.0, lnG[m] - lnG[m + 1] + log(N / (m + 1)))):
                return
            K2 = K + [t]
            if not rgate.faithful(K2, n):
                return
            K = K2; have.add(t)
            for v in t: deg[v] += 1
            tally['add'] += 1
        elif u < 2 / 3:  # remove
            if m - 1 < lo:
                return
            i = rng.randrange(m); k = K[i]
            if any(deg[v] == 1 for v in k):
                return
            if rng.random() >= exp(min(0.0, lnG[m] - lnG[m - 1] + log(m / N))):
                return
            K2 = K[:i] + K[i + 1:]
            if not rgate.faithful(K2, n):
                return
            K = K2; have.discard(k)
            for v in k: deg[v] -= 1
            tally['remove'] += 1
        else:  # swap
            i = rng.randrange(m); k = K[i]
            t = T[rng.randrange(N)]
            if t in have:
                return
            if any(deg[v] == 1 and v not in t for v in k):
                return
            K2 = K[:i] + K[i + 1:] + [t]
            if not rgate.faithful(K2, n):
                return
            K = K2; have.discard(k); have.add(t)
            for v in k: deg[v] -= 1
            for v in t: deg[v] += 1
            tally['swap'] += 1

    # phase 1: Wang-Landau
    f = 0.05
    H = Counter()
    t0 = time.time(); steps = 0
    wl_log = []
    while time.time() - t0 < wl_s:
        for _ in range(20000):
            step(); m = len(K); lnG[m] += f; H[m] += 1
        steps += 20000
        vals = [H[m] for m in range(lo, hi + 1)]
        if min(vals) > 0.6 * (sum(vals) / len(vals)):
            wl_log.append({'f': f, 'steps': steps, 'seconds': round(time.time() - t0)})
            f /= 2; H = Counter()
    # phase 2: fixed weights
    H = Counter(); shape = Counter(); ext = Counter()
    t1 = time.time(); psteps = 0
    trips = 0; last_end = None
    while time.time() - t1 < prod_s:
        for _ in range(200):
            step(); H[len(K)] += 1
        psteps += 200
        m = len(K)
        shape[(m, tau3(K, n))] += 1
        if m == lo and last_end != 'lo':
            last_end = 'lo'; trips += 1
        elif m == hi and last_end != 'hi':
            last_end = 'hi'; trips += 1
    base = (lgamma(n + 1) - lo * log(6) - lgamma(lo + 1))
    C = base - lnG[lo] - log(H[lo]) if H[lo] else float('nan')
    est = {m: (lnG[m] + log(H[m]) + C) / log(2) for m in range(lo, hi + 1) if H[m]}
    by_tau = {}
    for m in range(lo, hi + 1):
        tot = sum(shape[(m, t)] for t in (1, 2, 3))
        if not tot or m not in est:
            continue
        by_tau[m] = {'reads': tot, 'share1': shape[(m, 1)] / tot, 'share2': shape[(m, 2)] / tot, 'share3': shape[(m, 3)] / tot,
                     'log2_N1_exact': log2(N1(n, m)) if N1(n, m) > 0 else None}
        s1 = shape[(m, 1)] / tot
        by_tau[m]['log2_N1_from_walk'] = est[m] + log2(s1) if s1 > 0 else None
    def total(share_key):
        vals = [est[m] + log2(by_tau[m][share_key]) for m in by_tau if by_tau[m][share_key] > 0]
        pk = max(vals)
        return pk + log2(sum(2 ** (v - pk) for v in vals))
    pk = max(est.values())
    res = {'n': n, 'seed': seed, 'lo': lo, 'hi': hi, 'wl': wl_log, 'prod_steps': psteps, 'end_to_end_trips': trips,
           'tally': dict(tally), 'log2_N': est, 'by_tau': by_tau,
           'log2_total': pk + log2(sum(2 ** (v - pk) for v in est.values())),
           'log2_tau1': total('share1'), 'log2_tau2': total('share2'), 'log2_tau3plus': total('share3'),
           'log2_one_name_exact_in_window': log2(sum(N1(n, m) for m in range(lo, hi + 1)))}
    json.dump(res, open(out, 'w'), indent=1)
    print(json.dumps({k: res[k] for k in ('log2_total', 'log2_tau1', 'log2_tau2', 'log2_tau3plus',
                                          'log2_one_name_exact_in_window', 'end_to_end_trips', 'prod_steps', 'wl')}))
    for m in sorted(by_tau):
        b = by_tau[m]
        print(m, round(est[m], 2), b['reads'], round(b['share1'], 4), round(b['share2'], 4), round(b['share3'], 4),
              b['log2_N1_exact'] and round(b['log2_N1_exact'], 2), b['log2_N1_from_walk'] and round(b['log2_N1_from_walk'], 2))


if __name__ == '__main__':
    main()
