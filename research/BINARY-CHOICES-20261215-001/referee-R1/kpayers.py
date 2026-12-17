"""Follow-up after the advisor: is "two payers" a needed hypothesis?  Three shared and hidden
payers, literal forward join against the pullback with W = payers + old parts of mixed groups,
parity classes on the three payer letters."""
import sys, json, time
from itertools import product, combinations
from collections import defaultdict
import numpy as np
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from core import parity, starts, evaluate, alternating_profiles, FREE


def rule_k(k, f):
    """Allowed table: at defined y exactly the payer words of parity f(y), elsewhere all."""
    q = len(f).bit_length() - 1
    R = np.ones((1 << k, 1 << q), dtype=bool)
    for y, t in enumerate(f):
        if t >= 0:
            for p in range(1 << k):
                R[p, y] = parity(p) == t
    return R


def k2_rule(R, k):
    q = R.shape[1].bit_length() - 1
    for p in range(1 << k):
        for y in range(1 << q):
            if R[p, y]:
                continue
            if any(not R[p ^ (1 << i), y] for i in range(k)):
                return False
            if any(not R[p, y ^ (1 << j)] for j in range(q)):
                return False
    return True


def profile_k(R, k):
    q = R.shape[1].bit_length() - 1
    out = []
    for y in range(1 << q):
        Bs = {p for p in range(1 << k) if R[p, y]}
        c = [{p for p in range(1 << k) if parity(p) == t} for t in (0, 1)]
        out.append(0 if Bs == c[0] else 1 if Bs == c[1] else -1)
    return tuple(out)


def forward_k(H, names, payers, R, fresh):
    k = len(payers)
    n = len(names)
    q = R.shape[1].bit_length() - 1
    B = H.shape[0]
    ip = [names.index(a) for a in payers]
    surv = [i for i in range(n) if i not in ip]
    T = H.reshape((B,) + (2,) * n)
    ax = lambda bit: 1 + (n - 1 - bit)
    order = [0] + [ax(i) for i in reversed(surv)] + [ax(i) for i in reversed(ip)]
    A = np.transpose(T, order).reshape(B, 1 << (n - k), 1 << k)
    J = ((~A).astype(np.uint8).reshape(-1, 1 << k) @ R.astype(np.uint8)).reshape(B, 1 << (n - k), 1 << q) > 0
    Hn = (~J).transpose(0, 2, 1).reshape(B, 1 << (n - k + q))
    return Hn, tuple(names[i] for i in surv) + tuple(fresh)


def pull_k(Q, payers, fresh, f):
    if Q is None:
        return None
    q = len(fresh)
    slot = {x: j for j, x in enumerate(fresh)}
    old, mixed, whole = [], [], []
    for g, s in Q:
        assert not set(payers) & g
        fr = [x for x in g if x in slot]
        if not fr:
            old.append((g, s))
        elif len(fr) == len(g):
            whole.append((sum(1 << slot[x] for x in g), s))
        else:
            mixed.append((frozenset(x for x in g if x not in slot), sum(1 << slot[x] for x in fr), s))
    used = 0
    for _, d, _ in mixed:
        used |= d
    for e, _ in whole:
        used |= e
    U = [1 << j for j in range(q) if not used >> j & 1]
    free_mixed = any(s == FREE for _, _, s in mixed)
    hsum = sum(s for _, _, s in mixed if s != FREE) & 1
    possible = set()
    for ub in product((0, 1), repeat=len(U)):
        u = sum(b for b, v in zip(U, ub) if v)
        for signs in product(*[((0, 1) if s == FREE else (s,)) for _, s in whole]):
            Y = [y for y in range(1 << q) if (y & sum(U)) == u
                 and all(parity(y & e) == sg for (e, _), sg in zip(whole, signs))]
            bv = set()
            ok = True
            for y in Y:
                if f[y] < 0:
                    ok = False; break
                bv.add(f[y] ^ (sum(parity(y & d) for _, d, _ in mixed) & 1))
                if len(bv) > 1:
                    ok = False; break
            if ok:
                b = bv.pop()
                possible |= {0, 1} if free_mixed else {b ^ hsum}
    if not possible:
        return None
    W = frozenset(payers).union(*[A for A, _, _ in mixed])
    return frozenset(old + [(W, FREE if len(possible) == 2 else possible.pop())])


def run(k, q, profiles, N, L):
    H0 = starts(N)
    names0 = tuple(range(1, N + 1))
    agg = defaultdict(int)
    first = None
    for f in profiles:
        R = rule_k(k, f)
        assert k2_rule(R, k) and profile_k(R, k) == f
        cache = {}

        def dfs(H, names, nxt, seq):
            nonlocal first
            if seq:
                Q = frozenset()
                for pay, fr in reversed(seq):
                    Q = pull_k(Q, pay, fr, f)
                    if Q is None:
                        break
                if Q not in cache:
                    cache[Q] = evaluate(Q, H0, names0)
                bad = int((cache[Q] != H.any(axis=1)).sum())
                agg['sequences'] += 1
                agg['comparisons'] += H.shape[0]
                agg['disagreements'] += bad
                agg['executable'] += int(H.any(axis=1).sum())
                if bad and first is None:
                    first = dict(profile=f, seq=[p for p, _ in seq])
            if len(seq) == L:
                return
            fr = tuple(range(nxt, nxt + q))
            for pay in combinations(names, k):
                Hn, nn = forward_k(H, names, pay, R, fr)
                dfs(Hn, nn, nxt + q, seq + [(pay, fr)])
        dfs(H0, names0, 100, [])
    return dict(k=k, q=q, N=N, L=L, profiles=len(profiles), first_disagreement=first, **agg)


if __name__ == '__main__':
    t0 = time.time()
    out = []
    p3 = alternating_profiles(3)
    out.append(run(3, 3, p3, 4, 3))
    odd4 = tuple(1 ^ parity(y) for y in range(16))
    import random
    rng = random.Random(20261216)
    p4 = [odd4] + rng.sample(alternating_profiles(4), 20)
    out.append(run(3, 4, p4, 4, 2))
    out.append(run(3, 3, rng.sample(p3, 30), 5, 2))
    print(json.dumps(dict(runs=out, seconds=round(time.time() - t0, 1)), indent=1))
