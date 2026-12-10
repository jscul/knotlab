"""How many faithful stages a family holds, by a ladder in the knot count (the acceptance-ratio identity).

Let S_m be the faithful stages on n names using every name with m knots, within the family the chain follows. Counting
the pairs (T, t) with T in S_m and T + t in S_{m+1} two ways,
    |S_{m+1}| / |S_m| = (N - m) a(m) / ((m + 1) r(m + 1)),
where a(m) is the share of unwritten triples that can be added to an even sample of S_m and r(m) the share of knots
that can be removed from an even sample of S_m (removable exactly when the other knots do not imply it and no name is
left bare: Lemma 2 of the order-free study). Each S_m is sampled by the fixed-count swap chain started from the stage
before. The base is exact: with n/3 knots every name is used only by disjoint knots, N(n/3) = n!/(6^(n/3) (n/3)!); for n not
a multiple of 3 the base is the census's count at ceil(n/3) knots. Where few knots are removable (low levels) the
removable share is sampled until 40 removable knots are seen or 3,000 stages. The exact one-name count N1(m) is recorded
beside each level, for the check N(m) * (one-name share sampled) = N1(m).
The ladder stops once log2 N(m) has fallen STOP bits below its largest value, or no add was found.
Usage: python ladder.py N BURN SAMPLES EVERY ADDTESTS SEED OUT.json
"""
from collections import Counter
from math import comb, lgamma, log, log2
from pathlib import Path
import json
import random
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / 'research/ORDER-FREE-20261210-001'))
import sampler as S   # noqa: E402
import wholes as WH   # noqa: E402

STOP = 15.0


def removable_share(K, n):
    deg = Counter(v for k in K for v in k)
    red = set(WH.redundant(K))
    return sum(1 for k in K if k not in red and all(deg[v] > 1 for v in k)) / len(K)


def add_share(ch, tests):
    """Share of uniform unwritten triples whose add keeps the stage faithful (the archived gate)."""
    ok = tried = 0
    m = len(ch.K)
    while tried < tests:
        t = tuple(sorted(ch.rng.sample(range(ch.n), 3)))
        if t in ch.have:
            continue
        tried += 1
        good, _ = ch.bank.check(ch.K + [t], ch.n, Counter())
        ok += good
    ch.bank.prefix = m
    return ok / tried


def N1(n, m):
    """Exact number of one-name stages (every knot holds one common name) with m knots using every name."""
    s = n * sum((-1) ** k * comb(n - 1, k) * comb(comb(n - 1 - k, 2), m) for k in range(n))
    return s - (comb(n, 2) if m == n - 2 else 0)


def base(n):
    """log2 of the number of stages at the lowest level: exact by formula for n a multiple of 3, else from the census."""
    m0 = -(-n // 3)
    if n % 3 == 0:
        return m0, (lgamma(n + 1) - (n // 3) * log(6) - lgamma(n // 3 + 1)) / log(2)
    d = json.load(open(HERE / 'out' / f'census_{n}.json'))
    c = sum(r['count'] for r in d['rows'] if r['knots'] == m0)
    return m0, log2(c)


def start(n, rng):
    """A stage with ceil(n/3) knots using every name: disjoint knots, the leftover names in one or two more."""
    if n % 3 == 0:
        return S.sparse(n, rng)
    names = list(range(n)); rng.shuffle(names)
    K = [tuple(sorted(names[i:i + 3])) for i in range(0, n - n % 3, 3)]
    rest = names[n - n % 3:]
    if len(rest) == 1:
        K[-1:] = [K[-1], tuple(sorted((K[0][0], K[0][1], rest[0])))]
        # n = 3k + 1 needs k + 1 knots: k disjoint ones and one holding the last name
    else:
        K.append(tuple(sorted((K[0][0], rest[0], rest[1]))))
    return K


def log2_graphs_no_isolated(k):
    return log2(sum((-1) ** j * comb(k, j) * 2 ** comb(k - j, 2) for j in range(k + 1)))


def main():
    n, burn, samples, every, tests, seed, out = map(str, sys.argv[1:8])
    n, burn, samples, every, tests, seed = int(n), int(burn), int(samples), int(every), int(tests), int(seed)
    N = comb(n, 3)
    rng = random.Random(seed)
    m, b = base(n)
    logN = {m: b}
    K = start(n, rng)
    assert len(K) == m
    a, r, shapes = {}, {}, {}
    t0 = time.time()
    best = logN[m]
    while True:
        ch = S.Window(K, n, seed + m, m, m)
        for _ in range(burn):
            ch.swap()
        av, rv, taus, tops = [], [], Counter(), []
        removable_seen = 0
        m_base = min(logN)
        while len(av) < samples or (m > m_base and removable_seen < 40 and len(rv) < 1500):
            for _ in range(every):
                ch.swap()
            if len(av) < samples:
                av.append(add_share(ch, tests))
            share = removable_share(ch.K, n)
            rv.append(share); removable_seen += round(share * m)
            sh = S.shape(ch.K, n)
            taus[sh['tau']] += 1; tops.append(sh['top_share'])
        a[m] = sum(av) / len(av); r[m] = sum(rv) / len(rv)
        shapes[m] = {'tau': dict(taus), 'top_share': sum(tops) / len(tops), 'samples_r': len(rv)}
        if m - 1 in a and m - 1 in logN and r[m] > 0 and a[m - 1] > 0:
            logN[m] = logN[m - 1] + log2((N - (m - 1)) * a[m - 1]) - log2(m * r[m])
            best = max(best, logN[m])
        print(n, m, round(a[m], 4), round(r[m], 4), round(logN.get(m, float('nan')), 1), shapes[m], round(time.time() - t0), flush=True)
        if (m in logN and logN[m] < best - STOP) or a[m] == 0:
            break
        # step up: add a valid triple
        ch2 = S.Window(ch.K, n, seed + 7 * m, m, m + 1)
        for _ in range(200000):
            if len(ch2.K) > m:
                break
            ch2.step()
        if len(ch2.K) == m:
            break
        K = ch2.K
        m += 1
    peak = max(logN.values())
    res = {'n': n, 'burn': burn, 'samples': samples, 'every': every, 'add_tests': tests, 'seed': seed,
           'logN': {str(k): v for k, v in sorted(logN.items())}, 'a': {str(k): v for k, v in a.items()},
           'r': {str(k): v for k, v in r.items()}, 'shapes': {str(k): v for k, v in shapes.items()},
           'log2_family': peak + log2(sum(2 ** (v - peak) for v in logN.values())),
           'peak_m': max(logN, key=logN.get), 'log2_stars': log2(n) + log2_graphs_no_isolated(n - 1),
           'log2_one_name_by_m': {str(k): (log2(N1(n, k)) if N1(n, k) > 0 else None) for k in logN},
           'log2_one_name': log2(sum(N1(n, k) for k in range(comb(comb(n - 1, 2), 1) + 1))),
           'seconds': round(time.time() - t0)}
    Path(out).write_text(json.dumps(res, indent=1) + '\n')
    print('family', round(res['log2_family'], 1), 'stars', round(res['log2_stars'], 1), 'peak m', res['peak_m'])


if __name__ == '__main__':
    main()
