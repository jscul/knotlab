"""height3.py: what the next height does with a tie.  TIED-COPIES-20261203-001.

From a tied stage at height 2 (pairtie.py's samples that are tied, strict and pass the registered gate), height 3 is
made three ways:
- copy: the copying law (COPY-COVER's rule): every knot reads the laws on its own three blocks, as slots, and lays them
  on its distinctions' new blocks, each distinction keeping its slot;
- write: the written substitution: every knot lays the first cover R on its new blocks;
- write+tie: the written substitution, then one new tie at the bottom: the two copies under two knots of the height-2
  stage that share two distinctions are replaced by a fresh pair sample (W_shrink, as in pairtie.py).
Crossings at height 3: layer 1 the first cover's laws, layer 2 the knots of the height-2 stage.  Each stage is read for
strictness, the work graph's groups and (with --gate) the registered gate.
Usage: height3.py PAIRTIE_JSON N SEED [--gate]"""
import sys, itertools, json, random, time, collections
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tied, controls, pairtie


def stage2(T, row, pairs):
    laws, n = controls.stage(T, 2); sp = pairtie.PairSpace()
    knots = list(laws)
    for (a, b), info in zip(pairs, row['pairs']):
        M = [sp.laws.index(tuple(l)) for l in info['sample']]
        cur = pairtie.embed(T, laws, a, b, M, sp)
        drop = {laws[i] for i in range(len(laws)) if i // len(T) in (a, b)}
        knots = [l for l in knots if l not in drop] + cur[len(laws) - 2 * len(T):]
    return knots


def under(t, slots):
    """the law under knot t (height 2) holding slot s[g] of t's group-g distinction's new block"""
    return tuple(sorted((x // 9) * 27 + 3 * (x % 9) + s for x, s in zip(sorted(t), slots)))


def grow(T, K2, how):
    out = set()
    for t in K2:
        if how == 'copy':
            bl = [x // 3 for x in sorted(t)]
            cover = [u for u in K2 if [x // 3 for x in sorted(u)] == bl]
            pats = [tuple(x % 3 for x in sorted(u)) for u in cover]
        else:
            pats = [tuple(l[g] - 3 * g for g in range(3)) for l in T]
        for p in pats:
            out.add(under(t, p))
    return sorted(out)


def retie(T, K2, K3, rng):
    """replace the two copies under a pair of height-2 knots sharing two distinctions by a fresh pair sample"""
    sp = pairtie.PairSpace()
    pairs = [(a, b) for a, b in itertools.combinations(K2, 2) if len(set(a) & set(b)) == 2]
    a, b = rng.choice(pairs)
    shared = sorted(set(a) & set(b)); za = (set(a) - set(b)).pop(); zb = (set(b) - set(a)).pop()
    X, Y = sorted(shared, key=lambda x: x // 9)
    blocks = [[3 * (x % 9) + (x // 9) * 27 + s for s in range(3)] for x in (X, Y, za, zb)]
    old = {under(a, p) for p in [tuple(l[g] - 3 * g for g in range(3)) for l in T]} | \
          {under(b, p) for p in [tuple(l[g] - 3 * g for g in range(3)) for l in T]}
    M = sp.sample(rng)
    name = {3 * bi + s: x for bi, B in enumerate(blocks) for s, x in enumerate(B)}
    new = [tuple(sorted(name[v] for v in sp.laws[i])) for i in M]
    return sorted((set(K3) - old) | set(new)), {'tied pair': [list(a), list(b)], 'tie': sp.tied(M), 'laws': len(M)}


def read3(T, K2, K3, gate):
    cr = {1: tied.plain_crossings(T, 2)[1], 2: [tuple(sorted(k)) for k in K2]}
    tw = tied.Tower(K3, 3, cr); r = tw.read()
    out = {'knots': len(K3), 'strict': r['strict'], 'top bound': r['top bound'], 'knots needed': r['knots needed at the top'],
           'crossings': r['crossings']}
    if r['top bound']:
        ns = tw.need_sets()
        out['groups'] = sorted(len(c) for c in tied.components(len(K3), [N for _, N in ns if N]))
    if gate:
        t0 = time.time(); out['faithful'] = tied.faithful(K3, 81); out['gate seconds'] = round(time.time() - t0, 1)
    return out


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    src, N, seed = args[0], int(args[1]), int(args[2]); gate = '--gate' in sys.argv
    d = json.load(open(src)); T = tied.PATTERNS[d['pattern']]; pairs = [tuple(p) for p in d['pairs']]
    good = [r for r in d['rows'] if r['faithful'] and r['strict'] and any(any(p['tied']) for p in r['pairs'])][:N]
    rng = random.Random(seed); rows = []; t0 = time.time()
    for r in good:
        K2 = stage2(T, r, pairs)
        row = {'height 2 groups': r['groups']}
        for how in ('copy', 'write'):
            K3 = grow(T, K2, how)
            row[how] = read3(T, K2, K3, gate)
        K3 = grow(T, K2, 'write')
        K3t, info = retie(T, K2, K3, rng)
        row['write+tie'] = read3(T, K2, K3t, gate); row['write+tie'].update(info)
        rows.append(row)
        print(json.dumps({k: (v if not isinstance(v, dict) else {kk: vv for kk, vv in v.items() if kk != 'crossings'}) for k, v in row.items()}), flush=True)
    print(round(time.time() - t0, 1), 's')
    json.dump({'source': src, 'rows': rows}, open(HERE / f'out/height3_{Path(src).stem}_{N}_{seed}.json', 'w'))
