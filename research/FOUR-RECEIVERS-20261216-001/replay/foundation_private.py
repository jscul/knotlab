"""Arbitrary-start control (ticket F, entry B543): does a piece made by a
double of one fixed pair keep a witness of the other sign under every private
tape that is legal on the actual table? Independent code.

The piece's actual private table starts from the two-name seed with the
opposite words {01,10} missing (sign one); the other sign starts from
{00,11} missing (sign zero). Both are carried through the same payments.
Every sequence legal on the sign-one table is walked to the stated length
(reductions: literal twins of the pair of tables, identical byte tables).
Usage: foundation_private.py <out.json> q:depth ...
"""
import sys, json, hashlib, time
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from foundation_law import *


def twin_pair(s1, s0):
    t1 = twin_classes(s1)
    # keep only transpositions that are automorphisms of both tables
    N = s1.N
    V1, V0 = s1.T.reshape((2,) * N), s0.T.reshape((2,) * N)
    parent = list(range(N))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for i in range(N):
        for j in range(i + 1, N):
            if t1[i] != t1[j] or find(i) == find(j):
                continue
            if np.array_equal(np.swapaxes(V0, N - 1 - i, N - 1 - j), V0):
                parent[find(j)] = find(i)
    return [find(i) for i in range(N)]


def run(q, depth):
    s1 = State([1, 2], np.array([False, True, True, False]), [], 3)   # {01,10} missing
    s0 = State([1, 2], np.array([True, False, False, True]), [], 3)   # {00,11} missing
    s1, s0 = pay(s1, 1, 2, q), pay(s0, 1, 2, q)
    seen = set()
    stats = {}
    fails = []

    def visit(a1, a0, r, seq):
        key = hashlib.sha1(a1.T.tobytes() + a0.T.tobytes()).hexdigest()
        if key in seen:
            return
        seen.add(key)
        st = stats.setdefault(r, dict(states=0, sign0_present=0, sign0_absent=0, stopped=0))
        st['states'] += 1
        if a0.T.any():
            st['sign0_present'] += 1
        else:
            st['sign0_absent'] += 1
            fails.append(seq)
        if r == depth:
            return
        lp = legal_pairs(a1)
        if not lp:
            st['stopped'] += 1
            return
        tw = twin_pair(a1, a0)
        reps = {}
        for i, j in lp:
            reps.setdefault((min(tw[i], tw[j]), max(tw[i], tw[j]), tw[i] == tw[j]), (i, j))
        for i, j in reps.values():
            a, b = a1.names[i], a1.names[j]
            visit(pay(a1, a, b, q), pay(a0, a, b, q), r + 1, seq + [[a, b]])
    t = time.time()
    visit(s1, s0, 1, [[1, 2]])
    return dict(q=q, depth=depth, stats={str(k): v for k, v in sorted(stats.items())},
                failures=fails[:20], seconds=round(time.time() - t, 1))


if __name__ == '__main__':
    res = []
    for spec in sys.argv[2:]:
        q, d = map(int, spec.split(':'))
        r = run(q, d)
        print(r, flush=True)
        res.append(r)
    json.dump(res, open(sys.argv[1], 'w'), indent=1)
