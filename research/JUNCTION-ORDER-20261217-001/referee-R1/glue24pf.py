"""Pfaffian-support check of the glued matrix with the all-ones matrix at a block of five (two 24-name states)."""
import json, random
import numpy as np
import rlib
from rlaw import System
from glue24 import build
from glue import P
for pairs in [[(1, 2), (3, 4), (5, 9), (10, 15)], [(1, 2), (3, 9), (4, 15), (10, 21)]]:
    S = System(pairs)
    B = [B for B in S.blocks() if len(B['rules']) == 5][0]
    C, base, names, brules = build(pairs, B['rules'], (0, 2, 4, 1, 3), random.Random(5))
    n = len(names)
    bm = S.missing_bitmap()
    pf = rlib.pf_all_vec(C, n, P)
    sup = np.zeros(1 << n, dtype=bool)
    sup[np.nonzero(pf)[0] ^ base] = True
    print(json.dumps(dict(pairs=pairs, block=5, pfaffian_support_equals_missing=bool((sup == bm).all()))), flush=True)
