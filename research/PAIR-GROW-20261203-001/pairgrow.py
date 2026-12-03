"""pairgrow.py: grow a layer one unit of crossings at a time, retrying a stuck unit.  PAIR-GROW-20261203-001.

The layer above is U, knots on the 3 * 3^(h-1) distinctions of layer h - 1 (height 2: P6; height 3 and 4: a thinned
layer grown here one height lower).  Its knots are the crossings.  A **unit** is a set of crossings grown together:
UNIT = 'pair', the crossings joined by sharing two distinctions (shared-pair components of U; at height 2, P6's three
pairs); UNIT = 'cross', each crossing alone.  A unit's **pool**: for 'pair', every triple whose group-0 and group-1
blocks are those of one of the unit's crossings and whose group-2 block is any (the enlarged pool: the crossings'
own knots and knots off the crossings sharing their first two blocks); for 'cross', the crossing's own 27 knots.

Units are grown in order (ORDER = 's', by name; 'r', seeded).  Births on any knot of the current unit's pool, drawn
evenly over the legal ones (a refused knot is not offered again until a birth is kept), each kept when the registered
gate reads the whole stage faithfully and the check passes: CHECK = 'none' (the control), 'k0' (every state of U keeps
its realisation with every block constant: a knot is kept when it lies on a crossing's blocks or its blocks never read
alike in a state of U; a fixed list), 'full' (every state of U keeps some realisation; heights 2 and 3).  A unit is done
when its crossings are all bound; when no birth is legal first, the unit is **retried**: its knots are discarded and it
is grown again, up to RETRY attempts (the written retry rule).  The layer is finished when every unit is done.  Then it
is thinned (passes in a seeded order, dropping a knot while the rest binds every crossing and passes the gate) and read
with the crossings of every layer above (strict, gate, states of U lost, knots off the crossings).
Usage: pairgrow.py H SOURCE RUN UNIT ORDER CHECK RETRY LAYERS SEED
       (SOURCE: 'P6' at height 2, else a pairgrow output of height H - 1 and the RUN whose thinned layer is U)"""
import sys, json, random, time, itertools, collections
from pathlib import Path
import numpy as np
from pysat.solvers import Solver
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
CA = ROOT / 'research/CHECK-ABOVE-20261203-001'
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(CA))
_argv = sys.argv[:]
import above as A, grow as G
import tied
import importlib.util
_spec = importlib.util.spec_from_file_location('ca_height3', CA / 'height3.py')   # TIED-COPIES has a height3.py too
H3 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(H3)
sys.argv = _argv


def components(U):
    n = len(U); par = list(range(n))
    def f(a):
        while par[a] != a:
            par[a] = par[par[a]]; a = par[a]
        return a
    for i, j in itertools.combinations(range(n), 2):
        if len(set(U[i]) & set(U[j])) >= 2:
            par[f(i)] = f(j)
    comp = collections.defaultdict(list)
    for i in range(n):
        comp[f(i)].append(U[i])
    return sorted((sorted(c) for c in comp.values()), key=lambda c: c[0])


def members(d):
    return [3 * d + m for m in range(3)]


def unit_pool(unit, h, mode):
    side = 3 ** (h - 1); out = set()
    for (x, y, z) in unit:
        zs = range(2 * side, 3 * side) if mode == 'pair' else [z]
        for z2 in zs:
            out |= set(itertools.product(members(x), members(y), members(z2)))
    return sorted(out)


def nae_clauses(K):
    cl = []
    for t in K:
        a, b, c = (x + 1 for x in t); cl.append([a, b, c]); cl.append([-a, -b, -c])
    return cl


def alike_possible(U, n_up, S=None):
    """returns f(block triple) -> True when some state of U reads the three blocks alike"""
    if S is not None:
        cache = {}
        def f(bl):
            if bl not in cache:
                v = S[:, list(bl)]; cache[bl] = bool((v.all(1) | (~v).all(1)).any())
            return cache[bl]
        return f
    so = Solver(name='g4', bootstrap_with=nae_clauses(U)); cache = {}
    def f(bl):
        if bl not in cache:
            cache[bl] = any(so.solve(assumptions=[(x + 1) if v else -(x + 1) for x in bl]) for v in (True, False))
        return cache[bl]
    return f


def crossings_of(h, layers):
    return {j: layers[j] for j in range(1, h)}


class Layer:
    def __init__(self, h, U, units, pools, check, S=None):
        self.h, self.U, self.units, self.check = h, U, units, check
        self.cb = {tuple(sorted(u)) for u in U}
        self.alike = alike_possible(U, 3 * 3 ** (h - 1), S)
        self.pools = [[t for t in p if self.static_ok(t)] for p in pools] if check == 'k0' else pools
        self.pool = sorted({t for p in self.pools for t in p}); self.idx = {t: i for i, t in enumerate(self.pool)}
        self.tw = tied.Tower(self.pool, h, {h - 1: U})
        self.ab = None
        if check == 'full':
            self.ab = A.Above(A.P6, 2, self.pool) if h == 2 else H3.Up(U, 3, S, self.pool)

    def static_ok(self, t):
        if self.check == 'none' or self.check == 'full':
            return True
        bl = A.blocks_of(t)
        return bl in self.cb or not self.alike(bl)

    def act(self, K):
        return [self.tw.sel[self.idx[t]] for t in K]

    def bound(self, K, crossings):
        act = self.act(K)
        return all(self.tw.bound(self.tw.lits(self.h - 1, u), act) for u in crossings)

    def admits(self, K, t, nrng):
        if self.check != 'full':
            return True
        return self.ab.admits(K, [t]) if self.h == 2 else self.ab.admits(K, [t], nrng)


