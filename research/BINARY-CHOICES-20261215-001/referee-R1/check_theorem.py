"""Claim 1 by exhaustion: the backward decision of binary.md against literal forward execution.

For each rule, every admissible start on N names (nonempty, full one-letter erasures) and every
named payment sequence up to length L: run the payments literally (core.forward) and compare
"every payment was legal" (the final missing list is nonempty; an empty list stays empty) with
the truth of the question obtained by pulling the empty family back through the sequence
(core.pull), evaluated by literal containment on the start (core.evaluate).
Usage: python check_theorem.py CONFIG [--pilot]
"""
import sys, json, time, random
from itertools import permutations, combinations
import numpy as np
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from core import *


def random_rule(q, seed, p_undef=0.3):
    """A rule asymmetric in its fresh slots and in its payer slots: a random alternating sign
    profile (greedy, fixed seed) and, at undefined fresh words, a random admissible single
    missing payer word."""
    rng = random.Random(seed)
    n = 1 << q
    f = [None] * n
    for y in rng.sample(range(n), n):
        ok = [v for v in (0, 1) if all(f[y ^ (1 << j)] != v for j in range(q))]
        f[y] = -1 if (not ok or rng.random() < p_undef) else rng.choice(ok)
    single = {}
    for y in rng.sample(range(n), n):
        if f[y] >= 0:
            continue
        cand = []
        for p in range(4):
            good = True
            for j in range(q):
                z = y ^ (1 << j)
                if f[z] >= 0 and parity(p) != f[z]:
                    good = False
                if single.get(z) == p:
                    good = False
            if good:
                cand.append(p)
        if cand and rng.random() < 0.7:
            single[y] = rng.choice(cand)
    R = rule_from_profile(tuple(f), single)
    assert rule_k2(R) and profile(R) == tuple(f)
    return R, tuple(f), single


def asym_rule():
    for seed in range(100):
        R, f, single = random_rule(4, seed)
        sym_payer = np.array_equal(R[1], R[2]) and np.array_equal(R[0], R[0])
        # symmetric under some fresh-slot transposition?
        def perm_y(y, i, j):
            bi, bj = y >> i & 1, y >> j & 1
            y &= ~((1 << i) | (1 << j))
            return y | (bj << i) | (bi << j)
        fresh_sym = any(all(f[y] == f[perm_y(y, i, j)] for y in range(16))
                        for i in range(4) for j in range(i + 1, 4))
        dom = sum(v >= 0 for v in f)
        if not sym_payer and not fresh_sym and dom >= 8 and {0, 1} <= set(f):
            return R, seed
    raise AssertionError


def configs():
    c = {}
    c['orig4'] = dict(R=original_rule(4), ordered=False, runs=[(3, 4), (4, 3), (5, 2)])
    c['orig6'] = dict(R=original_rule(6), ordered=False, runs=[(3, 3), (4, 2), (5, 1)])
    c['odd4'] = dict(R=pure_odd_rule(4), ordered=False, runs=[(3, 4), (4, 3), (5, 2)])
    c['odd2'] = dict(R=pure_odd_rule(2), ordered=False, runs=[(3, 6), (4, 5)])
    c['asym4'] = dict(R=asym_rule()[0], ordered=True, runs=[(3, 4), (4, 3)])
    return c


def run_rule(R, ordered, N, L, pilot=False, log=None):
    q = R.shape[1].bit_length() - 1
    f = profile(R)
    H0 = starts(N)
    names0 = tuple(range(1, N + 1))
    cache = {}
    stats = dict(rule_q=q, N=N, L=L, starts=int(H0.shape[0]), sequences=0, comparisons=0,
                 disagreements=0, first_disagreement=None, distinct_questions=0,
                 per_length={}, k2_checked=0)
    t0 = time.time()

    def backward(seq):
        Q = frozenset()
        for (a, b, fresh) in reversed(seq):
            Q = pull(Q, a, b, fresh, f)
            if Q is None:
                return None
        return Q

    def dfs(H, names, nxt, seq):
        if seq:
            Q = backward(seq)
            key = Q
            if key not in cache:
                cache[key] = evaluate(Q, H0, names0)
            pred = cache[key]
            act = H.any(axis=1)
            bad = np.flatnonzero(pred != act)
            stats['sequences'] += 1
            stats['comparisons'] += H.shape[0]
            pl = stats['per_length'].setdefault(len(seq), [0, 0])
            pl[0] += 1
            pl[1] += int(act.sum())
            if bad.size:
                stats['disagreements'] += int(bad.size)
                if stats['first_disagreement'] is None:
                    stats['first_disagreement'] = dict(
                        sequence=[(a, b) for a, b, _ in seq], start=int(bad[0]),
                        question=None if Q is None else sorted((sorted(g), s) for g, s in Q),
                        predicted=bool(pred[bad[0]]), actual=bool(act[bad[0]]))
            if len(seq) <= (2 if H.shape[0] < 10000 else 1) and not k2_ok(H, len(names)):
                raise AssertionError('K2 lost')
            stats['k2_checked'] += int(len(seq) <= (2 if H.shape[0] < 10000 else 1))
        if len(seq) == L:
            return
        pairs = permutations(names, 2) if ordered else combinations(names, 2)
        pairs = list(pairs)
        if pilot:
            pairs = pairs[:2]
        fresh = tuple(range(nxt, nxt + q))
        for a, b in pairs:
            Hn, nn = forward(H, names, a, b, R, fresh)
            dfs(Hn, nn, nxt + q, seq + [(a, b, fresh)])

    dfs(H0, names0, 100, [])
    stats['distinct_questions'] = len(cache)
    stats['seconds'] = round(time.time() - t0, 2)
    return stats


def naive_forward_check(R, trials=30, seed=7):
    """Cross-check core.forward against a word-by-word implementation on random small states."""
    rng = random.Random(seed)
    q = R.shape[1].bit_length() - 1
    for _ in range(trials):
        k = rng.choice([3, 4, 5])
        H = starts(k) if k < 5 else starts(4)
        if k == 5:
            k = 4
        i = rng.randrange(H.shape[0])
        h = H[i:i + 1]
        names = tuple(range(1, k + 1))
        a, b = rng.sample(names, 2)
        fresh = tuple(range(50, 50 + q))
        Hn, nn = forward(h, names, a, b, R, fresh)
        ia, ib = names.index(a), names.index(b)
        surv = [j for j in range(k) if j not in (ia, ib)]
        for w in range(1 << (k - 2 + q)):
            s = w & ((1 << (k - 2)) - 1)
            y = w >> (k - 2)
            exists = False
            for p in range(4):
                old = 0
                for t, j in enumerate(surv):
                    old |= (s >> t & 1) << j
                old |= (p & 1) << ia
                old |= (p >> 1 & 1) << ib
                if not h[0, old] and R[p, y]:
                    exists = True
            assert Hn[0, w] == (not exists)
    return True


if __name__ == '__main__':
    name = sys.argv[1]
    pilot = '--pilot' in sys.argv
    cf = configs()[name]
    out = dict(config=name, ordered=cf['ordered'], naive_forward=naive_forward_check(cf['R']),
               profile=profile(cf['R']), runs=[])
    only = [a for a in sys.argv[2:] if a.startswith('--N=')]
    for N, L in cf['runs']:
        if only and N != int(only[0][4:]):
            continue
        if pilot:
            L = min(L, 2)
        out['runs'].append(run_rule(cf['R'], cf['ordered'], N, L, pilot))
        print(json.dumps(out['runs'][-1]), file=sys.stderr, flush=True)
    print(json.dumps(out, indent=1))
