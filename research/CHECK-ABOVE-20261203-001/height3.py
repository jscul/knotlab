"""height3.py: a second height grown the same way.  CHECK-ABOVE-20261203-001.

The layer above is a finished height-2 layer K2 (knots on 27 distinctions; its knots are the crossings); its states are
listed by brute force over the 2^27 states.  Births at height 3 come from the 19,683 triples with one distinction in
each group (distinctions g * 27 + idx), held-pair or any, drawn evenly over the legal ones, and are kept when the
registered gate reads the stage faithfully and the check from above passes: every state of K2 keeps a realising
height-3 state ('full'), or keeps its lift with every block constant ('k0', the bounded check at k = 0, which at height 2
admits exactly the knots on a crossing's blocks); the gate and the check are read after every birth.  Stop: finished
(every knot of K2 bound; every state of K2 realised), stuck, or CAP births.  Then thinned (`thin3`) as at
height 2 and read with the crossings of both layers (P6 at layer 1, K2 at layer 2).

The check keeps a realising height-3 state per state of K2 in one array, starts from the lifts with every block
constant (which satisfy every knot on a crossing's blocks), repairs a broken one by making a member of the new knot the
minority of its block where that keeps every knot satisfied, and calls SAT only for the rest.
Usage: height3.py SOURCE.json RUN BIRTH CHECK RUNS SEED   (SOURCE.json: a height-2 output; RUN: the run whose thinned
stage is K2; BIRTH: pair or any; CHECK: k0 or full)"""
import sys, json, random, time, collections, itertools
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
_argv = sys.argv[:]
import above as A, grow as G
import tied
sys.argv = _argv


def states(n, K, chunk=1 << 22):
    """every state of n <= 32 distinctions breaking no knot of K, as an (m, n) bool array (brute force)"""
    K = np.array(K, dtype=np.int64); out = []
    for c0 in range(0, 1 << n, chunk):
        x = np.arange(c0, min(c0 + chunk, 1 << n), dtype=np.uint32)
        bits = ((x[:, None] >> np.arange(n, dtype=np.uint32)) & 1).astype(bool)
        ok = np.ones(len(x), bool)
        for t in K:
            v = bits[:, t]; ok &= ~(v.all(1) | (~v).all(1))
        out.append(bits[ok])
    return np.concatenate(out)


def broken(W, knots):
    """rows of W in which some knot is all equal"""
    bad = np.zeros(len(W), bool)
    for t in knots:
        v = W[:, list(t)]; bad |= v.all(1) | (~v).all(1)
    return bad


