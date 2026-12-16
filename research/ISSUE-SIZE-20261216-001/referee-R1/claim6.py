"""Claims 5-6 at r = 1, 2 from a separate mixed even six (local names 1..6, issues from 7):
(1) build the registered recipe of outputs.md for r joint tests and check every local price
    against the table there (T, c, multipliers), the joint prices, swaps in each unit, and
    the residual relation;
(2) at the designation cut (after 8r payments) check that the 24s designated names lie in
    one complete part and compute the first-touch double ratio against 5/(24s-1)."""
from fractions import Fraction as Q
from math import comb, prod
import sys
import mdd


def recipe(r, swaps=()):
    path = [(1, 2), (3, 7), (4, 8), (5, 6)]
    # supply: four crosses between the two earliest intact groups, 2r-1 times
    intact = [13, 19]                 # first slots of intact sixes in the continuing part
    nxt = 7 + 6 * 4                   # first name of the next issue (payment index 4)
    for b in range(2 * r - 1):
        g, h = intact[0], intact[1]
        intact = intact[2:]
        for d in range(4):
            path.append((g + d, h + d))
            intact.append(nxt)
            nxt += 6
    S = sorted(intact)
    assert len(S) == 4 * r
    # doubles in chronological order, with optional swaps inside units (pairs of doubles)
    order = list(range(4 * r))
    for u in swaps:                    # unit u (0-based) swaps doubles 2u, 2u+1
        order[2 * u], order[2 * u + 1] = order[2 * u + 1], order[2 * u]
    U = []
    for i in order:
        path.append((S[i], S[i] + 1))
        U.append(nxt)
        nxt += 6
    # singles: third and fourth slots of each R_i in increasing i; donor 9 then first
    # slot of the preceding single's issue
    donor = 9
    for i in range(4 * r):
        for k in (2, 3):
            path.append((S[i] + k, donor))
            donor = nxt
            nxt += 6
    for b in range(2 * r):             # activate odd-indexed U_{2b-1} (0-based U[2b])
        path.append((U[2 * b], donor))
        donor = nxt
        nxt += 6
    joints = [(S[4 * a + 1] + 4, S[4 * a + 3] + 4) for a in range(r)]
    return path, joints, S, U


def table_prices(r):
    """the outputs.md table: list of (T, c, multiplier) for the 23r local payments"""
    rows = [(6, 6, 15), (10, 10, 24), (14, 14, 15), (18, 2, 1)]
    for b in range(2 * r - 1):
        for d in range(4):
            rows.append((22 + 16 * b + 4 * d, 16 + 12 * b + 4 * d, (6 - d) ** 2))
    t0 = len(rows)
    for k in range(12 * r):
        t = t0 + k + 1
        T = 6 + 4 * (t - 1)
        c = T - (8 * r + 2)
        if k < 4 * r:
            mult = 15
        else:
            j = k - 4 * r
            mult = (16, 18)[j] if j < 2 else (24, 18)[j % 2]
        rows.append((T, c, mult))
    for b in range(2 * r):
        rows.append((6 + 80 * r + 4 * b, 4 + 72 * r + 2 * b, 36))
    for a in range(r):
        rows.append((6 + 88 * r + 4 * a, 4 + 76 * r - 8 * a, 4))
    return rows


def run(r, swaps=()):
    mg = mdd.M()
    st = mdd.seed_state(mg, 6, {2, 4}, 6)
    path, joints, S, U = recipe(r, swaps)
    rows = []
    for k, (x, y) in enumerate(path + joints):
        L, deg, e = st.menu()
        A, B = st.where[x], st.where[y]
        if not L[A, B]:
            return rows, k + 1, st, (x, y)
        parts = st.parts(L)
        c = next(len(p) for p in parts if x in p)
        mult = comb(st.size(A), 2) if A == B else st.size(A) * st.size(B)
        price = Q(1, e) * (Q(1, deg[A]) + Q(1, deg[B]))
        rows.append(dict(T=e, c=c, mult=mult, price=price, complete=(deg[A] == c - 1 and deg[B] == c - 1)))
        st = mdd.compact(st.pay(x, y))
    return rows, None, st, None


def designation_cut(s):
    mg = mdd.M()
    st = mdd.seed_state(mg, 6, {2, 4}, 6)
    path, joints, S, U = recipe(s)
    for (x, y) in path[:8 * s]:
        st = st.pay(x, y)
    L, deg, e = st.menu()
    des = [x for g in S for x in range(g, g + 6)]
    part = next(p for p in st.parts(L) if des[0] in p)
    assert set(des) <= set(part)
    c = len(part)
    complete = all(deg[st.where[x]] == c - 1 for x in part)
    ratio = Q(4 * s * 15, comb(24 * s, 2) + 24 * s * (c - 24 * s))
    return c, complete, ratio, Q(5, 24 * s - 1), Q(5, 2 * c - 24 * s - 1)


if __name__ == '__main__':
    only = sys.argv[1] if len(sys.argv) > 1 else 'all'
    for r in ((1, 2) if only == 'all' else ()):
        rows, refused, st, pair = run(r)
        tab = table_prices(r)
        ok = all(row['T'] == T and row['c'] == c and row['mult'] == m and row['price'] == Q(2, T * (c - 1)) and row['complete']
                 for row, (T, c, m) in zip(rows, tab))
        print(f'r={r}: {len(rows)} local payments paid (refused: {refused}); all match the outputs.md table: {ok}')
        if not ok:
            for k, (row, t) in enumerate(zip(rows, tab)):
                if (row['T'], row['c'], row['mult']) != t or not row['complete']:
                    print('   mismatch at', k + 1, row, t)
        print('   joint prices', [str(row['price']) for row in rows[-r:]],
              ' origin record', prod(row['price'] * row['mult'] for row in rows))
        parts = sorted(len(p) for p in st.parts())
        print('   residual parts:', {sz: parts.count(sz) for sz in sorted(set(parts))},
              f'(expect one six E_0 + {2 * r} released sixes, {6 * r - 2} pairs, one part of {4 + 68 * r})')
        for g in sorted(st.groups):
            if st.size(g) == 6:
                ws, sep = st.separate(g)
                if sep:
                    pass
        seps = [st.groups[g][0] for g in st.groups if st.size(g) == 6 and st.separate(g) == ([2, 4], True)]
        print('   separate mixed even sixes (first names):', sorted(seps))
        for u in range(2 * r):
            rr, refused, _, pair = run(r, swaps=(u,))
            print(f'   swap in unit {u}: first refusal at local payment {refused} {pair}; payments before it {len(rr)}')
    if only in ('all', 'swaps2'):
        for u in (range(4) if only == 'swaps2' else ()):
            rr, refused, st_, pair = run(2, swaps=(u,))
            del st_
            print(f'r=2 swap in unit {u}: first refusal at local payment {refused} {pair}; payments before it {len(rr)}', flush=True)
    for s in (1, 2):
        c, complete, ratio, bound, cbound = designation_cut(s)
        print(f's={s}: designated part size c={c}, complete={complete}; first-touch double ratio {ratio} '
              f'= 5/(2c-24s-1) {cbound}; bound 5/(24s-1) = {bound}; s*ratio = {s * ratio}, 5/23 = {Q(5, 23)}')
