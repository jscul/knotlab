"""Intuition test (not a frozen prediction): is the table rank of a division set by the rank of the off-diagonal block
of the glued free-fermion matrix (its cut-rank)?  For a free-fermion amplitude the Schmidt rank across a division is
2^(cut-rank) (the literature); the table here is the 0/1 pattern, not the amplitude.  Compares, per division type of
every state of at most three payments, the table rank (from divisions.py, capped at 5) with the cut-rank."""
import sys, os, json, itertools, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fflib import state, Tree, missing_bitmap, glued_matrix
from divisions import table, rank_of, rank_exact
from histories import histories, DRAWS
from fractions import Fraction as Fr

def rank_block(A, rows, cols):
    M = [[Fr(A[i][j]) for j in cols] for i in rows]
    if not M or not M[0]:
        return 0
    return rank_exact(M)

rng = random.Random(20261217)
cases = [[(1, 2)]] + [h for h in histories(2) if len(h) == 2] + [h for h in histories(3) if len(h) == 3] + DRAWS
agg = {}
for pairs in cases:
    h = state(pairs); T = Tree(pairs, h); n = T.n
    bm = missing_bitmap(h, T.names)
    A, base, _ = glued_matrix(T, rng)
    groups = [[T.idx[x] for x in T.exposed[v]] for v in range(T.R)]
    groups = [g for g in groups if g]
    full = (1 << n) - 1
    pairs_seen = {}
    for counts in itertools.product(*[range(len(g) + 1) for g in groups]):
        D = 0
        for g, c in zip(groups, counts):
            for k in g[:c]:
                D |= 1 << k
        if D == 0 or D == full:
            continue
        rows = [k for k in range(n) if D >> k & 1]; cols = [k for k in range(n) if not D >> k & 1]
        cr = rank_block(A, rows, cols)
        tr = rank_of(table(bm, n, D), cap=4)
        pairs_seen[(tr, cr)] = pairs_seen.get((tr, cr), 0) + 1
    for k, v in pairs_seen.items():
        agg[k] = agg.get(k, 0) + v
    print(json.dumps(dict(pairs=pairs, table_rank_vs_cut_rank={'%d,%d' % k: v for k, v in sorted(pairs_seen.items())})), flush=True)
print('ALL (table rank capped at 5, cut-rank):', {'%d,%d' % k: v for k, v in sorted(agg.items())})
