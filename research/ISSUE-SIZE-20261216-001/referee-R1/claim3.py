"""Claim 3 checks at q = 6 (and the m = 2 case).
(a) exact D_n from four names (even draw, odd rival) and from two names;
(b) the tracked form (2) of four.md and menu equality on seeded random histories after
    the cut (1,2),(3,4),(cross), by direct computation on both tables;
(c) a search for a finite continuation from that cut that odd refuses;
(d) a concrete lower bound on the protected event."""
import random
import sys
import time
from fractions import Fraction as Q
from math import comb, prod
import mdd


def cut(mg, b, q=6):
    st = mdd.seed_state(mg, 4, {w for w in range(5) if w % 2 == b}, q)
    probs = []
    for (x, y) in [(1, 2), (3, 4), (5, 11)]:
        L, deg, e = st.menu()
        A, B = st.where[x], st.where[y]
        nA, nB = st.size(A), st.size(B)
        cnt = comb(nA, 2) if A == B else nA * nB
        probs.append(cnt * Q(1, e) * (Q(1, deg[A]) + Q(1, deg[B])) if L[A, B] else Q(0))
        st = st.pay(x, y)
    return st, probs


def form_check(sts, tracked, h):
    """sts = (even state, odd state) on one manager with identical groups"""
    m = sts[0].m
    T0, T1 = sts[0].H, sts[1].H
    sizes = {g: sts[0].size(g) for g in sts[0].groups}
    U = m.OR(T0, T1)
    ok = m.AND(T0, T1) == 0
    for b, T in ((0, T0), (1, T1)):
        ok &= T == m.AND(U, mdd.parity(m, sizes, b + h))
    Mp = 1
    for g in tracked:
        Mp = m.AND(Mp, mdd.mixed(m, g, sizes[g]))
    Bz = mdd.exists(m, U, set(tracked))
    ok &= U == m.AND(Bz, Mp)
    ok &= mdd.exists(m, T0, set(tracked)) == mdd.exists(m, T1, set(tracked)) == Bz
    return ok


def random_histories(runs, steps, seed, q=6):
    rng = random.Random(seed)
    stats = dict(steps=0, form_ok=0, menus_equal_when_3=0, checked_3=0, refusals=0, min_tracked=99)
    for r in range(runs):
        mg = mdd.M()
        se, _ = cut(mg, 0)
        so, _ = cut(mg, 1)
        assert se.groups == so.groups
        tracked = [g for g in se.groups]          # U1'(5), U2'(5), U3(6)
        h = 3
        for k in range(steps):
            ok = form_check((se, so), tracked, h)
            stats['steps'] += 1
            stats['form_ok'] += ok
            Le, de, ee = se.menu()
            Lo, do, eo = so.menu()
            if len(tracked) >= 3:
                stats['checked_3'] += 1
                stats['menus_equal_when_3'] += (Le == Lo)
            stats['min_tracked'] = min(stats['min_tracked'], len(tracked))
            gs = sorted(se.groups)
            cands, wts = [], []
            for i, A in enumerate(gs):
                for B in gs[i:]:
                    if Le[A, B]:
                        nA, nB = se.size(A), se.size(B)
                        cnt = nA * (nA - 1) // 2 if A == B else nA * nB
                        cands.append((A, B))
                        wts.append(cnt * (1 / de[A] + 1 / de[B]))
            A, B = rng.choices(cands, wts)[0]
            x = se.groups[A][0]
            y = se.groups[B][0] if A != B else se.groups[A][1]
            if not Lo[A, B]:
                stats['refusals'] += 1
                break
            U = se.gid
            tA, tB = A in tracked, B in tracked
            se, so = se.pay(x, y), so.pay(x, y)
            h += 1
            # bookkeeping rules of four.md, equation (2)
            if A == B:
                if tA:
                    tracked.remove(A)          # R and U move to B(z)
            elif tA or tB:
                tracked.append(U)
                for g in (A, B):
                    if g in tracked and (g not in se.groups or se.size(g) <= 2):
                        tracked.remove(g)
            tracked = [g for g in tracked if g in se.groups]
            if len(mg.m_shift) > 1_500_000:
                mg.clear()
    return stats


def separating_search(depth):
    """breadth-first over origin choices from the cut; a continuation legal on even whose
    last payment odd refuses"""
    mg = mdd.M()
    se, _ = cut(mg, 0)
    so, _ = cut(mg, 1)
    frontier = [(se, so, [])]
    seen = set()
    for d in range(1, depth + 1):
        nxt = []
        for se, so, hist in frontier:
            Le, de, ee = se.menu()
            gs = sorted(se.groups)
            for i, A in enumerate(gs):
                for B in gs[i:]:
                    if not Le[A, B]:
                        continue
                    x = se.groups[A][0]
                    y = se.groups[B][0] if A != B else se.groups[A][1]
                    if not so.legal(x, y):
                        return d, hist + [(x, y)]
                    a, b = se.pay(x, y), so.pay(x, y)
                    key = (a.H, b.H, tuple(sorted((g, a.size(g)) for g in a.groups)))
                    if key in seen:
                        continue
                    seen.add(key)
                    nxt.append((a, b, hist + [(x, y)]))
        frontier = nxt
        print(f'  separating search depth {d}: {len(frontier)} distinct continuations, none refused', flush=True)
    return None


def lower_bound(pA, L=41, q=6):
    best = None
    for k in range(16, 200):
        W = 10 + 2 * k
        if W < L:
            continue
        pk = prod(Q(10 + 2 * t, 15 + 2 * t) for t in range(k))
        exitb = 2 ** (-(W - L + 1) / (q - 2))
        lb = float(pA) * float(pk) * (1 - exitb)
        if best is None or lb > best[0]:
            best = (lb, k, float(pk), exitb)
    return best


if __name__ == '__main__':
    t0 = time.time()
    mg = mdd.M()
    se, pe = cut(mg, 0)
    so, po = cut(mg, 1)
    print('cut (1,2),(3,4),(5,11): origin prices even', [str(p) for p in pe], 'odd', [str(p) for p in po])
    pA = min(prod(pe), prod(po))
    print('P(prefix) even', prod(pe), 'odd', prod(po))
    lb = lower_bound(pA)
    print(f'lower bound on the protected common event: {lb[0]:.3e} (k={lb[1]} good hits, '
          f'product {lb[2]:.4e}, exit bound {lb[3]:.4f})')
    runs, steps, seed = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    st = random_histories(runs, steps, seed)
    print(f'random histories after the cut ({runs} runs x {steps} payments, seed {seed}):', st, f'{time.time()-t0:.1f}s')
    d = int(sys.argv[4]) if len(sys.argv) > 4 else 3
    res = separating_search(d)
    print('separating continuation from the cut:', res, f'{time.time()-t0:.1f}s')
