"""near3.py: a new joining tie at height 3.  TIED-COPIES-20261203-001.

From a strict height-2 stage K2 with one work group (near.py's sample), height 3 is the written substitution K3
(height3.py: every knot of K2 lays the first cover beneath it), which is strict but splits into several groups.  Here J
random bottom knots that join two pairs (group-0 member descending from one pair's slot, group-1 member from another's)
are added, and W_near is applied (the pool in a uniformly random order with the joining knots offered last, each
dropped while every crossing at layers 1 and 2 stays bound; seeded).  Each sample is read: strict, work groups, gate.
Usage: near3.py NEAR_JSON ROW J SAMPLES SEED"""
import sys, itertools, json, random, time, collections
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tied, controls, height3

if __name__ == '__main__':
    src, row, J, samples, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
    d = json.load(open(src)); T = tied.PATTERNS[d['pattern']]; nT = len(T)
    K2 = [tuple(k) for k in d['rows'][row]['knots list']]
    K3 = height3.grow(T, K2, 'write')
    pairs = [(i, j) for i, j in itertools.combinations(range(nT), 2) if T[i][:2] == T[j][:2]]
    slot_pair = {}
    for p, (i, j) in enumerate(pairs):
        slot_pair[(0, T[i][0])] = p; slot_pair[(1, T[i][1] - 3)] = p
    def joins(t):
        return slot_pair[(0, (t[0] % 27) // 9)] != slot_pair[(1, (t[1] % 27) // 9)]
    joining = [t for t in itertools.product(range(27), range(27, 54), range(54, 81)) if joins(t)]
    cr = {1: tied.plain_crossings(T, 2)[1], 2: [tuple(sorted(k)) for k in K2]}
    rng = random.Random(seed); rows = []; t0 = time.time()
    for _ in range(samples):
        Jk = rng.sample(joining, J); cand = list(K3) + Jk
        tw = tied.Tower(cand, 3, cr)
        cross = [tw.lits(j, c) for j in (1, 2) for c in cr[j]]
        def binds(M):
            act = [tw.sel[i] for i in M]
            return all(not tw.s.solve(assumptions=act + [-x for x in c]) for c in cross)
        base = list(range(len(K3))); rng.shuffle(base); order = base + list(range(len(K3), len(cand)))
        M = set(order)
        for i in order:
            if binds(M - {i}):
                M.discard(i)
        knots = [cand[i] for i in sorted(M)]
        rd = height3.read3(T, K2, knots, False)
        K3s = set(K3)
        row_ = {'knots': len(knots), 'new joining kept': sum(t not in K3s for t in knots), 'strict': rd['strict'],
                'knots needed': rd['knots needed'], 'groups': rd.get('groups')}
        row_['faithful'] = tied.faithful(knots, 81) if rd['strict'] else None
        row_['knots list'] = knots
        rows.append(row_)
        print(json.dumps({k: v for k, v in row_.items() if k != 'knots list'}), round(time.time() - t0), flush=True)
    c = collections.Counter((r['faithful'], r['strict'], len(r['groups'] or ()), r['new joining kept'] > 0) for r in rows)
    print('faithful, strict, groups, a new joining knot kept:')
    for k, v in sorted(c.items(), key=str):
        print(' ', k, v)
    json.dump({'source': src, 'row': row, 'J': J, 'samples': samples, 'seed': seed, 'rows': rows},
              open(HERE / f'out/near3_{Path(src).stem}_{row}_{J}_{seed}.json', 'w'))
