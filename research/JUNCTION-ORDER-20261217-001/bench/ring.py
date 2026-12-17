"""First step: block rank of the glued matrix with the all-ones matrix at every block (the proof's own choice), in the
five 20-name states with a block of four rules.  Reuses SHARING-LINKS-20261217-001's bench unchanged except for that one
choice, and reports which pairing of the block stays at block rank two."""
import sys, os, json, itertools, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'SHARING-LINKS-20261217-001', 'bench'))
import fflib
from fflib import state, Tree, missing_bitmap
from divisions import table, rank_of, rank_exact
from fractions import Fraction as Fr

_orig = fflib.support_matrix
def ones_at_blocks(p, zeros, rng, tries=200):
    if not zeros:
        return [[Fr(1 if i < j else -1 if i > j else 0) for j in range(p)] for i in range(p)]
    return _orig(p, zeros, rng, tries)
fflib.support_matrix = ones_at_blocks

STATES = [[(1, 2), (3, 4), (9, 15)], [(1, 2), (3, 9), (4, 10)], [(1, 2), (3, 9), (4, 15)], [(1, 2), (3, 9), (10, 15)],
          [(1, 2), (9, 10), (3, 15)]]
rng = random.Random(20261217)
for pairs in STATES:
    h = state(pairs); T = Tree(pairs, h); n = T.n
    bm = missing_bitmap(h, T.names)
    A, base, _ = fflib.glued_matrix(T, rng)
    full = (1 << n) - 1
    bi = next(i for i, B in enumerate(T.blocks) if len(B['rules']) == 4)
    ks = T.inc_of_block[bi]
    rules = [T.inc[k][0] for k in ks]
    out = []
    for G in [(0, 1), (0, 2), (0, 3)]:
        side = [rules[g] for g in G]
        D = T.name_mask(side)
        rows = [k for k in range(n) if D >> k & 1]; cols = [k for k in range(n) if not D >> k & 1]
        cr = rank_exact([[Fr(A[i][j]) for j in cols] for i in rows])
        tr = rank_of(table(bm, n, D), cap=4)
        out.append(dict(pairing=[rules[g] for g in G], with_=[r for r in rules if r not in side], table_rank=tr, block_rank=cr))
    print(json.dumps(dict(pairs=pairs, block_rules_in_listed_order=rules, links=[(a, b) for a, b, _ in T.links], pairings=out)), flush=True)
