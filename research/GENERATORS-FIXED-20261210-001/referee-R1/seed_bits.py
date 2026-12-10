"""How much the seed removes: share of states with the seed one-colour, and -log2 of the share kept, on stretches of
the stream and the line (exact by transfer counting)."""
import json, math
import numpy as np
from chainlib import Chain
out = {}
for name, ch, seed in [('stream', Chain(4, [], [(0,2,5),(0,5,6),(1,5,7),(2,4,7),(3,6,7)]), (0,2,3)),
                       ('line', Chain(3, [], [(1,4,5),(2,3,5),(0,3,4)]), (0,1,2))]:
    M = ch.M.astype(object)
    rows = []
    for L in (3, 6, 10, 20, 40):
        # seed in the middle block m
        m = L // 2
        left = np.ones(ch.nb, dtype=object)
        for _ in range(m): left = left.dot(M)
        right = np.ones(ch.nb, dtype=object)
        for _ in range(L - 1 - m): right = M.dot(right)
        tot = sum(left[i] * right[i] for i in range(ch.nb))
        mono = sum(left[i] * right[i] for i in range(ch.nb) if ch.blocks[i][seed[0]] == ch.blocks[i][seed[1]] == ch.blocks[i][seed[2]])
        share = mono / tot
        rows.append({'L': L, 'states': int(tot), 'seed_mono_share': float(share), 'bits_removed': -math.log2(1 - share)})
    out[name] = rows
json.dump(out, open('seed_bits.json', 'w'), indent=1)
for k, v in out.items():
    for r in v: print(k, r)
