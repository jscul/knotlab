"""R1 against density: random sets of crossing triples on one split, at three knot counts, read one layer up exactly as
the draws are (top.py's readings: part majorities, unanimity, parity). Implied knots remove no state, so a set and its
closure (which is faithful on a split) have the same states.
Usage: density.py SIZES(a,b,c) COUNTS(m1,m2,m3) SEEDS OUT.jsonl"""
import json, sys, random, collections
from itertools import product
import numpy as np
from making import states_sat

def read(K, n, parts):
    S, capped = states_sat(K, n, cap=2000000)
    S = np.concatenate([S, S ^ ((1 << n) - 1)])
    bits = ((S[:, None] >> np.arange(n)) & 1).astype(np.int8)
    maj = []
    for P in parts:
        s = bits[:, P].sum(1); maj.append(np.where(2 * s > len(P), 1, np.where(2 * s < len(P), 0, -1)))
    maj = np.stack(maj, 1); ok = (maj >= 0).all(1)
    mw = collections.Counter(''.join(map(str, r)) for r in maj[ok])
    unif = np.stack([(bits[:, P].sum(1) == 0) | (bits[:, P].sum(1) == len(P)) for P in parts], 1).all(1)
    uw = collections.Counter(''.join(str(bits[i, P[0]]) for P in parts) for i in np.flatnonzero(unif))
    par = collections.Counter(''.join(str(int(bits[i, P].sum() % 2)) for P in parts) for i in range(len(S)))
    two = np.array([sorted({int(bits[i, P[0]]) for P in parts if bits[i, P].min() == bits[i, P].max()}) == [0, 1] for i in range(len(S))])
    return {'states': int(len(S)), 'capped': capped, 'majority_words': len(mw), 'majority_one_colour_share': (mw['000'] + mw['111']) / max(1, ok.sum()),
            'unanimity_words': len(uw), 'parity_words': len(par), 'two_uniform_differ': float(two.mean())}

if __name__ == '__main__':
    sizes = [int(x) for x in sys.argv[1].split(',')]; counts = [int(x) for x in sys.argv[2].split(',')]; seeds = int(sys.argv[3])
    n = sum(sizes); parts = []; o = 0
    for s in sizes: parts.append(list(range(o, o + s))); o += s
    cross = [tuple(sorted(t)) for t in product(*parts)]
    out = open(sys.argv[4], 'w')
    for m in counts:
        for sd in range(seeds):
            K = random.Random(1000 * m + sd).sample(cross, m)
            r = {'sizes': sizes, 'knots': m, 'seed': sd, **read(K, n, parts)}
            out.write(json.dumps(r) + '\n'); out.flush(); print(json.dumps(r), flush=True)
