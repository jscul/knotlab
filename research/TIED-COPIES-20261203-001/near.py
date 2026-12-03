"""near.py: stages near the plain one with knots joining two pairs.  TIED-COPIES-20261203-001.

A second weighting for the question mix.py samples (W_near): the pool is the plain stage R^2 plus J random knots that
join two pairs (group-0 member from one pair's slot, group-1 member from another's; group-2 member anywhere); the pool
in a uniformly random order with the J joining knots offered last, each dropped while the rest still binds every
crossing (seeded).  Offering them last keeps them when they are needed.  Each sample is read like mix.py's.
With --touch (weighting W_touch), one law chosen uniformly in each copy is left out of the pool first, so no copy can
stay exactly as the first cover.
Usage: near.py PATTERN J SAMPLES SEED [--touch]"""
import sys, itertools, json, random, time, collections
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tied, controls

if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]; touch = '--touch' in sys.argv
    name, J, samples, seed = args[0], int(args[1]), int(args[2]), int(args[3])
    T = tied.PATTERNS[name]; laws, n = controls.stage(T, 2); nT = len(T)
    pairs = [(i, j) for i, j in itertools.combinations(range(nT), 2) if T[i][:2] == T[j][:2]]
    slot_pair = {}
    for p, (i, j) in enumerate(pairs):
        slot_pair[(0, T[i][0])] = p; slot_pair[(1, T[i][1] - 3)] = p
    def joins(t):
        return slot_pair[(0, (t[0] % 9) // 3)] != slot_pair[(1, (t[1] % 9) // 3)]
    joining = [t for t in itertools.product(range(9), range(9, 18), range(18, 27)) if joins(t)]
    rng = random.Random(seed); rows = []; t0 = time.time()
    for _ in range(samples):
        Jk = rng.sample(joining, J)
        drop = {laws[c * nT + rng.randrange(nT)] for c in range(nT)} if touch else set()
        base_laws = [l for l in laws if l not in drop]; cand = base_laws + Jk
        tw = tied.Tower(cand, 2, tied.plain_crossings(T, 2))
        cross = [tw.lits(1, c) for c in tied.plain_crossings(T, 2)[1]]
        def binds(M):
            act = [tw.sel[i] for i in M]
            return all(not tw.s.solve(assumptions=act + [-x for x in c]) for c in cross)
        base = list(range(len(base_laws))); rng.shuffle(base); order = base + list(range(len(base_laws), len(cand)))
        if not binds(set(order)):
            rows.append({'binds': False, 'strict': False, 'faithful': False, 'groups': [], 'joining kept': 0, 'knots': 0}); continue
        M = set(order)
        for i in order:
            if binds(M - {i}):
                M.discard(i)
        knots = [cand[i] for i in sorted(M)]
        st = tied.Tower(knots, 2, tied.plain_crossings(T, 2)); r = st.read()
        row = {'knots': len(knots), 'joining kept': sum(joins(t) for t in knots), 'strict': r['strict'],
               'knots needed': r['knots needed at the top'], 'faithful': tied.faithful(knots, 27)}
        ns = st.need_sets()
        row['groups'] = sorted(len(c) for c in tied.components(len(knots), [N for _, N in ns if N]))
        row['knots list'] = knots
        rows.append(row)
    c = collections.Counter((r['faithful'], r['strict'], len(r['groups']), r['joining kept'] > 0) for r in rows)
    print('faithful, strict, groups, a joining knot kept:')
    for k, v in sorted(c.items(), key=str):
        print(' ', k, v)
    print(round(time.time() - t0, 1), 's', flush=True)
    json.dump({'pattern': name, 'touch': touch, 'J': J, 'samples': samples, 'seed': seed, 'rows': rows}, open(HERE / f"out/near_{name}_{J}_{seed}{'_touch' if touch else ''}.json", 'w'))
