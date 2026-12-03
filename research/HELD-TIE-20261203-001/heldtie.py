"""heldtie.py: can births on held pairs make the tie?  HELD-TIE-20261203-001.

Height 2 on the first cover's crossings (TIED-COPIES' readings, `tied.py`).  A **held-pair birth** is a knot sharing a
pair of distinctions with a knot already held (the recorded "free" rule, A342's rival).  On P6, knots that keep their
group-0 and group-1 members within one pair's slots share pairs only with knots of the same enlarged pair, so held-pair
births from one knot reach a whole layer only through **joining knots** (group-0 member from one pair, group-1 member
from another): the tie.  The pool of candidate knots is POOL = 'cover' (the 162 triples on some crossing's three
blocks) or 'cover+join' (those and the 486 joining triples).

Two modes.
- conn (possibility, weighting W_conn): the pool in a uniformly random order, each knot dropped while every crossing
  stays bound and the knots left stay connected by shared pairs (seeded).  A result connected by shared pairs is grown
  by held-pair births in some order from any of its knots; if it is strict and passes the gate, every part of it passes
  the gate (a part fails only by forcing a knot of the stage it lacks, and a strict stage has no knot forced by the
  others), so the order is legal whatever the cadence.
- grow (growth, weighting W_hp(q)): from the founder (0, 9, 18), each step proposes CAD distinct knots among the pool's
  knots not held that share a pair with a knot held (with CAD = 2 the second may share a pair with the first): with
  chance q a joining knot, else a knot on a crossing's blocks, each uniformly (the other kind when one is empty; q =
  'u' proposes uniformly over all such knots);
  the registered gate reads the stage once after the CAD births and keeps them all or none (the cadence, A342); stop
  when every crossing is bound (STOP = cross) or at the first accepted batch that binds the top (STOP = top: every later
  birth would be spare at the top, the advisor; with CAD = 2 the second birth of the batch may already be spare, the
  referee), or after 100 refusals in a row, or with no candidate left.  q = 'u' weights the eligible candidates
  uniformly (at the founder 12 of 21 are joining knots).
- near (possibility near the plain stage, weighting W_conn_near): the plain stage R^2 (nine shared-pair components) plus
  pool knots drawn uniformly, one at a time, until the whole is connected by shared pairs; then W_conn's shrink with the
  plain knots offered first and the added knots last.
Every result is read: strict (top bound, every knot needed, every crossing bound), the gate, the shared-pair
components, joining knots held, work groups, and copies the rest never restricts (A348's one-way reading).
Usage: heldtie.py conn POOL SAMPLES SEED | heldtie.py near POOL SAMPLES SEED | heldtie.py grow POOL CAD Q RUNS SEED [top]"""
import sys, itertools, json, random, time, collections
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/TIED-COPIES-20261203-001'))
_argv = sys.argv[:]
import tied, controls, apart
sys.argv = _argv

T = tied.PATTERNS['P6']; NT = len(T)
LAWS, N = controls.stage(T, 2)
CROSS = tied.plain_crossings(T, 2)
FOUNDER = (0, 9, 18)
PAIRS = [(i, j) for i, j in itertools.combinations(range(NT), 2) if T[i][:2] == T[j][:2]]
SLOT_PAIR = {}
for p, (i, j) in enumerate(PAIRS):
    SLOT_PAIR[(0, T[i][0])] = p; SLOT_PAIR[(1, T[i][1] - 3)] = p


