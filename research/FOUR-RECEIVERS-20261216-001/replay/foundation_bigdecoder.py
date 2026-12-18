"""The minimum-word decoder by enumeration at the cuts of the whole-pair
reader on the two four-pair tables (ticket F, entry B543), independent code.
This includes the 28-name cut that the authors did not run.

Sequence: (1,2), then the four-payment odd reader on its issue
(9,10), (11,12), (13,15), (14,21); issue size six.
The union of the odd-per-class words is formed block by block over the low
and high halves of the word, so that no 2**28 integer array is needed.
Usage: foundation_bigdecoder.py <out.json> <max_cut>
"""
import sys, json, time
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from foundation_law import *
from foundation_law import _search
from foundation_pairs import T24, T2


def retained_partitions(T, N, h, pc):
    Mw = np.nonzero(T & (pc == h))[0]
    parts = []
    for w in Mw.tolist():
        ones = [i for i in range(N) if (w >> i) & 1]
        zeros = [i for i in range(N) if not (w >> i) & 1]
        cand = {}
        ok = True
        for v in zeros:
            c = [k for k, o in enumerate(ones) if o < v and T[w ^ (1 << o) ^ (1 << v)]]
            if not c:
                ok = False
                break
            cand[v] = c
        if not ok:
            continue
        _search(T, w, ones, zeros, 0, [[o] for o in ones], cand, parts, N)
    return parts, len(Mw)


def union_blocks(parts, N):
    lo_bits = N // 2
    hi_bits = N - lo_bits
    plo = popcount_table(lo_bits)
    phi = popcount_table(hi_bits)
    ilo = np.arange(1 << lo_bits)
    ihi = np.arange(1 << hi_bits)
    U = np.zeros((1 << hi_bits, 1 << lo_bits), dtype=bool)
    for P in parts:
        h = len(P)
        A = np.zeros(1 << lo_bits, dtype=np.int64)
        B = np.zeros(1 << hi_bits, dtype=np.int64)
        for k, Cl in enumerate(P):
            mlo = sum(1 << i for i in Cl if i < lo_bits)
            mhi = sum(1 << (i - lo_bits) for i in Cl if i >= lo_bits)
            A |= (plo[ilo & mlo].astype(np.int64) & 1) << k
            B |= (phi[ihi & mhi].astype(np.int64) & 1) << k
        full = (1 << h) - 1
        order_a = np.argsort(A, kind='stable')
        sa = A[order_a]
        order_b = np.argsort(B, kind='stable')
        sb = B[order_b]
        for v in np.unique(sa):
            rows = order_a[np.searchsorted(sa, v, 'left'):np.searchsorted(sa, v, 'right')]
            u = full ^ v
            cols = order_b[np.searchsorted(sb, u, 'left'):np.searchsorted(sb, u, 'right')]
            if len(cols):
                U[np.ix_(cols, rows)] = True
    return U.reshape(-1)


def main():
    out = sys.argv[1]
    max_cut = int(sys.argv[2])
    reader = [(1, 2), (9, 10), (11, 12), (13, 15), (14, 21)]
    res = []
    for name, f in (('T2', T2), ('T24', T24)):
        st = seed_state(8, f)
        for t, (a, b) in enumerate(reader[:max_cut]):
            st = pay(st, a, b, 6)
            N, h = st.N, 2 + t + 1
            t0 = time.time()
            pc = popcount_table(N)
            parts, nM = retained_partitions(st.T, N, h, pc)
            t1 = time.time()
            U = union_blocks(parts, N)
            exact = bool(np.array_equal(U, st.T))
            row = dict(table=name, after=t + 1, N=N, h=h, least_words=nM,
                       retained_partitions=len(parts), output=int(U.sum()),
                       missing=int(st.T.sum()), superset=bool(np.all(U | ~st.T)),
                       exact=exact, seconds_search=round(t1 - t0, 1),
                       seconds_union=round(time.time() - t1, 1))
            print(row, flush=True)
            res.append(row)
            del pc
    json.dump(res, open(out, 'w'), indent=1)


if __name__ == '__main__':
    main()