def grow_layer(L, rng, nrng, order, retry):
    K = []; log = []; t0 = time.time()
    seq = list(range(len(L.units)))
    if order == 'r':
        rng.shuffle(seq)
    for ui in seq:
        unit, pool = L.units[ui], [t for t in L.pools[ui] if L.static_ok(t)]
        done = False; attempts = 0; refused = collections.Counter()
        while attempts < retry and not done:
            attempts += 1; Ku = []; tried = set()
            while True:
                if L.bound(K + Ku, unit):
                    done = True; break
                opts = [t for t in pool if t not in tried and t not in Ku]
                if not opts:
                    break
                t = rng.choice(opts)
                ok = L.admits(K + Ku, t, nrng)
                g = ok and G.gate_fast(K + Ku + [t])
                if ok and g:
                    Ku.append(t); tried = set()
                else:
                    refused['above' if not ok else 'gate'] += 1; tried.add(t)
        log.append({'unit': ui, 'crossings': len(unit), 'attempts': attempts, 'done': done, 'knots': len(Ku),
                    'refused': dict(refused)})
        print('  unit', ui, 'of', len(seq), 'crossings', len(unit), 'attempts', attempts, 'done', done, 'knots', len(Ku),
              'stage', len(K) + (len(Ku) if done else 0), round(time.time() - t0, 1), flush=True)
        if not done:
            return K, log, False, round(time.time() - t0, 1)
        K = K + Ku
    return K, log, True, round(time.time() - t0, 1)


def thin(L, K, rng, crossings_all):
    K = list(K)
    while True:
        seq = list(K); rng.shuffle(seq); dropped = False
        for t in seq:
            R = [u for u in K if u != t]
            if L.bound(R, L.U) and G.gate_fast(R):
                K = R; dropped = True
        if not dropped:
            return K


def read(L, K, layers, S=None):
    tw = tied.Tower(K, L.h, crossings_of(L.h, layers)); r = tw.read()
    out = {'knots': len(K), 'strict': r['strict'], 'top bound': r['top bound'],
           'knots needed at the top': r['knots needed at the top'],
           'crossings bound': {j: c['bound'] for j, c in r['crossings'].items()},
           'gate': G.gate_fast(K), 'off the crossings': sum(A.blocks_of(t) not in L.cb for t in K)}
    if L.h == 2:
        out['states of the layer above lost'] = len(A.Above(A.P6, 2, K).missing(K))
    elif L.h == 3 and S is not None:
        out['states of the layer above lost'] = H3.Up(L.U, 3, S, sorted(set(K))).missing_count(K)
    return out


def load_layers(h, source, run):
    """{1: P6, 2: K2, ...} up to layer h - 1"""
    layers = {1: [tuple(k) for k in A.P6]}
    if h == 2:
        return layers
    d = json.load(open(source))
    r = [x for x in d['rows'] if x['run'] == run][0]
    layers.update({int(j): [tuple(k) for k in v] for j, v in d['layers'].items()})
    layers[h - 1] = [tuple(k) for k in r['thinned list']]
    return layers


if __name__ == '__main__':
    h, source, run, unit, order, check, retry, nlayers, seed = (int(sys.argv[1]), sys.argv[2], int(sys.argv[3]),
                                                               sys.argv[4], sys.argv[5], sys.argv[6], int(sys.argv[7]),
                                                               int(sys.argv[8]), int(sys.argv[9]))
    layers = load_layers(h, source, run); U = layers[h - 1]; t0 = time.time()
    S = None
    if h == 2:
        S = A.nae_states(9, A.P6)
    elif h == 3:
        S = H3.states(27, U)
    units = components(U) if unit == 'pair' else [[u] for u in sorted(U)]
    pools = [unit_pool(u, h, unit) for u in units]
    print('height', h, 'crossings', len(U), 'units', [len(u) for u in units], 'pool', sum(map(len, pools)),
          'states' if S is not None else '', len(S) if S is not None else '', round(time.time() - t0, 1), flush=True)
    rng = random.Random(seed); nrng = np.random.default_rng(seed); rows = []
    for i in range(nlayers):
        L = Layer(h, U, units, pools, check, S)
        K, log, ok, secs = grow_layer(L, rng, nrng, order, retry)
        row = {'run': i, 'finished': ok, 'units': log, 'seconds': secs, 'grown': read(L, K, layers, S), 'knots list': K}
        if ok and h <= 3:                       # at height 4 a thinning pass costs about 40 minutes: not run
            T = thin(L, K, rng, U); row['thinned'] = read(L, T, layers, S); row['thinned list'] = T
        rows.append(row)
        print(i, 'finished' if ok else 'failed', len(K), 'attempts', [u['attempts'] for u in log],
              row.get('thinned', {}).get('knots'), row.get('thinned', {}).get('strict'),
              row.get('thinned', {}).get('gate'), row.get('thinned', {}).get('states of the layer above lost'),
              row.get('thinned', {}).get('off the crossings'), secs, flush=True)
    tag = f'h{h}_{Path(source).stem if h > 2 else "P6"}_r{run}_{unit}_{order}_{check}_R{retry}_{seed}'
    (HERE / 'out' / f'{tag}.json').write_text(json.dumps({'argv': sys.argv[1:], 'layers': {str(j): v for j, v in layers.items()},
                                                          'units': units, 'rows': rows}, indent=1))
    print('wrote', tag, round(time.time() - t0, 1))
