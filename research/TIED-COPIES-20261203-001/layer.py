"""layer.py: a whole bottom layer sampled with no tie written.  TIED-COPIES-20261203-001.

At height 2 the crossings are the first cover's laws read through block majorities.  The candidate laws are every
triple with one member in each of some crossing's three blocks (POOL=cover: 27 per crossing), or every triple with one
member per group (POOL=any: 729).  The sample (weighting W_shrink: the pool in a uniformly random order, each law dropped
while the rest still binds every crossing, seeded) is a least layer binding every crossing.  Nothing in the rule says
where a law sits, so ties between copies arise or not by the sample.  Each sample is read: the registered gate, top
bound, every knot needed, and the work graph's groups (tied.py).
Usage: layer.py PATTERN POOL SAMPLES SEED"""
import sys, itertools, json, random, time, collections
from pathlib import Path
from pysat.solvers import Solver
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tied, controls


def pool(T, kind):
    side = 9
    if kind == 'any':
        return [(a, b, c) for a in range(side) for b in range(side, 2 * side) for c in range(2 * side, 3 * side)]
    out = []
    for k in T:
        B = [[g * side + 3 * (k[g] - 3 * g) + s for s in range(3)] for g in range(3)]
        out += [tuple(t) for t in itertools.product(*B)]
    return sorted(set(out))


class Layer:
    def __init__(self, T, cand):
        self.T = T; self.cand = cand
        tw = tied.Tower(cand, 2, tied.plain_crossings(T, 2))     # readings and selectors over the whole pool
        self.tw = tw
        self.cross = [tw.lits(1, t) for t in tied.plain_crossings(T, 2)[1]]

    def binds_all(self, M):
        act = [self.tw.sel[i] for i in M]
        return all(not self.tw.s.solve(assumptions=act + [-x for x in c]) for c in self.cross)

    def sample(self, rng):
        order = list(range(len(self.cand))); rng.shuffle(order)
        M = set(order)
        if not self.binds_all(M):
            return None
        for i in order:
            if self.binds_all(M - {i}):
                M.discard(i)
        return sorted(M)


def cover_of(T, t):
    """the crossing whose three blocks hold t, if any"""
    bl = tuple((x % 9) // 3 for x in t)
    for i, k in enumerate(T):
        if tuple(k[g] - 3 * g for g in range(3)) == bl:
            return i
    return None


if __name__ == '__main__':
    name, kind, samples, seed = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    T = tied.PATTERNS[name]; cand = pool(T, kind)
    L = Layer(T, cand); rng = random.Random(seed); t0 = time.time(); rows = []
    for s in range(samples):
        M = L.sample(rng)
        if M is None:
            rows.append({'binds': False}); continue
        knots = [cand[i] for i in M]
        tw = tied.Tower(knots, 2, tied.plain_crossings(T, 2)); r = tw.read()
        row = {'binds': True, 'knots': len(knots), 'top bound': r['top bound'], 'knots needed': r['knots needed at the top'],
               'strict': r['strict'], 'off any cover': sum(cover_of(T, t) is None for t in knots)}
        row['faithful'] = tied.faithful(knots, 27)
        ns = tw.need_sets()
        comps = tied.components(len(knots), [N for _, N in ns if N])
        row['groups'] = sorted(len(c) for c in comps)
        row['copies tied'] = sum(any(cover_of(T, knots[j]) != i for j in N) for (key, N), i in zip(ns, range(len(T))) if N)
        row['knots'] = knots
        rows.append(row)
    c = collections.Counter((r.get('faithful'), r.get('strict'), len(r.get('groups', ())), r.get('copies tied')) for r in rows)
    print('faithful, strict, groups, crossings needing another copy:')
    for k, v in sorted(c.items(), key=str):
        print(' ', k, v)
    print(round(time.time() - t0, 1), 's', flush=True)
    json.dump({'pattern': name, 'pool': kind, 'samples': samples, 'seed': seed, 'rows': rows},
              open(HERE / f'out/layer_{name}_{kind}_{seed}.json', 'w'))
