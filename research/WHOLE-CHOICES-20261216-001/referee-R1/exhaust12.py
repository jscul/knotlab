"""Claims 1 and 2 by exhaustion over whole openings.

From every seed (m = 4, 6, 8; 1 <= k <= m/2) follow every legal sequence of payments,
issue sizes drawn from SIZES at each step (sizes may change from step to step), until
the population would exceed NMAX or the depth exceeds RMAX.

Symmetry used (rigorous): unpaid seed names are interchangeable (the seed is symmetric
and no payment has touched them), and the unpaid names of one issue are interchangeable
(the rule is symmetric in the fresh names). So a transposition inside such a class is an
automorphism of the current table, and it suffices to pay one representative pair per
unordered pair of classes. Identical tables reached twice are expanded once.

At every reached table check:
  (1) least missing weight == k + r;
  (2) the stated decoder, fed only the weight-h missing words with their places,
      returns exactly the table;
  (3) the pairs that can pay == the pairs on which two weight-h missing words differ
      alone;
  plus: every name has a partner; complement invariance; full one-letter erasures.
Usage: python exhaust12.py NMAX RMAX SIZES(comma) [m,k ...]
"""
import sys, json, time, hashlib
import numpy as np
import law


def class_pairs(cls):
    groups = {}
    for p, c in enumerate(cls):
        groups.setdefault(c, []).append(p)
    keys = sorted(groups, key=lambda c: groups[c][0])
    out = []
    for i, c in enumerate(keys):
        g = groups[c]
        if len(g) >= 2:
            out.append((g[0], g[1]))
        for c2 in keys[i + 1:]:
            out.append((g[0], groups[c2][0]))
    return out


def min_word_offers(T, n, h):
    pc = law.popcount(n)
    M = T & (pc == h)
    idx = np.arange(1 << n)
    out = []
    from itertools import combinations
    for a, b in combinations(range(n), 2):
        t = (1 << a) | (1 << b)
        if (M & M[idx ^ t]).any():
            out.append((a, b))
    return out


def run(m, k, nmax, rmax, sizes, log):
    seen = set()
    stats = dict(m=m, k=k, nmax=nmax, rmax=rmax, sizes=list(sizes), sequences=0,
                 tables=0, refusals=0, by_depth={}, max_n=0, retained_partitions=0,
                 candidate_partitions=0, failures=[])
    stack = [(law.seed(m, k), m, ['s'] * m, 0, ())]
    t0 = time.time()
    while stack:
        T, n, cls, r, hist = stack.pop()
        stats['sequences'] += 1
        key = (n, hashlib.sha1(np.packbits(T).tobytes()).hexdigest())
        if key in seen:
            continue
        seen.add(key)
        stats['tables'] += 1
        h = k + r
        bd = stats['by_depth'].setdefault(str(r), dict(tables=0, n=set()))
        bd['tables'] += 1
        bd['n'].add(n)
        stats['max_n'] = max(stats['max_n'], n)
        ok = {}
        ok['minw'] = law.min_weight(T, n) == h
        off = law.offers(T, n)
        ok['offers_from_min'] = off == min_word_offers(T, n, h)
        d = law.partner_counts(off, n)
        ok['all_eligible'] = all(d)
        ok['complement'] = law.complement_invariant(T, n)
        ok['erasure'] = law.one_letter_erasure(T, n)
        U, st, _ = law.decoder(T, n, h)
        ok['decoder'] = bool((U == T).all())
        stats['retained_partitions'] += st['retained']
        stats['candidate_partitions'] += st['candidates']
        if not all(ok.values()):
            stats['failures'].append(dict(hist=hist, n=n, r=r, ok=ok))
            print('FAIL', m, k, hist, ok, flush=True)
        if r >= rmax:
            continue
        offset = set(off)
        for q in sizes:
            if n - 2 + q > nmax:
                continue
            for a, b in class_pairs(cls):
                if (min(a, b), max(a, b)) not in offset:
                    stats['refusals'] += 1
                    continue
                T2, n2 = law.pay(T, n, a, b, q)
                assert T2.any()
                cls2 = [c for i, c in enumerate(cls) if i not in (a, b)] + [('i', r + 1)] * q
                stack.append((T2, n2, cls2, r + 1, hist + ((a, b, q),)))
    for v in stats['by_depth'].values():
        v['n'] = sorted(v['n'])
    stats['seconds'] = round(time.time() - t0, 2)
    print(json.dumps({kk: vv for kk, vv in stats.items() if kk != 'failures'}), flush=True)
    log.append(stats)
    return stats


if __name__ == '__main__':
    nmax = int(sys.argv[1]); rmax = int(sys.argv[2])
    sizes = tuple(int(x) for x in sys.argv[3].split(','))
    if len(sys.argv) > 4:
        cases = [tuple(int(y) for y in x.split(',')) for x in sys.argv[4:]]
    else:
        cases = [(m, k) for m in (4, 6, 8) for k in range(1, m // 2 + 1)]
    log = []
    for m, k in cases:
        run(m, k, nmax, rmax, sizes, log)
    out = f'exhaust12_n{nmax}_r{rmax}_q{"-".join(map(str, sizes))}.json'
    if len(sys.argv) > 4:
        out = out.replace('.json', '_' + '_'.join(a.replace(',', '-') for a in sys.argv[4:]) + '.json')
    json.dump(log, open(out, 'w'), indent=1)
    print('wrote', out, 'failures', sum(len(s['failures']) for s in log))
