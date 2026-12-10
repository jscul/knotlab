"""T5: for every carrying template of G1 (its first carrying seed), on five blocks: the seed's implied triples, and for
each, whether the medium with the other implied triples and without the seed still implies it (held by the others) or
not (needs the seed). Usage: removal_all.py G1.out OUT.jsonl"""
import json, sys
import numpy as np
from chain2 import build, all_states
from chainL import made_from

def implied(S, u):
    x = (S >> u[0]) & 1; y = (S >> u[1]) & 1; z = (S >> u[2]) & 1
    return not ((x == y) & (y == z)).any()

rows = [json.loads(l) for l in open(sys.argv[1])][1:]
out = open(sys.argv[2], 'w'); L = 5
for r in rows:
    b = r['b']; n = b * L
    M = build([tuple(x) for x in r['in']], [tuple(x) for x in r['x']], b, L)
    t = tuple(r['carriers'][0]['t'])
    oo, made, _ = made_from(M, n, b, t)
    held = 0
    for c in made:
        S = all_states(M + [m for m in made if m != c], n)
        held += implied(S, c)
    rec = {'b': b, 'x': r['x'], 'in': r['in'], 't': t, 'order_only': oo, 'implied': len(made), 'held_by_others': held, 'need_seed': len(made) - held}
    out.write(json.dumps(rec) + '\n'); out.flush()