def joins(t):
    return SLOT_PAIR[(0, (t[0] % 9) // 3)] != SLOT_PAIR[(1, (t[1] % 9) // 3)]


def blocks(t):
    return tuple(sorted(x // 3 for x in t))


COPY_BLOCKS = [blocks(LAWS[c * NT]) for c in range(NT)]


def pool(kind):
    out = []
    for k in T:
        B = [[g * 9 + 3 * (k[g] - 3 * g) + s for s in range(3)] for g in range(3)]
        out += [tuple(t) for t in itertools.product(*B)]
    if kind == 'cover+join':
        out += [t for t in itertools.product(range(9), range(9, 18), range(18, 27)) if joins(t)]
    return sorted(set(out))


def share(a, b):
    return len(set(a) & set(b)) >= 2


def components(K):
    K = list(K); n = len(K); par = list(range(n))
    def f(a):
        while par[a] != a:
            par[a] = par[par[a]]; a = par[a]
        return a
    for i in range(n):
        for j in range(i + 1, n):
            if share(K[i], K[j]):
                par[f(i)] = f(j)
    return sorted(collections.Counter(f(i) for i in range(n)).values(), reverse=True)


def connected(idx, adj):
    idx = set(idx)
    if not idx:
        return True
    st = next(iter(idx)); seen = {st}; stack = [st]
    while stack:
        u = stack.pop()
        for v in adj[u]:
            if v in idx and v not in seen:
                seen.add(v); stack.append(v)
    return len(seen) == len(idx)


def read(K):
    tw = tied.Tower(K, 2, CROSS); r = tw.read()
    out = {'knots': len(K), 'strict': r['strict'], 'top bound': r['top bound'], 'knots needed': r['knots needed at the top'],
           'crossings bound': r['crossings'][1]['bound'], 'joining knots': sum(joins(t) for t in K),
           'shared-pair components': components(K)}
    out['gate'] = tied.faithful(K, N)
    if r['strict']:
        ns = tw.need_sets()
        out['work groups'] = sorted(len(c) for c in tied.components(len(K), [M for _, M in ns if M]))
        if out['gate']:
            un = []
            for c in range(NT):
                S = [i for i, k in enumerate(K) if blocks(k) == COPY_BLOCKS[c]]
                if S and len(S) < len(K):
                    un.append(bool(apart.split(K, S).get('T does not reach S')))
            out['copies the rest never restricts'] = sum(un)
    return out


def conn(kind, samples, seed, near=False):
    cand = pool(kind)
    if near:
        cand = sorted(set(cand) | set(LAWS))
    n = len(cand)
    adj = [[j for j in range(n) if j != i and share(cand[i], cand[j])] for i in range(n)]
    tw = tied.Tower(cand, 2, CROSS); cross = [tw.lits(1, c) for c in CROSS[1]]
    def binds(M):
        act = [tw.sel[i] for i in M]
        return all(not tw.s.solve(assumptions=act + [-x for x in c]) for c in cross)
    rng = random.Random(seed); rows = []
    start_ok = binds(range(n)) and connected(range(n), adj)
    plain = [i for i in range(n) if cand[i] in set(LAWS)]
    for _ in range(samples):
        if not start_ok:
            rows.append({'binds and connected at the start': False}); continue
        if near:
            extra = [i for i in range(n) if i not in set(plain)]; rng.shuffle(extra); added = []
            while not connected(plain + added, adj):
                added.append(extra.pop())
            pl = plain[:]; rng.shuffle(pl); order = pl + added; M = set(order)
        else:
            order = list(range(n)); rng.shuffle(order); M = set(order)
        for i in order:
            R = M - {i}
            if binds(R) and connected(R, adj):
                M = R
        K = [cand[i] for i in sorted(M)]
        row = read(K); row['knots list'] = K; rows.append(row)
    return rows


def grow(kind, cad, q, runs, seed, stall=100, stop='cross'):
    cand = pool(kind); cset = set(cand)
    rng = random.Random(seed); rows = []
    tw = tied.Tower(cand, 2, CROSS); cross = [tw.lits(1, c) for c in CROSS[1]]
    idx = {t: i for i, t in enumerate(cand)}
    def all_bound(K):
        act = [tw.sel[idx[t]] for t in K]
        if stop == 'top':
            return not (tw.s.solve(assumptions=act + [-x for x in tw.top]) or tw.s.solve(assumptions=act + list(tw.top)))
        return all(not tw.s.solve(assumptions=act + [-x for x in c]) for c in cross)
    for _ in range(runs):
        K = [FOUNDER]; held = {FOUNDER}; refusals = 0; births = 0; refused_total = 0; why = None
        while True:
            if all_bound(K):
                why = 'top bound' if stop == 'top' else 'every crossing bound'; break
            batch = []
            for _b in range(cad):
                opts = [t for t in cand if t not in held and t not in batch
                        and any(share(t, u) for u in list(K) + batch)]
                if not opts:
                    break
                if q != 'u':
                    j = [t for t in opts if joins(t)]; c_ = [t for t in opts if not joins(t)]
                    opts = j if (j and (not c_ or rng.random() < float(q))) else c_
                batch.append(rng.choice(opts))
            if not batch:
                why = 'no candidate'; break
            if tied.faithful(K + batch, N):
                K = K + batch; held |= set(batch); births += len(batch); refusals = 0
            else:
                refusals += 1; refused_total += 1
                if refusals >= stall:
                    why = 'stalled'; break
        row = {'stop': why, 'births': births, 'refused readings': refused_total}
        row.update(read(K)); row['knots list'] = K; rows.append(row)
    return rows


if __name__ == '__main__':
    mode = sys.argv[1]; t0 = time.time()
    if mode == 'conn':
        kind, samples, seed = sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
        rows = conn(kind, samples, seed); tag = f'conn_{kind}_{seed}'
    elif mode == 'near':
        kind, samples, seed = sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
        rows = conn(kind, samples, seed, near=True); tag = f'near_{kind}_{seed}'
    else:
        kind, cad, q, runs, seed = sys.argv[2], int(sys.argv[3]), sys.argv[4], int(sys.argv[5]), int(sys.argv[6])
        stop = sys.argv[7] if len(sys.argv) > 7 else 'cross'
        rows = grow(kind, cad, q, runs, seed, stop=stop); tag = f'grow_{kind}_c{cad}_q{q}_{seed}' + ('_top' if stop == 'top' else '')
    c = collections.Counter((r.get('stop'), r.get('strict'), r.get('gate'), len(r.get('work groups', [])) or None,
                             r.get('joining knots', 0) > 0) for r in rows)
    print('stop, strict, gate, work groups, a joining knot held:')
    for k, v in sorted(c.items(), key=str):
        print(' ', k, v)
    print(round(time.time() - t0, 1), 's', flush=True)
    json.dump({'mode': mode, 'argv': sys.argv[1:], 'rows': rows}, open(HERE / f'out/{tag}.json', 'w'))
