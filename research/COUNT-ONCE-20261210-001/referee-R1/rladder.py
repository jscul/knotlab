"""Referee R1's own ladder in the knot count (written from the identity, not from ladder.py).

Pairs (T, t) with T a single-write faithful stage of m knots using every name and T + t one of m + 1 knots, counted
from both sides:  N(m+1) (m+1) r(m+1) = N(m) (C(n,3) - m) a(m), with a(m) the mean share of unwritten triples whose
add keeps the stage faithful and r(m+1) the mean share of knots whose removal keeps it faithful and leaves no name
bare (removable = not implied by the rest). Each level is sampled by a fixed-count swap chain (one knot out, one
triple in, both uniform) started from a uniformly chosen valid add to the last stage of the level below.
Base: n a multiple of 3, the n/3 disjoint knots, n!/(6^(n/3) (n/3)!) stages, all faithful and single-write.
Usage: python rladder.py N SEED BURN SAMPLES EVERY ADDTESTS(0 = every unwritten triple) RMIN OUT.json [two]
With "two" the ladder runs inside R_01: the stages whose every knot holds name 0 or name 1 (closed under removals and
under adds of triples holding 0 or 1; the identity then holds with C(n,3) replaced by the number of such triples). Its
base (n even): the other n - 2 names matched in pairs, each pair knotted with 0 or with 1, both used:
(n-3)!! (2^((n-2)/2) - 2) stages.
"""
from collections import Counter
from itertools import combinations
from math import comb, lgamma, log, log2
import json
import random
import sys
import time

sys.path.insert(0, __file__.rsplit('/', 1)[0])
import rgate  # noqa: E402

STOP = 15.0


def tau_top(K, n):
    deg = Counter(v for k in K for v in k)
    top = max(deg.values())
    sets = [set(k) for k in K]
    names = [v for v, _ in deg.most_common()]
    for size in range(1, 5):
        for U in combinations(names, size):
            u = set(U)
            if all(s & u for s in sets):
                return size, top / len(K)
    return 5, top / len(K)


def N1(n, m):
    s = n * sum((-1) ** k * comb(n - 1, k) * comb(comb(n - 1 - k, 2), m) for k in range(n))
    return s - (comb(n, 2) if m == n - 2 else 0)


def main():
    n, seed, burn, samples, every, tests, rmin = map(int, sys.argv[1:8])
    out = sys.argv[8]
    two = len(sys.argv) > 9 and sys.argv[9] == 'two'
    rng = random.Random(seed)
    T = list(combinations(range(n), 3))
    if two:
        assert n % 2 == 0
        T = [t for t in T if 0 in t or 1 in t]
        m = (n - 2) // 2
        dfact = 1
        for j in range(n - 3, 0, -2):
            dfact *= j
        logN = {m: log2(dfact * (2 ** m - 2))}
        others = list(range(2, n)); rng.shuffle(others)
        hubs = [0, 1] + [rng.randrange(2) for _ in range(m - 2)]
        K = [tuple(sorted((hubs[i], others[2 * i], others[2 * i + 1]))) for i in range(m)]
        assert rgate.faithful(K, n)
    else:
        assert n % 3 == 0
        m = n // 3
        logN = {m: (lgamma(n + 1) - m * log(6) - lgamma(m + 1)) / log(2)}
        names = list(range(n)); rng.shuffle(names)
        K = [tuple(sorted(names[i:i + 3])) for i in range(0, n, 3)]
    N = len(T)
    base_m = m
    a, r, shape = {}, {}, {}
    best = logN[m]
    t0 = time.time()
    gate_calls = 0
    while True:
        have = set(K)
        deg = Counter(v for k in K for v in k)
        acc = 0

        def swap():
            nonlocal K, have, acc
            i = rng.randrange(len(K)); k = K[i]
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
            acc += 1

        for _ in range(burn):
            swap()
        av, rv, taus, tops = [], [], Counter(), []
        removable_seen = 0
        while len(av) < samples or (m > base_m and removable_seen < rmin and len(rv) < 20 * samples):
            for _ in range(every):
                swap()
            if len(av) < samples:
                un = [t for t in T if t not in have]
                pick = un if tests == 0 else [rng.choice(un) for _ in range(tests)]
                av.append(sum(rgate.faithful(K + [t], n) for t in pick) / len(pick))
            imp = rgate.implied(K, n)
            rem = sum(1 for k, x in zip(K, imp) if not x and all(deg[v] > 1 for v in k))
            rv.append(rem / len(K)); removable_seen += rem
            tt, tp = tau_top(K, n)
            taus[tt] += 1; tops.append(tp)
        a[m] = sum(av) / len(av); r[m] = sum(rv) / len(rv)
        shape[m] = {'tau': dict(taus), 'top_share': sum(tops) / len(tops), 'r_samples': len(rv),
                    'swap_accept': acc / max(1, burn + every * len(rv))}
        if m - 1 in a:
            if r[m] == 0:
                break
            logN[m] = logN[m - 1] + log2((N - (m - 1)) * a[m - 1]) - log2(m * r[m])
            best = max(best, logN[m])
        print(n, m, round(a[m], 4), round(r[m], 4), round(logN[m], 2), shape[m]['tau'],
              round(shape[m]['top_share'], 3), round(time.time() - t0), flush=True)
        if logN[m] < best - STOP or a[m] == 0:
            break
        # step up by a uniformly chosen valid add to the current stage
        un = [t for t in T if t not in have]
        rng.shuffle(un)
        for t in un:
            if rgate.faithful(K + [t], n):
                K = K + [t]
                break
        else:
            break
        m += 1
    peak = max(logN.values())
    fam = peak + log2(sum(2 ** (v - peak) for v in logN.values()))
    one = log2(sum(N1(n, k) for k in range(comb(n - 1, 2) + 1)))
    flags = [k for k in logN if N1(n, k) > 0 and log2(N1(n, k)) >= logN[k] - log2(20) and shape[k]['tau'].get(1, 0) == 0]
    res = {'two_name_pool': two, 'n': n, 'seed': seed, 'burn': burn, 'samples': samples, 'every': every, 'add_tests': tests, 'rmin': rmin,
           'logN': logN, 'a': a, 'r': r, 'shape': shape, 'log2_family': fam, 'peak_m': max(logN, key=logN.get),
           'log2_one_name_exact': one, 'n1_flags': flags, 'seconds': round(time.time() - t0)}
    json.dump(res, open(out, 'w'), indent=1)
    print('family', round(fam, 2), 'one-name', round(one, 2), 'peak', res['peak_m'], 'flags', flags, res['seconds'], 's')


if __name__ == '__main__':
    main()
