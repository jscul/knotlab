"""mix.py: ties that join two pairs of copies, at height 2.  TIED-COPIES-20261203-001.

In P6 (and S6) the six copies fall into three pairs; each pair holds its group-0 and group-1 blocks alone (proof.md,
Lemma 1), so no tie inside copies' blocks can join two pairs.  Here the four copies of pairs 0 and 1 are replaced by a
sample from the pool of laws with group-0 member in either pair's group-0 blocks, group-1 member in either pair's
group-1 blocks and group-2 member in any group-2 block (324 laws), so a law may join the two pairs.  Pair 2 stays plain
and is present while sampling.  The sample (W_shrink: the pool in a uniformly random order, each law dropped while the
stage still binds the four crossings, seeded) is read: the registered gate, strictness and the work graph's groups.
Usage: mix.py PATTERN SAMPLES SEED"""
import sys, itertools, json, random, time, collections
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tied, controls


def blk(g, s):
    return [g * 9 + 3 * s + j for j in range(3)]


if __name__ == '__main__':
    name, samples, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    T = tied.PATTERNS[name]; laws, n = controls.stage(T, 2); nT = len(T)
    pairs = [(i, j) for i, j in itertools.combinations(range(nT), 2) if T[i][:2] == T[j][:2]]
    assert len(pairs) == 3
    (a0, b0), (a1, b1), (a2, b2) = pairs
    keep = [l for i, l in enumerate(laws) if i // nT in (a2, b2)]
    g0 = sorted({T[c][0] for c in (a0, b0, a1, b1)}); g1 = sorted({T[c][1] - 3 for c in (a0, b0, a1, b1)})
    cand = [(x, y, z) for x in sum((blk(0, s) for s in g0), []) for y in sum((blk(1, s) for s in g1), [])
            for z in range(18, 27)]
    allk = keep + cand
    tw = tied.Tower(allk, 2, tied.plain_crossings(T, 2))
    cross = [tw.lits(1, tied.plain_crossings(T, 2)[1][c]) for c in (a0, b0, a1, b1)]
    fixed = [tw.sel[i] for i in range(len(keep))]
    def binds(M):
        act = fixed + [tw.sel[len(keep) + i] for i in M]
        return all(not tw.s.solve(assumptions=act + [-x for x in c]) for c in cross)
    rng = random.Random(seed); rows = []; t0 = time.time()
    def pair_of(t):
        s0 = (t[0] % 9) // 3
        return 0 if s0 == T[a0][0] else 1 if s0 == T[a1][0] else 2
    for _ in range(samples):
        order = list(range(len(cand))); rng.shuffle(order); M = set(order)
        if not binds(M):
            rows.append({'binds': False}); continue
        for i in order:
            if binds(M - {i}):
                M.discard(i)
        knots = keep + [cand[i] for i in sorted(M)]
        mixing = sum(1 for i in M if (cand[i][0] % 9) // 3 != T[a0][0] and (cand[i][1] % 9) // 3 == T[a0][1] - 3
                     or (cand[i][0] % 9) // 3 == T[a0][0] and (cand[i][1] % 9) // 3 != T[a0][1] - 3)
        st = tied.Tower(knots, 2, tied.plain_crossings(T, 2)); r = st.read()
        row = {'binds': True, 'knots': len(knots), 'laws joining the pairs': mixing, 'strict': r['strict'],
               'top bound': r['top bound'], 'knots needed': r['knots needed at the top'], 'faithful': tied.faithful(knots, 27)}
        ns = st.need_sets()
        row['groups'] = sorted(len(c) for c in tied.components(len(knots), [N for _, N in ns if N]))
        row['knots list'] = knots
        rows.append(row)
    c = collections.Counter((r.get('faithful'), r.get('strict'), len(r.get('groups', ())), r.get('laws joining the pairs', 0) > 0) for r in rows)
    print('faithful, strict, groups, a law joining the pairs:')
    for k, v in sorted(c.items(), key=str):
        print(' ', k, v)
    print(round(time.time() - t0, 1), 's', flush=True)
    json.dump({'pattern': name, 'samples': samples, 'seed': seed, 'rows': rows}, open(HERE / f'out/mix_{name}_{seed}.json', 'w'))
