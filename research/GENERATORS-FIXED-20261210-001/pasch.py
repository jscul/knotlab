"""G3 (b, c): on each three-part draw, what one added crossing knot implies, against Pasch completion alone, and how
many nearly complete Pasch halves the stage holds against matched random sets.

A box is {a,a'} x {b,b'} x {c,c'} on the split; its eight crossing triples split into two halves of four (by the parity
of the choices). Pasch completion: when a half is all knots, write the other half (the order-free study's Proposition
6: four knots of a half imply the other four). For an order-only crossing t (every crossing addition is order-only on a
three-part stage), the implied set is read from the states (L1) and the Pasch closure of S + t is computed separately;
the share of implied triples the Pasch closure reaches is reported.
Near-complete halves: for each unwritten crossing triple u, the number of halves through u whose other three triples
are knots (u would complete them). The same count on 20 random sets of crossing triples of the same size on the same
split (seeded), unclosed.
Usage: pasch.py DRAW.json SPLIT.json OUT.jsonl [SEED]"""
import json, random, sys, time
from itertools import combinations, product
import numpy as np
from making import states_sat

def halves_through(u, parts_of, part_lists):
    """For crossing u = (a, b, c) in part order, yield the other three triples of each half through u."""
    a, b, c = u
    A, B, C = part_lists
    for a2 in A:
        if a2 == a: continue
        for b2 in B:
            if b2 == b: continue
            for c2 in C:
                if c2 == c: continue
                yield ((a, b2, c2), (a2, b, c2), (a2, b2, c))

def ordered(t, part):
    return tuple(sorted(t, key=lambda v: part[v]))

def near_halves(K, part, plists):
    have = {ordered(k, part) for k in K}
    A, B, C = plists
    counts = []
    for u in product(A, B, C):
        if u in have: continue
        counts.append(sum(1 for h in halves_through(u, part, plists) if all(x in have for x in h)))
    return counts

def pasch_closure(K, part, plists):
    """Pasch completions to the end, incrementally: only boxes through a newly written triple are looked at."""
    have = {ordered(k, part) for k in K}
    A, B, C = plists
    queue = list(have)
    while queue:
        a, b, c = queue.pop()
        for a2 in A:
            if a2 == a: continue
            for b2 in B:
                if b2 == b: continue
                for c2 in C:
                    if c2 == c: continue
                    # the half through (a,b,c) in this box, and the other half
                    h = [(a, b, c), (a, b2, c2), (a2, b, c2), (a2, b2, c)]
                    o = [(a2, b2, c2), (a2, b, c), (a, b2, c), (a, b, c2)]
                    if all(x in have for x in h):
                        for x in o:
                            if x not in have: have.add(x); queue.append(x)
                    if all(x in have for x in o):
                        for x in h:
                            if x not in have: have.add(x); queue.append(x)
    return have

def main():
    d = json.load(open(sys.argv[1])); sp = json.load(open(sys.argv[2]))['splits']; out = open(sys.argv[3], 'w')
    seed = int(sys.argv[4]) if len(sys.argv) > 4 else 1
    n = d['n']
    for j, K in enumerate(d['stages']):
        if sp[j]['missing_knots'] != 0: continue
        t0 = time.time()
        part = sp[j]['split']; plists = [[v for v in range(n) if part[v] == c] for c in range(3)]
        K = [tuple(k) for k in K]
        have = {ordered(k, part) for k in K}
        # states and one-colour sets of crossing triples
        S, capped = states_sat(K, n)
        S = np.concatenate([S, S ^ ((1 << n) - 1)])
        bits = ((S[:, None] >> np.arange(n)) & 1).astype(np.uint8)
        cross = list(product(*plists))
        cidx = {u: i for i, u in enumerate(cross)}
        ca = np.array(cross)
        x, y, z = bits[:, ca[:, 0]], bits[:, ca[:, 1]], bits[:, ca[:, 2]]
        mono = (x == y) & (y == z)                       # states x crossing
        unw = [i for i, u in enumerate(cross) if u not in have]
        M = np.packbits(mono[:, unw].T, axis=1)
        tot_impl = tot_pasch_hit = 0; sizes = []; pasch_sizes = []
        for jj, i in enumerate(unw):
            inside = ~((M & ~M[jj]).any(axis=1)); inside[jj] = False
            impl = {cross[unw[k]] for k in np.flatnonzero(inside)}
            pc = pasch_closure(K + [cross[i]], part, plists) - have - {cross[i]}
            sizes.append(len(impl)); pasch_sizes.append(len(pc))
            tot_impl += len(impl); tot_pasch_hit += len(impl & pc)
            assert pc <= impl, 'Pasch closure outside the implied set'
        nh = near_halves(K, part, plists)
        rng = random.Random(seed * 1000 + j)
        rand = []
        for r in range(20):
            R = rng.sample(cross, len(K))
            rand.append(float(np.mean(near_halves(R, part, plists))))
        rec = {'n': n, 'member': j, 'knots': len(K), 'sizes': [len(p) for p in plists], 'unwritten_crossing': len(unw),
               'implied_mean': float(np.mean(sizes)), 'implied_max': int(max(sizes)), 'implied_zero_share': float(np.mean(np.array(sizes) == 0)),
               'pasch_mean': float(np.mean(pasch_sizes)), 'pasch_share_of_implied': (tot_pasch_hit / tot_impl) if tot_impl else None,
               'near_halves_mean': float(np.mean(nh)), 'near_halves_random_mean': float(np.mean(rand)), 'near_halves_random_sd': float(np.std(rand)),
               'secs': round(time.time() - t0, 1)}
        out.write(json.dumps(rec) + '\n'); out.flush(); print(json.dumps(rec), flush=True)

if __name__ == '__main__':
    main()
