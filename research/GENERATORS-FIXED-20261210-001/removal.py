"""Seed needed or not: on a finite stretch of a chain, the medium M, the seed t and its implied copies C. For each copy
c, is c implied by M with the other copies and without t (the copies sustain one another), or only with t?"""
import json, sys
import numpy as np
from chain2 import build, all_states

def implied(K, n, u):
    S = all_states(K, n)
    x = (S >> u[0]) & 1; y = (S >> u[1]) & 1; z = (S >> u[2]) & 1
    return not ((x == y) & (y == z)).any()

def run(tm, t, copies, L):
    b = tm['b']; n = b * L
    M = build([tuple(x) for x in tm['in']], [tuple(x) for x in tm['x']], b, L)
    out = []
    for c in copies:
        others = [tuple(d) for d in copies if d != c]
        out.append({'copy': c, 'implied_with_seed_alone': implied(M + [tuple(t)], n, tuple(c)),
                    'implied_by_other_copies_without_seed': implied(M + others, n, tuple(c)),
                    'implied_by_medium_alone': implied(M, n, tuple(c))})
    return out

if __name__ == '__main__':
    L = 6
    stream = {'b': 4, 'in': [], 'x': [[0, 2, 5], [0, 5, 6], [1, 5, 7], [2, 4, 7], [3, 6, 7]]}
    sc = [(2 + 4 * i, 4 + 4 * i, 9 + 4 * i) for i in range(L - 2)]
    fuse = {'b': 3, 'in': [], 'x': [[1, 4, 5], [2, 3, 5], [0, 3, 4]]}
    from chainL import made_from
    Mf = build([], [tuple(x) for x in fuse['x']], 3, L)
    oo, fc, _ = made_from(Mf, 3 * L, 3, (0, 1, 2))
    res = {'stream': run(stream, (0, 2, 3), sc, L), 'fuse': run(fuse, (0, 1, 2), fc, L)}
    json.dump(res, open(sys.argv[1], 'w'), indent=1)
    for k, v in res.items():
        print(k, 'copies', len(v), 'needs the seed (not implied by the other copies)', sum(not r['implied_by_other_copies_without_seed'] for r in v),
              'implied by the medium alone', sum(r['implied_by_medium_alone'] for r in v))
