"""pairtie.py: tie two copies that share two blocks, at height 2.  TIED-COPIES-20261203-001.

Two crossings k = (X, Y, Z) and k' = (X, Y, W) of the first cover share a pair, so their copies at height 2 share the
blocks X and Y.  The candidate laws are the 54 triples with one member in X, one in Y and one in Z or W.  A sample
(weighting W_shrink: the 54 laws in a uniformly random order, each dropped while the rest still binds both crossings,
seeded) gives a law set binding both crossings with every law needed for that.  It is a tie when one crossing's binding
needs a law lying on the other copy's blocks.  The sample replaces the two copies in the plain stage R^2 (the other
copies plain), and the stage is read: the registered gate, top bound, every knot needed, every crossing bound, and the
work graph's groups (tied.py).  With --both the three pairs of P6 are tied at once (one sample per pair).
Usage: pairtie.py PATTERN K K2 SAMPLES SEED [--both]"""
import sys, itertools, json, random, time, collections
from pathlib import Path
from pysat.solvers import Solver
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tied, controls


class PairSpace:
    """the 54 candidate laws on blocks X, Y, Z (k) and X, Y, W (k'), local distinctions 0..11"""

    def __init__(self):
        X, Y, Z, W = [0, 1, 2], [3, 4, 5], [6, 7, 8], [9, 10, 11]
        self.laws = [(x, y, z) for x in X for y in Y for z in Z] + [(x, y, w) for x in X for y in Y for w in W]
        cl = []
        def maj(o, a, b, c):
            for p, q in itertools.combinations((a, b, c), 2):
                cl.append([-p, -q, o]); cl.append([p, q, -o])
        self.m = [13, 14, 15, 16]
        for o, B in zip(self.m, (X, Y, Z, W)):
            maj(o, *(v + 1 for v in B))
        self.sel = list(range(17, 17 + len(self.laws)))
        for s_, l in zip(self.sel, self.laws):
            a, b, c = (v + 1 for v in l)
            cl.append([-s_, a, b, c]); cl.append([-s_, -a, -b, -c])
        self.s = Solver(name='g4', bootstrap_with=cl)
        mx, my, mz, mw = self.m
        self.E = [[-mx, -my, -mz], [-mx, -my, -mw]]     # all-equal (0) on each crossing; NAE and majority are symmetric

    def binds(self, M, which=(0, 1)):
        act = [self.sel[i] for i in M]
        return all(not self.s.solve(assumptions=act + self.E[c]) for c in which)

    def sample(self, rng):
        order = list(range(len(self.laws))); rng.shuffle(order)
        M = set(order)
        assert self.binds(M)
        for i in order:
            if self.binds(M - {i}):
                M.discard(i)
        return sorted(M)

    def tied(self, M):
        """does either crossing need a law on the other copy's blocks?"""
        out = []
        for c in (0, 1):
            need = [i for i in M if not self.binds([j for j in M if j != i], (c,))]
            out.append(any((i >= 27) != (c == 1) for i in need))
        return out


def embed(T, laws, ki, k2i, M, space):
    """replace the copies of T's laws ki and k2i in R^2 by M (local names to stage names)"""
    nT = len(T); side = 9
    k, k2 = T[ki], T[k2i]
    assert k[0] == k2[0] and k[1] == k2[1] and k[2] != k2[2]
    blocks = [[0 * side + 3 * (k[0] - 0) + s for s in range(3)], [1 * side + 3 * (k[1] - 3) + s for s in range(3)],
              [2 * side + 3 * (k[2] - 6) + s for s in range(3)], [2 * side + 3 * (k2[2] - 6) + s for s in range(3)]]
    name = {}
    for b, B in enumerate(blocks):
        for s, x in enumerate(B):
            name[3 * b + s] = x
    keep = [l for i, l in enumerate(laws) if i // nT not in (ki, k2i)]
    return keep + [tuple(sorted(name[v] for v in space.laws[i])) for i in M]


def read_stage(T, knots):
    tw = tied.Tower(knots, 2, tied.plain_crossings(T, 2))
    r = tw.read()
    out = {'strict': r['strict'], 'top bound': r['top bound'], 'knots needed': r['knots needed at the top'],
           'knots': len(knots), 'crossings bound': r['crossings'][1]['bound']}
    out['faithful'] = tied.faithful(knots, 27)
    if r['strict']:
        ns = tw.need_sets()
        out['groups'] = sorted(len(c) for c in tied.components(len(knots), [N for _, N in ns if N]))
    return out


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    name, ki, k2i, samples, seed = args[0], int(args[1]), int(args[2]), int(args[3]), int(args[4])
    both = '--both' in sys.argv
    T = tied.PATTERNS[name]; laws, n = controls.stage(T, 2)
    sp = PairSpace(); rng = random.Random(seed); t0 = time.time()
    rows = []
    pairs = [(ki, k2i)]
    if both:
        pairs = [(i, j) for i, j in itertools.combinations(range(len(T)), 2) if T[i][:2] == T[j][:2]]
    for _ in range(samples):
        knots = list(laws); info = []
        for (a, b) in pairs:
            M = sp.sample(rng)
            info.append({'laws': len(M), 'tied': sp.tied(M), 'sample': [list(sp.laws[i]) for i in M]})
            # replace this pair's copies in the current stage
            nT = len(T); cur = embed(T, laws, a, b, M, sp)
            added = cur[len(laws) - 2 * nT:]
            drop = {laws[i] for i in range(len(laws)) if i // nT in (a, b)}
            knots = [l for l in knots if l not in drop] + added
        row = {'pairs': info}; row.update(read_stage(T, knots))
        rows.append(row)
    c = collections.Counter((tuple(tuple(p['tied']) for p in r['pairs']), r['faithful'], r['strict'], tuple(r.get('groups', ()))) for r in rows)
    for k, v in sorted(c.items(), key=str):
        print(k, v)
    print(round(time.time() - t0, 1), 's', flush=True)
    tag = f"{name}_{'both' if both else f'{ki}_{k2i}'}_{seed}"
    json.dump({'pattern': name, 'pairs': pairs, 'samples': samples, 'seed': seed, 'rows': rows},
              open(HERE / f'out/pairtie_{tag}.json', 'w'))
