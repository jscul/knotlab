"""Validate the weight-table engine against explicit word sets on random histories."""
import random
import sys
import numpy as np
from math import comb, prod
import brute
import wt


def compare(bs, groups, T, sizes):
    # every brute missing word must map to a True entry, and counts must match
    pos = {x: k for k, x in enumerate(bs.names)}
    cnt = 0
    for w in bs.missing:
        idx = tuple(sum((w >> pos[x]) & 1 for x in g) for g in groups)
        assert T[idx], 'word missing in brute but not in table'
    tot = sum(prod(comb(n, k) for n, k in zip(sizes, idx)) for idx in zip(*np.nonzero(T))) if T.ndim else int(T)
    assert tot == len(bs.missing), (tot, len(bs.missing))


def run(seed, m, q, steps, startset):
    rng = random.Random(seed)
    bs = brute.start(m, startset)
    groups = [[x] for x in range(1, m + 1)]
    sizes = [1] * m
    T = wt.from_words(m, startset)
    for t in range(steps):
        compare(bs, groups, T, sizes)
        L, deg, e = wt.menu(T, sizes)
        bl, bdeg, be = bs.menu()
        assert be == e
        for a, g in enumerate(groups):
            for x in g:
                assert bdeg[x] == deg[a]
        # brute legality agrees for every pair
        for a in range(len(groups)):
            for b in range(len(groups)):
                xs = groups[a][:1] if a != b else groups[a][:2]
                if a != b:
                    assert bl[groups[a][0], groups[b][0]] == bool(L[a, b])
                elif len(groups[a]) >= 2:
                    assert bl[groups[a][0], groups[a][1]] == bool(L[a, a])
        cand = [(a, b) for a in range(len(groups)) for b in range(a, len(groups)) if L[a, b]]
        if not cand:
            return t
        a, b = rng.choice(cand)
        i = groups[a][0]
        j = groups[b][0] if a != b else groups[a][1]
        bs = bs.pay(i, j, q)
        T, sizes2, drop = wt.pay(T, sizes, a, b, q)
        groups = [list(g) for g in groups]
        groups[a].remove(i)
        groups[b].remove(j)
        groups = [g for g in groups if g] + [list(range(bs.nxt - q, bs.nxt))]
        sizes = sizes2
        assert [len(g) for g in groups] == sizes
        if len(bs.names) > 18:
            break
    return steps


if __name__ == '__main__':
    n = 0
    for seed in range(40):
        rng = random.Random(1000 + seed)
        m = 4
        # random independent set of the 4-cube (rejection), plus the two whole classes
        while True:
            S = {w for w in range(16) if rng.random() < 0.35}
            if S and all(bin(x ^ y).count('1') != 1 for x in S for y in S):
                break
        for startset in (S, brute.whole_class(4, 0), brute.whole_class(4, 1)):
            for q in (4, 6):
                run(seed, m, q, 4 if q == 4 else 3, startset)
                n += 1
    print('validated', n, 'random histories')
