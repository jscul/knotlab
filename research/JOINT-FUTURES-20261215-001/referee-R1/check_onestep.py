"""Claim 2, the one-payment step, by brute force: for every table on N names with full
one-letter erasures, every payer pair and every registered question Q' on the
successor names, compare the literal answer of Q' after the payment with the literal
answer, before the payment, of the question pulled back by the rule of products.md
(re-implemented in theory.py).  Always-false pullbacks must give a false Q'."""
import json, sys, time
from itertools import combinations
import numpy as np
import rlaw, theory

def mask_to_labels(mask, names):
    return frozenset(names[i] for i in range(len(names)) if (mask >> i) & 1)

def labels_to_mask(labels, names):
    m = 0
    for x in labels:
        m |= 1 << names.index(x)
    return m

def run(N, q, pairs='all', limit=None):
    t0 = time.time()
    tables = rlaw.k2_tables(N)
    if limit:
        tables = tables[:limit]
    Hb = np.array([[(h >> w) & 1 for w in range(1 << N)] for h in tables], dtype=bool)
    QB_old = rlaw.QuestionBank(N)
    old_truth = QB_old.evaluate(Hb)
    n2 = N - 2 + q
    QB_new = rlaw.QuestionBank(n2)
    IN = rlaw.incoming(q)
    names = list(range(1, N + 1))
    plist = list(combinations(range(N), 2)) if pairs == 'all' else [(0, 1)]
    stats = dict(N=N, q=q, tables=len(tables), pairs=len(plist), successor_questions=len(QB_new.qs),
                 comparisons=0, agree=0, always_false_pullbacks=0, nonempty_successors=0,
                 pulled_shapes_seen=0)
    seen_pulled = set()
    for ia, ib in plist:
        a, b = names[ia], names[ib]
        F = list(range(N + 1, N + q + 1))
        newH = []
        for k in range(len(tables)):
            nn, nH = rlaw.pay(names, Hb[k], a, b, F, IN)
            newH.append(nH)
        newH = np.array(newH)
        stats['nonempty_successors'] += int(np.any(newH, axis=1).sum())
        new_truth = QB_new.evaluate(newH)
        for qi, Qp in enumerate(QB_new.qs):
            Ql = [(mask_to_labels(m, nn), r) for m, r in Qp]
            P = theory.pull(Ql, a, b, F)
            if P is None:
                stats['always_false_pullbacks'] += 1
                pred = np.zeros(len(tables), dtype=bool)
            else:
                key = tuple(sorted((labels_to_mask(g, names), r) for g, r in P))
                seen_pulled.add(key)
                pred = old_truth[:, QB_old.index[key]]
            stats['comparisons'] += len(tables)
            stats['agree'] += int(np.sum(pred == new_truth[:, qi]))
    stats['pulled_shapes_seen'] = len(seen_pulled)
    stats['seconds'] = round(time.time() - t0, 2)
    return stats

if __name__ == '__main__':
    jobs = [(3, 4, 'all'), (3, 6, 'all'), (4, 4, 'all'), (4, 6, 'all'), (5, 4, 'one')]
    if '--pilot' in sys.argv:
        jobs = [(3, 4, 'all'), (4, 4, 'one')]
    if '--only' in sys.argv:
        k = int(sys.argv[sys.argv.index('--only') + 1])
        jobs = [jobs[k]]
    out = []
    for N, q, p in jobs:
        s = run(N, q, p)
        print(s, file=sys.stderr, flush=True)
        out.append(s)
    print(json.dumps(out, indent=1))
