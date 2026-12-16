"""Validate the decision-diagram engine: against explicit word sets (short histories) and
against weight tables (longer histories), on named and symmetric starts."""
import random
import numpy as np
from math import comb, prod
import brute
import wt
import mdd


def mdd_to_table(st):
    gs = sorted(st.groups)
    sizes = [st.size(A) for A in gs]
    T = np.zeros([s + 1 for s in sizes], bool)
    m = st.m

    def rec(f, i, idx):
        if f == 0:
            return
        if i == len(gs):
            T[tuple(idx)] = True
            return
        A = gs[i]
        if m.lev(f) == A:
            for w, c in enumerate(m.nodes[f][1]):
                rec(c, i + 1, idx + [w])
        else:
            for w in range(sizes[i] + 1):
                rec(f, i + 1, idx + [w])
    rec(st.H, 0, [])
    return T, sizes


def check_vs_brute(seed, startset, q, steps):
    rng = random.Random(seed)
    mg = mdd.M()
    st = mdd.named_state(mg, 4, startset, q)
    bs = brute.start(4, startset)
    for t in range(steps):
        L, deg, e = st.menu()
        bl, bdeg, be = bs.menu()
        assert e == be
        for A, xs in st.groups.items():
            for x in xs:
                assert deg[A] == bdeg[x]
        assert mg.count(st.H, sorted(st.groups), {A: st.size(A) for A in st.groups}) == len(bs.missing)
        legal = [(x, y) for x in bs.names for y in bs.names if x < y and bl[x, y]]
        if not legal:
            return
        x, y = rng.choice(legal)
        assert st.legal(x, y)
        st, bs = st.pay(x, y), bs.pay(x, y, q)
        if len(bs.names) > 12:
            return


def check_vs_wt(seed, m, b, q, steps):
    rng = random.Random(seed)
    mg = mdd.M()
    st = mdd.seed_state(mg, m, {w for w in range(m + 1) if w % 2 == b}, q)
    T, sizes = wt.symmetric(m, {w for w in range(m + 1) if w % 2 == b}), [m]
    gorder = [0]
    for t in range(steps):
        T2, s2 = mdd_to_table(st)
        assert s2 == sizes and np.array_equal(T2, T)
        L, deg, e = st.menu()
        L2, deg2, e2 = wt.menu(T, sizes)
        assert e == e2
        gs = sorted(st.groups)
        for i, A in enumerate(gs):
            assert deg[A] == deg2[i]
        cand = [(i, j) for i in range(len(gs)) for j in range(i, len(gs)) if L2[i, j]]
        if not cand:
            return
        i, j = rng.choice(cand)
        A, B = gs[i], gs[j]
        x = st.groups[A][0]
        y = st.groups[B][0] if A != B else st.groups[A][1]
        st = st.pay(x, y)
        T, sizes, _ = wt.pay(T, sizes, i, j, q)
        if T.size > 3_000_000:
            return


if __name__ == '__main__':
    n = 0
    for seed in range(30):
        rng = random.Random(500 + seed)
        while True:
            S = {w for w in range(16) if rng.random() < 0.35}
            if S and all(bin(x ^ y).count('1') != 1 for x in S for y in S):
                break
        for startset in (S, brute.whole_class(4, 0), brute.whole_class(4, 1)):
            for q in (4, 6):
                check_vs_brute(seed, startset, q, 5)
                n += 1
    for seed in range(20):
        for b in (0, 1):
            for q in (4, 6):
                check_vs_wt(seed, 4, b, q, 8)
                n += 1
    print('validated', n, 'histories')
