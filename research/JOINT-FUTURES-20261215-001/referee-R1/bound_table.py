"""Longest witness needed, over ordered pairs of admissible tables on N names whose answers
are not included, when the witness is the prescribed sequence of the cheapest differing
question: (a) with the table of products.md, (b) with the cheaper required-even pair
(q - 1 payments; validated in check_shortest.py).  Compared with (q-1)N - q + 2."""
import json
import numpy as np
import rlaw, theory, check_shortest as cs

out = []
for N in (3, 4):
    tabs = rlaw.k2_tables(N)
    Hb = np.array([[(h >> w) & 1 for w in range(1 << N)] for h in tabs], dtype=bool)
    QB = rlaw.QuestionBank(N)
    T = QB.evaluate(Hb)
    # collapse tables with equal answers
    U, inv = np.unique(np.packbits(T, axis=1), axis=0, return_inverse=True)
    Tu = np.unpackbits(U, axis=1)[:, :len(QB.qs)].astype(bool)
    for q in (4, 6):
        costA = []; costB = []
        for qq in QB.qs:
            Ql = [(frozenset(i + 1 for i in range(N) if (m >> i) & 1), r) for m, r in qq]
            costA.append(sum(theory.cost(len(g), r, q) for g, r in Ql) if qq else 10**9)
            costB.append(len(cs.implement_cheap(Ql, N + 1, q)) if qq else 10**9)
        costA = np.array(costA); costB = np.array(costB)
        worstA = worstB = 0
        for i in range(len(Tu)):
            d = Tu[i][None, :] & ~Tu                       # questions true at i, false at j
            has = d.any(axis=1)
            if not has.any():
                continue
            mA = np.where(d, costA[None, :], 10**9).min(axis=1)[has].max()
            mB = np.where(d, costB[None, :], 10**9).min(axis=1)[has].max()
            worstA = max(worstA, int(mA)); worstB = max(worstB, int(mB))
        out.append(dict(N=N, q=q, answer_classes=len(Tu), bound=(q - 1) * N - q + 2,
                        longest_needed_with_stated_table=worstA, longest_needed_with_cheaper_pair=worstB))
print(json.dumps(out, indent=1))
