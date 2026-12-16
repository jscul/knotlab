"""Claim 7: compare the ordinary process (with and without links) to the law's parts.
(a) registered paths, (b) the seed control, (c) seeded free draws from the original
eight under the law's own weighting, (d) exhaustive search of all origin histories from
the original eight up to a depth, for the first payment where the parts differ."""
import random
import sys
import time
from fractions import Fraction as Q
import mdd
from ordinary import Ordinary
import claim5

OFF = 38


def law_parts(st):
    return sorted(tuple(p) for p in st.parts())


def seed_pair():
    mg = mdd.M()
    st = mdd.seed_state(mg, 8, {2, 4, 6}, 6)
    ords = [Ordinary({0: range(1, 9)}, {0: False}, [range(1, 9)], 6, links=L, seed_links=S)
            for L, S in ((True, False), (False, False), (True, True))]
    return mg, st, ords


def follow(path):
    """returns first step index (1-based) where linked / unlinked parts differ from law"""
    mg, st, ords = seed_pair()
    first = [None, None, None]
    for k, (x, y) in enumerate(path):
        assert st.legal(x, y), (k, x, y)
        gid = st.gid
        new = tuple(range(st.nxt, st.nxt + 6))
        st = st.pay(x, y)
        lp = law_parts(st)
        for i in range(3):
            if first[i] is not None:
                continue
            if not ords[i].legal(x, y):
                first[i] = k + 1
                continue
            ords[i] = ords[i].pay(x, y, gid, new)
            if ords[i].partition() != lp:
                first[i] = k + 1
    return first, st, ords


def registered():
    out = {}
    out['seed_control'] = follow([(1, 2), (3, 4), (5, 9), (6, 21)])[0]
    for key, order in claim5.ORDERS.items():
        path = claim5.ENTRANCE + [(x + OFF, y + OFF) for x, y in claim5.local_path(order)]
        for label, extra in (('joint', [(41, 53)]), ('instead', [(80, 86)]), ('instead_then_joint', [(80, 86), (41, 53)])):
            ex = [(x + OFF, y + OFF) for x, y in extra]
            # only legal continuations
            try:
                first, st, ords = follow(path + ex)
            except AssertionError:
                first = 'refused by the law'
            out[key, label] = first
    return out


def free(runs, steps, seed):
    rng = random.Random(seed)
    res = []
    for r in range(runs):
        mg, st, ords = seed_pair()
        first = [None, None, None]
        hist = []
        for k in range(steps):
            L, deg, e = st.menu()
            gs = sorted(st.groups)
            cands, wts = [], []
            for i, A in enumerate(gs):
                for B in gs[i:]:
                    if L[A, B]:
                        nA, nB = st.size(A), st.size(B)
                        cnt = nA * (nA - 1) // 2 if A == B else nA * nB
                        cands.append((A, B))
                        wts.append(cnt * (1 / deg[A] + 1 / deg[B]))
            A, B = rng.choices(cands, wts)[0]
            x = st.groups[A][0]
            y = st.groups[B][0] if A != B else st.groups[A][1]
            gid, new = st.gid, tuple(range(st.nxt, st.nxt + 6))
            st = st.pay(x, y)
            hist.append((x, y))
            lp = law_parts(st)
            for i in range(3):
                if first[i] is None:
                    if not ords[i].legal(x, y):
                        first[i] = (k + 1, list(hist))
                        continue
                    ords[i] = ords[i].pay(x, y, gid, new)
                    if ords[i].partition() != lp:
                        first[i] = (k + 1, list(hist))
            if all(f is not None for f in first):
                break
            if len(mg.m_shift) > 2_000_000:
                mg.clear()
        res.append(first)
    return res


def exhaustive(depth):
    """BFS over origin histories (one representative pair per class of groups)"""
    mg, st, ords = seed_pair()
    frontier = [(st, ords, [])]
    found = [None, None, None]
    for d in range(1, depth + 1):
        nxt = []
        for st, os_, hist in frontier:
            L, deg, e = st.menu()
            gs = sorted(st.groups)
            for i, A in enumerate(gs):
                for B in gs[i:]:
                    if not L[A, B]:
                        continue
                    x = st.groups[A][0]
                    y = st.groups[B][0] if A != B else st.groups[A][1]
                    gid, new = st.gid, tuple(range(st.nxt, st.nxt + 6))
                    s2 = st.pay(x, y)
                    lp = law_parts(s2)
                    h2 = hist + [(x, y)]
                    new_os = []
                    for i, o in enumerate(os_):
                        if o is None or not o.legal(x, y):
                            new_os.append(None)
                            continue
                        a = o.pay(x, y, gid, new)
                        if a.partition() != lp:
                            if found[i] is None:
                                found[i] = (d, h2, a.partition(), lp)
                            a = None
                        new_os.append(a)
                    nxt.append((s2, new_os, h2))
        frontier = nxt
        print(f'  depth {d}: {len(frontier)} histories; first divergence linked: '
              f'{found[0][:2] if found[0] else None}; unlinked: {found[1][:2] if found[1] else None};'
              f' seed-linked: {found[2][:2] if found[2] else None}', flush=True)
        if all(found):
            break
    return found


if __name__ == '__main__':
    t0 = time.time()
    print('registered paths (first differing payment, linked / unlinked; None = never):')
    for k, v in registered().items():
        print('  ', k, v)
    print(f'{time.time() - t0:.1f}s')
    depth = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    print('exhaustive from the original eight:')
    f = exhaustive(depth)
    for i, lab in enumerate(['linked', 'unlinked', 'seed-linked']):
        if f[i]:
            d, h, op, lp = f[i]
            print(f'  {lab}: depth {d}, history {h}')
            print(f'     ordinary parts sizes {sorted(len(p) for p in op)}  law parts sizes {sorted(len(p) for p in lp)}')
            print(f'     ordinary {op}')
            print(f'     law      {lp}')
    print(f'{time.time() - t0:.1f}s')
    runs, steps, seed = 100, 40, 11
    res = free(runs, steps, seed)
    for i, lab in enumerate(['linked', 'unlinked', 'seed-linked']):
        ks = [r[i][0] for r in res if r[i]]
        print(f'free draws ({runs} runs, {steps} payments, seed {seed}) {lab}: diverged in {len(ks)} runs;'
              f' first-divergence payments: min {min(ks) if ks else None}, median {sorted(ks)[len(ks)//2] if ks else None}')
    for i, lab in enumerate(['linked', 'seed-linked']):
        ex = [r[2 * i] for r in res if r[2 * i]]
        if ex:
            k, h = min(ex, key=lambda z: z[0])
            print(f'  earliest {lab} divergence history:', h)
        print(f'  {lab}: runs never diverging within {steps}:', sum(1 for r in res if not r[2 * i]))
    print(f'{time.time() - t0:.1f}s')
