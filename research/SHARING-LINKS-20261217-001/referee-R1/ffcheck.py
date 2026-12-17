"""Ticket B, referee's own route.  For each state: (1) BEYOND-EIGHT's local tables vs words.py (exhaustive);
(2) the referee's glued matrix (own blocks, own node matrices by twist-and-pivot, one coupled matrix, one-shot Schur
complement) over GF(P): every principal Pfaffian vs the table (exhaustive); (3) sampled sets checked by the Pfaffian of
the uncontracted coupled matrix on S plus all internal places (no Schur complement at all)."""
import sys, json, time, random
import numpy as np
from rlib import (law, replay, living, bitmap, law_net, coupled, schur_all, pf_all_vec, det_nz, P1, P2)


def table_bitmap(net, names):
    n = len(names)
    pos = {x: k for k, x in enumerate(names)}
    W = np.arange(1 << n, dtype=np.int64)
    bit = {x: ((W >> pos[x]) & 1).astype(np.uint8) for x in names}
    q = {}
    for v in range(net.R):
        s = np.ones(1 << n, dtype=np.uint8)            # t_v = 1 (O)
        for x in net.exposed[v]:
            s ^= bit[x]
        q[v] = s
    tot = np.zeros(1 << n, dtype=np.uint8)
    for v in range(net.R):
        tot ^= q[v]
    ok = tot.astype(bool)
    y = []
    for k in range(len(net.inc)):
        s = np.zeros(1 << n, dtype=np.uint8)
        for w in net.side[k]:
            s ^= q[w]
        y.append(s)
    for v in range(net.R):
        row = [bit[x] for x in net.exposed[v]] + [y[k] for k in net.inc_rule[v]]
        mask = [1] * len(net.exposed[v]) + [net.inc[k][2] % 2 for k in net.inc_rule[v]]
        par = np.zeros(1 << n, dtype=np.uint8)
        allz = np.ones(1 << n, dtype=bool)
        ism = np.ones(1 << n, dtype=bool)
        for r, m in zip(row, mask):
            par ^= r
            allz &= (r == 0)
            ism &= (r == m)
        ok &= (par == 0) & ~allz & ~ism
    for bi, B in enumerate(net.blocks):
        par = np.zeros(1 << n, dtype=np.uint8)
        for k in net.inc_block[bi]:
            par ^= y[k]
        ok &= (par == (len(B['rules']) - 1) % 2)
    return ok


def check(pairs, rng, p=P1, nsample=300, exhaustive=True):
    t0 = time.time()
    h = replay(pairs)
    names = living(h)
    n = len(names)
    net = law_net(pairs, h)
    assert net.ext == [x for v in range(net.R) for x in net.exposed[v]]
    res = dict(pairs=pairs, n=n, rules=net.R, blocks=sorted(len(B['rules']) for B in net.blocks))
    bm = bitmap(h, names) if exhaustive else None
    if exhaustive:
        res['words'] = int(bm.sum())
        tb = table_bitmap(net, names)
        res['tables_equal'] = bool((tb == bm.astype(bool)).all())
    # base word: a missing word from a random descent of the diagram
    word0 = {}
    node = h
    while node > 1:
        i, a, b = law.nodes[node]
        if a and b:
            c = rng.randrange(2)
        else:
            c = 0 if a else 1
        word0[i] = c
        node = b if c else a
    M, ext, internal = coupled(net, word0, rng, p)
    C = schur_all(M, ext, internal, p)
    # reorder C from net.ext order to names order
    order = [net.ext.index(x) for x in names]
    C = C[np.ix_(order, order)]
    base = sum(word0[x] << k for k, x in enumerate(names))
    if exhaustive:
        pf = pf_all_vec(C, n, p)
        sup = np.zeros(1 << n, dtype=bool)
        idx = np.nonzero(pf)[0]
        sup[idx ^ base] = True
        res['pfaffian_equal'] = bool((sup == bm.astype(bool)).all())
        res['pf_support'] = int(sup.sum())
    # sampled check without any Schur complement: Pf(M[S + internal]) != 0  <=>  missing
    pos = {x: k for k, x in enumerate(names)}
    extpos = {x: ext[j] for j, x in enumerate(net.ext)}
    agree = tested = miss = 0
    for t in range(nsample):
        if t % 3 == 0:      # a missing word by random descent
            w = {}
            node = h
            while node > 1:
                i, a, b = law.nodes[node]
                c = rng.randrange(2) if (a and b) else (0 if a else 1)
                w[i] = c; node = b if c else a
        elif t % 3 == 1:    # uniform word
            w = {x: rng.randrange(2) for x in names}
        else:               # a missing word with two letters changed
            w = {}
            node = h
            while node > 1:
                i, a, b = law.nodes[node]
                c = rng.randrange(2) if (a and b) else (0 if a else 1)
                w[i] = c; node = b if c else a
            for x in rng.sample(names, 2):
                w[x] ^= 1
        node = h
        while node > 1:
            i, a, b = law.nodes[node]
            node = b if w[i] else a
        m = node == 1
        S = [extpos[x] for x in names if w[x] != word0[x]] + internal
        pred = (len(S) % 2 == 0) and det_nz(M[np.ix_(S, S)], p)
        tested += 1; agree += (pred == m); miss += m
    res.update(sampled=tested, sampled_agree=agree, sampled_missing=miss, seconds=round(time.time() - t0, 1))
    return res


if __name__ == '__main__':
    from states import classes
    import ast
    rng = random.Random(int(sys.argv[2]) if len(sys.argv) > 2 else 99)
    which = sys.argv[1]
    if which.startswith('d'):
        d = int(which[1:])
        hs, refused, cl = classes(d)
        cases = [m[0] for m in cl.values()]
    else:
        cases = [ast.literal_eval(which)]
    for pairs in cases:
        print(json.dumps(check(pairs, rng)), flush=True)
