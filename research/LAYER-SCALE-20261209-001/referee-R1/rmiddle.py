"""Referee R1: an exhaustive two-kind cover search for six-name sets, with the referee's own kind grading (no kind list).

Two five-name sets K1, K2 whose names cover a six-name S with their added names M inside both: |M| = 1 (K1 = m + four
names of S, K2 = m + four names of S, together all six) or |M| = 2 (K1 = M + A, K2 = M + B, A and B the two halves of S).
Every such pair of five-name sets on the stage is considered. A five-name set is a kind only if (sound filters) its
five names have independent nonzero signatures in the exact unpinned forced space and at most 24 distinct words appear on
it among sampled states; survivors are graded by their full 32 words (rlib.kind_of).
Run from the repository root:
  prlimit --as=8589934592 .venv/bin/python -B research/LAYER-SCALE-20261209-001/referee-R1/rmiddle.py LAW SEED S1;S2;... OUT.json
(each S as comma-separated names)
"""
from itertools import combinations
from pathlib import Path
import json
import random
import sys
import time

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rlib as L   # noqa: E402


def main():
    law, sd, Ss, outp = sys.argv[1], int(sys.argv[2]), [tuple(map(int, x.split(','))) for x in sys.argv[3].split(';')], sys.argv[4]
    t0 = time.time()
    v = L.rate_rows(law)[sd]['reads']['150']
    kn = L.regrow(law, sd, v['births'])
    names = sorted({u for k in kn for u in k})
    ix = {u: i for i, u in enumerate(names)}
    rng = random.Random(4242)
    rd = L.Reader(kn)
    rows = []
    while len(rows) < 1500:
        if rd.s.solve(assumptions=[L.lit(u, rng.random() < 0.5) for u in rng.sample(names, 8)]):
            m = rd.s.get_model(); rows.append([1 if m[u] > 0 else 0 for u in names])
    X = np.array(rows, dtype=np.float32)
    Xb = [1 - X, X]
    U = L.Forced(kn, [], rng, names=names)
    stored = {tuple(sorted(K['set'])) for K in v.get('sets') or []}
    graded = {}

    def is_kind(K):
        K = tuple(sorted(K))
        if K not in graded:
            if U.rank_of(K) < 5:
                graded[K] = None
            else:
                cols = X[:, [ix[u] for u in K]].astype(np.int64)
                codes = cols @ (1 << np.arange(5))
                if len(np.unique(codes)) > 24:
                    graded[K] = None
                else:
                    graded[K] = L.kind_of(K, rd.words(K))
        return graded[K]
    out = []
    for S in Ss:
        S = tuple(sorted(S))
        outside = [u for u in names if u not in S]
        covers = []
        kinds_seen = set()
        # |M| = 1
        n1 = 0
        for m in outside:
            ks = [A for A in combinations(S, 4) if is_kind(A + (m,))]
            n1 += len(ks)
            for A in ks:
                kinds_seen.add(tuple(sorted(A + (m,))))
            for A1, A2 in combinations(ks, 2):
                if set(A1) | set(A2) == set(S):
                    covers.append({'K1': sorted(A1 + (m,)), 'K2': sorted(A2 + (m,)), 'M': [m]})
        # |M| = 2: pattern counts for every pair (m1, m2) and each half A of S, by matrix products
        oi = [ix[u] for u in outside]
        Xo = [x[:, oi] for x in Xb]
        survivors = 0
        for A in combinations(S, 3):
            if S[0] not in A:
                continue          # each split {A, B} once
            B = tuple(u for u in S if u not in A)
            ok_side = []
            for half in (A, B):
                cols = X[:, [ix[u] for u in half]].astype(np.int64)
                code = cols @ np.array([4, 2, 1])
                cnt = np.zeros((len(oi), len(oi)), dtype=np.int32)
                for c in range(8):
                    mask = (code == c).astype(np.float32)[:, None]
                    for b1 in (0, 1):
                        left = (Xo[b1] * mask).T
                        for b2 in (0, 1):
                            cnt += ((left @ Xo[b2]) > 0)
                ok_side.append(cnt <= 24)
            both = np.triu(ok_side[0] & ok_side[1], 1)
            I, J = np.nonzero(both)
            survivors += len(I)
            for i, j in zip(I, J):
                M = (outside[i], outside[j])
                if is_kind(M + A) and is_kind(M + B):
                    covers.append({'K1': sorted(M + A), 'K2': sorted(M + B), 'M': sorted(M)})
        out.append({'S': list(S), 'covers': covers, 'kinds_with_four_of_S': sorted(kinds_seen),
                    'stored_kinds_with_four_of_S': sorted(k for k in stored if len(set(k) & set(S)) >= 4),
                    'M2_pair_survivors': survivors, 'seconds': round(time.time() - t0, 1)})
        print(sd, S, 'covers', len(covers), 'kinds with four of S', len(kinds_seen), 'M2 survivors', survivors,
              'graded', sum(1 for g in graded.values() if g is not None), round(time.time() - t0, 1), flush=True)
        Path(outp).write_text(json.dumps({'law': law, 'seed': sd, 'sets': out}) + '\n')


if __name__ == '__main__':
    main()
