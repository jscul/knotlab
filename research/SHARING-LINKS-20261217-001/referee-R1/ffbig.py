"""Ticket B at larger sizes, referee's own construction over GF(p), sampled words.
Modes: 'free K SEED' = K payments drawn uniformly among legal pairs of living names (seeded);
       'four' = the FOUR-RECEIVERS 80-payment schedule (taken from its prepare.py plan; the law is words.py)."""
import sys, time, random, json
import numpy as np
from rlib import law, replay, living, law_net, coupled, schur_all, det_nz, first, P1, P2


def descend(h, rng):
    w = {}
    node = h
    while node > 1:
        i, a, b = law.nodes[node]
        c = rng.randrange(2) if (a and b) else (0 if a else 1)
        w[i] = c; node = b if c else a
    return w


def member(h, w):
    node = h
    while node > 1:
        i, a, b = law.nodes[node]
        node = b if w[i] else a
    return node == 1


def free_pairs(K, seed):
    rng = random.Random(seed)
    h = law.seed(); pairs = []
    for k in range(1, K + 1):
        names = living(h)
        while True:
            x, y = rng.sample(names, 2)
            nxt = law.pay(h, x, y, first(k))
            if nxt:
                break
        pairs.append((x, y)); h = nxt
    return pairs, h


def run(pairs, h, p, rng, nbase=40, nflip=25):
    t0 = time.time()
    names = living(h); n = len(names)
    net = law_net(pairs, h)
    word0 = descend(h, rng)
    M, ext, internal = coupled(net, word0, rng, p)
    C = schur_all(M, ext, internal, p)
    order = [net.ext.index(x) for x in names]
    C = C[np.ix_(order, order)]
    idx = {x: k for k, x in enumerate(names)}
    extpos = {x: ext[j] for j, x in enumerate(net.ext)}
    tally = dict(n=n, rules=net.R, blocks=sorted((len(B['rules']) for B in net.blocks), reverse=True)[:6],
                 inc=len(net.inc), tested=0, agree=0, missing=0, direct_tested=0, direct_agree=0)

    def pred(w):
        S = [idx[x] for x in names if w[x] != word0[x]]
        return len(S) % 2 == 0 and (not S or det_nz(C[np.ix_(S, S)], p))

    def pred_direct(w):
        S = [extpos[x] for x in names if w[x] != word0[x]] + internal
        return len(S) % 2 == 0 and det_nz(M[np.ix_(S, S)], p)
    for b in range(nbase):
        w = descend(h, rng)
        tests = [w, {x: rng.randrange(2) for x in names}]
        i = rng.choice(names)
        for j in rng.sample([z for z in names if z != i], min(nflip, n - 1)):
            v = dict(w); v[i] ^= 1; v[j] ^= 1; tests.append(v)
        for t, v in enumerate(tests):
            m = member(h, v); pr = pred(v)
            tally['tested'] += 1; tally['agree'] += (m == pr); tally['missing'] += m
            if t < 3:
                tally['direct_tested'] += 1; tally['direct_agree'] += (pred_direct(v) == m)
    tally['seconds'] = round(time.time() - t0, 1)
    return tally


if __name__ == '__main__':
    mode = sys.argv[1]
    p = P1 if len(sys.argv) < 5 or sys.argv[4] == '1' else P2
    rng = random.Random(4242)
    if mode == 'free':
        K, seed = int(sys.argv[2]), int(sys.argv[3])
        pairs, h = free_pairs(K, seed)
        out = run(pairs, h, p, rng)
        out.update(mode='free', K=K, seed=seed, p=p)
    else:
        sys.path.insert(0, '../../FOUR-RECEIVERS-20261216-001')
        import prepare as PR
        steps = PR.preparation(1)['plan'].steps
        h = law.seed(); pairs = []
        for k, s in enumerate(steps, 1):
            h = law.pay(h, s['pair'][0], s['pair'][1], first(k)); assert h
            pairs.append(tuple(s['pair']))
        out = run(pairs, h, p, rng, nbase=int(sys.argv[2]) if len(sys.argv) > 2 else 20, nflip=40)
        out.update(mode='four', payments=len(pairs), p=p)
    print(json.dumps(out), flush=True)