class Up:
    """the check from above, with one realising lower state per upper state kept in an array"""

    def __init__(self, upper, h, S, pool_lits_knots):
        self.h = h; self.upper = [tuple(sorted(k)) for k in upper]; self.S = S
        self.n = 3 * 3 ** h
        self.pool = pool_lits_knots; self.idx = {t: i for i, t in enumerate(self.pool)}
        self.tw = tied.Tower(self.pool, h, {h - 1: self.upper})
        self.read_lits = self.tw.layers[h - 1]
        self.W = np.repeat(S, 3, axis=1)                                   # constant blocks
        self.calls = 0; self.repairs = 0
        self.crossing_blocks = {tuple(sorted(u)) for u in self.upper}

    def act(self, K):
        return [self.tw.sel[self.idx[tuple(sorted(t))]] for t in K]

    def on_crossing(self, t):
        return A.blocks_of(t) in self.crossing_blocks

    def _solve(self, i, act):
        self.calls += 1
        a = [l if v else -l for l, v in zip(self.read_lits, self.S[i])]
        if self.tw.s.solve(assumptions=act + a):
            m = self.tw.s.get_model()
            return np.array([m[v] > 0 for v in range(self.n)], dtype=bool)
        return None

    def admits(self, K, batch, rng=None):
        new = list(K) + list(batch)
        rows = np.nonzero(broken(self.W, batch))[0]
        if not len(rows):
            return True
        Wr = self.W[rows].copy(); ok = np.zeros(len(rows), bool)
        for t in batch:                                                     # local repairs
            for m in t:
                blk = (m // 3) * 3
                trial = Wr.copy(); trial[:, m] = ~trial[:, m]
                same = trial[:, blk:blk + 3].sum(1)
                keep = (same >= 2) == Wr[:, blk:blk + 3].sum(1).__ge__(2)     # the block's majority unchanged
                good = keep & ~broken(trial, new) & ~ok
                Wr[good] = trial[good]; ok |= good
        self.repairs += int(ok.sum())
        rest = rows[~ok]
        if rng is not None:
            rest = rest[rng.permutation(len(rest))] if hasattr(rng, 'permutation') else rest
        act = self.act(new); got = {}
        for i in rest:
            w = self._solve(int(i), act)
            if w is None:
                return False
            got[int(i)] = w
        self.W[rows[ok]] = Wr[ok]
        for i, w in got.items():
            self.W[i] = w
        return True

    def bound(self, K):
        act = self.act(K)
        return sum(self.tw.bound(self.tw.lits(self.h - 1, u), act) for u in self.upper)

    def missing_count(self, K):
        """the number of upper states with no realising lower state (exact)"""
        rows = np.nonzero(broken(self.W, K))[0]; act = self.act(K); miss = 0
        for i in rows:
            w = self._solve(int(i), act)
            if w is None:
                miss += 1
            else:
                self.W[int(i)] = w
        return miss


def pool3():
    return [(x, 27 + y, 54 + z) for x in range(27) for y in range(27) for z in range(27)]


def near(t):
    x, y, z = t
    return ([(x, y, 54 + c) for c in range(27)] + [(x, 27 + b, z) for b in range(27)] +
            [(a, y, z) for a in range(27)])


def read3(K, K2):
    tw = tied.Tower(K, 3, {1: A.P6, 2: K2}); r = tw.read()
    return {'knots': len(K), 'strict': r['strict'], 'top bound': r['top bound'],
            'knots needed at the top': r['knots needed at the top'],
            'crossings bound': {j: c['bound'] for j, c in r['crossings'].items()},
            'gate': G.gate_fast(K), 'off the crossings': sum(A.blocks_of(t) not in {tuple(sorted(u)) for u in K2}
                                                             for t in K)}


def thin3(up, K, rng):
    """one seeded order, dropped in passes (a knot is dropped when the rest binds every knot of K2 and passes the gate),
    repeated until a pass drops nothing (height 2 reshuffles after each drop; this is a second choice of the order)"""
    K = list(K)
    while True:
        seq = list(K); rng.shuffle(seq); dropped = False
        for t in seq:
            R = [u for u in K if u != t]
            if up.bound(R) == len(up.upper) and G.gate_fast(R):
                K = R; dropped = True
        if not dropped:
            return K


def grow3(K2, S, birth, check, runs, seed, cap=1200):
    """birth: 'pair' or 'any'; check: 'k0' (every state of K2 keeps its lift with every block constant: static, read
    once per knot from S) or 'full' (every state of K2 keeps some lift: kept lifts, local repairs, SAT)"""
    rng = random.Random(seed); nrng = np.random.default_rng(seed); rows = []
    P = pool3(); f = (0, 27, 54) if (0, 9, 18) in set(map(tuple, K2)) else None
    if f is None:
        k = sorted(K2)[0]; f = (3 * k[0], 27 + 3 * (k[1] - 9), 54 + 3 * (k[2] - 18))
    cb = {tuple(sorted(u)) for u in K2}
    if check == 'k0':
        ok0 = set()
        for t in P:
            bl = A.blocks_of(t)
            if bl in cb:
                ok0.add(t); continue
            v = S[:, list(bl)]
            if not (v.all(1) | (~v).all(1)).any():
                ok0.add(t)
    for run in range(runs):
        up = Up(K2, 3, S, P); K = [f]; held = {f}
        elig = (set(near(f)) if birth == 'pair' else set(P)) - held
        tried = set(); refused = collections.Counter(); why = None; t0 = time.time()
        while True:
            if up.bound(K) == len(up.upper):
                why = 'finished'; break
            if len(K) >= cap:
                why = 'cap'; break
            opts = [t for t in elig if t not in tried and (check != 'k0' or t in ok0)]
            if not opts:
                why = 'stuck'; break
            t = rng.choice(sorted(opts))
            u = True if check == 'k0' else up.admits(K, [t], nrng)
            g = u and G.gate_fast(K + [t])
            if u and g:
                K.append(t); held.add(t); tried = set()
                if birth == 'pair':
                    elig |= set(near(t))
                elig -= held
            else:
                refused['above' if not u else 'gate'] += 1; tried.add(t)
        row = {'run': run, 'founder': f, 'stop': why, 'births': len(K) - 1, 'refused': dict(refused),
               'SAT calls': up.calls, 'repairs': up.repairs, 'seconds': round(time.time() - t0, 1)}
        row['grown'] = read3(K, K2); row['knots list'] = K
        if why == 'finished':
            T = thin3(up, K, rng); row['thinned'] = read3(T, K2); row['thinned list'] = T
        rows.append(row)
        print(run, why, len(K), row['grown']['crossings bound'], dict(refused), row.get('thinned', {}).get('knots'),
              row.get('thinned', {}).get('strict'), row.get('thinned', {}).get('knots needed at the top'),
              row['seconds'], flush=True)
    return rows


if __name__ == '__main__':
    src, run, birth, check, runs, seed = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4], int(sys.argv[5]), \
        int(sys.argv[6])
    d = json.load(open(src)); r = [x for x in d['rows'] if x['run'] == run][0]
    K2 = [tuple(k) for k in r['thinned list']]
    t0 = time.time(); S = states(27, K2); print('states of K2', len(S), round(time.time() - t0, 1), flush=True)
    rows = grow3(K2, S, birth, check, runs, seed)
    tag = f'h3_{Path(src).stem}_r{run}_{birth}_{check}_{seed}'
    (HERE / 'out' / f'{tag}.json').write_text(json.dumps({'argv': sys.argv[1:], 'K2': K2, 'states of K2': len(S),
                                                          'rows': rows}, indent=1))
    print('wrote', tag)
