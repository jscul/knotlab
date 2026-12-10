"""Shared-runner job for the order-free study (scripts/longrun.py).

Cases:
- red:<arm>_<seed>   redundant knots (implied by all the others) at 150, 300, 600 and 1,200 names on every stored history;
- ref:<law>_<seed>   the gate's refusals to 150 names on a regrown history, classed (refusals.py, in its own process);
- wt:<law>_<seed>    the 150-name stage under three weightings: W0 as grown, W1 the even weighting on stages with the
                     same names and knots, W2 the even weighting keeping every name's count of knots; read on each;
- free:<seed>        W1 without the pair-joined condition (the scaffold's other choice), read for kinds only;
- loc:<law>_<seed>   at 1,200 names, the bits names 100 to 115 keep with the knots of names 0 to 9 deleted, against the
                     knots of the 10 names with most knots (inside and outside 0 to 9), each beside random deletions.
Every read takes a set of knots and nothing else; names 0 to 9 are used only to compare W0 and W2 with the first names.
"""
from collections import Counter
from itertools import combinations
from math import log2
from pathlib import Path
import gzip
import json
import random
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
STORED = ROOT / 'research/LATE-KINDS-20261209-001/histories'
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / 'research/NEWBORN-FACTS-20261209-001'))
sys.path.insert(0, str(ROOT / 'research/EMERGENT-RATE-20261210-001'))
import wholes as WH      # noqa: E402
import swap as SW        # noqa: E402

N = 150
W1_READS = (5000, 10000)          # kept swaps at which W1 is read (the first for the mixing check)
W2_READS = (2500, 5000)
FREE_KEPT = 10000
SETS = 2                          # 16-name sets with no knot among them, per stage
RANDOM = 3                        # random deletions beside each structured one
CFG = {}


def setup(params):
    CFG.update(params)


def load(name):
    h = json.loads(gzip.decompress((STORED / f'{name}.json.gz').read_bytes()))
    return [tuple(sorted(k)) for k in h['start']] + [tuple(sorted(k)) for k in h['accepted']]


def prefix(knots, n):
    """The longest prefix with at most n names (the stage just before name n + 1 is born)."""
    out, seen = [], set()
    for k in knots:
        if len(seen | set(k)) > n:
            break
        seen |= set(k); out.append(k)
    return out


def stored(prefix_):
    return sorted(p.name[:-8] for p in STORED.glob(f'{prefix_}_*.json.gz'))


def cases():
    """part=gate: redundant knots, refusals and locality at 1,200 names; part=weigh: the three weightings and W1 without
    the pair-joined condition. No part given: every case."""
    part = CFG.get('part')
    if part in (None, 'gate'):
        for s in stored('A') + stored('W') + stored('D') + stored('T'):
            yield f'red:{s}', {'name': s}
        for s in WEIGH_A:
            yield f'ref:{s}', {'law': 'A', 'seed': int(s[2:])}
        for s in stored('W'):
            yield f'ref:{s}', {'law': 'W', 'seed': int(s[2:])}
        for s in LOC:
            yield f'loc:{s}', {'name': s}
    if part in (None, 'weigh'):
        for s in WEIGH_A + stored('W'):
            yield f'wt:{s}', {'name': s}
        for s in WEIGH_A[:16]:
            yield f'free:{s}', {'name': s}


# The first 64 growing rate-sample seeds by number (stored by the late-kinds study), read here at 150 names.
_rate = sorted((p.name[:-8] for p in STORED.glob('A_7*.json.gz')), key=lambda s: int(s[2:]))
WEIGH_A = _rate[:64]
# LEVEL-LOCAL's Part B histories: the late-kinds big law-A arm and the walk law, read at 1,200 names.
LOC = sorted(p.name[2:-5] for p in (ROOT / 'research/LEVEL-LOCAL-20261210-001/out').glob('b_*.json'))


def degree_summary(knots, n):
    deg = Counter(v for k in knots for v in k)
    d = sorted(deg.values(), reverse=True)
    fan = Counter()
    for k in knots:
        for p in SW.pairs_of(k):
            fan[p] += 1
    f = sorted(fan.values(), reverse=True)
    top10 = sorted(deg, key=lambda v: (-deg[v], v))[:10]
    return {'knots': len(knots), 'names': len(deg), 'top10_knots': sum(d[:10]), 'max_knots': d[0],
            'names_in_one_knot': sum(1 for x in d if x == 1), 'first10_knots': sum(deg[v] for v in range(10)),
            'held_pairs': len(fan), 'max_pair_knots': f[0], 'pairs_with_3plus': sum(1 for x in f if x >= 3),
            'top10_names': top10}


def read_kinds(knots, seed):
    import newborns as NB
    sets, other, _ = NB.read_kind_fast(knots, random.Random(seed))
    return sets, other


def bits_of(knots, W):
    """Bits W hides in support, split by part size. A name of W in no kept knot is free and changes no term, so the
    words are read on the others."""
    import windows as WN
    present = {v for k in knots for v in k}
    W = [v for v in W if v in present]
    m = len(W)
    if m < 3:
        return {'total': 0.0}
    R = WN.words_on(knots, W)
    c = WN.closures(R, m)
    lr = log2(len(R))
    return {'total': m - lr, 'seen_by_pairs': m - log2(c[2]), 'three': log2(c[2]) - log2(c[3]),
            'four': log2(c[3]) - log2(c[4]), 'five': log2(c[4]) - log2(c[5]), 'wider': log2(c[5]) - lr}


def no_knot_sets(knots, n, rng, count):
    """Uniform 16-name sets with no knot among their names (seeded rejection)."""
    out = []
    while len(out) < count:
        W = sorted(rng.sample(range(n), 16))
        Ws = set(W)
        if not any(set(k) <= Ws for k in knots):
            out.append(W)
    return out


def top_names(knots, count, exclude=()):
    deg = Counter(v for k in knots for v in k)
    return sorted((v for v in deg if v not in exclude), key=lambda v: (-deg[v], v))[:count]


def without(knots, names):
    names = set(names)
    return [k for k in knots if not set(k) & names]


def locality_1200(knots, W, rng):
    """LEVEL-LOCAL's first-names arm beside two arms that need no birth order: the bits W keeps with every knot on
    names 0 to 9 deleted, on the 10 names with most knots, and on the 10 names with most knots outside 0 to 9, each
    beside RANDOM deletions of as many uniform knots."""
    rec = {'full': bits_of(knots, W)}
    top = top_names(knots, 10)
    arms = {'no_first10': range(10), 'no_top10': top, 'no_top10_outside_first10': top_names(knots, 10, range(10))}
    rec['top10'] = top
    for name, drop in arms.items():
        kept = without(knots, drop)
        rec[name] = {'kept_knots': len(kept), 'bits': bits_of(kept, W)['total'],
                     'random_bits': [bits_of(rng.sample(knots, len(kept)), W)['total'] for _ in range(RANDOM)]}
    return rec


def read_stage(knots, n, seed, first10, bits=True):
    rng = random.Random(seed)
    t0 = time.time()
    ds = degree_summary(knots, n)
    sets, other = read_kinds(knots, seed)
    top10 = set(ds['top10_names'])
    rec = {'degrees': ds, 'kind_sets': sets, 'kinds': len(sets), 'other_candidates': other,
           'kinds_on_top10': sum(1 for s in sets if set(s['set']) & top10),
           'kinds_on_first10': sum(1 for s in sets if set(s['set']) & set(range(10))),
           'redundant': len(WH.redundant(knots))}
    if bits:
        rec['sets'] = [{'W': W, **bits_of(knots, W)} for W in no_knot_sets(knots, n, rng, SETS)]
    rec['read_seconds'] = round(time.time() - t0, 1)
    return rec


def run_chain(chain, reads, n, seed, first10):
    out = {}
    t0 = time.time()
    steps = 0
    for target in reads:
        while chain.tally['kept'] < target:
            chain.step(); steps += 1
        last = target == reads[-1]
        out[str(target)] = read_stage(list(chain.K), n, seed, first10, bits=last)
        out[str(target)]['steps'] = steps
    out['tally'] = dict(chain.tally)
    out['chain_seconds'] = round(time.time() - t0, 1)
    return out


def run(case_id, payload):
    kind = case_id.split(':')[0]
    if kind == 'red':
        knots = load(payload['name'])
        out = {}
        for size in (150, 300, 600, 1200):
            S = prefix(knots, size)
            if len({v for k in S for v in k}) < size:
                out[str(size)] = None
                continue
            r = WH.redundant(S)
            pos = {k: i for i, k in enumerate(S)}
            out[str(size)] = {'knots': len(S), 'redundant': len(r), 'positions': sorted(pos[k] for k in r),
                              'start_knot_redundant': (0, 1, 2) in r}
        return out
    if kind == 'loc':
        knots = prefix(load(payload['name']), 1200)
        if len({v for k in knots for v in k}) < 1200:
            return None
        return locality_1200(knots, list(range(100, 116)), random.Random(int(payload['name'].split('_')[1])))
    if kind == 'ref':
        p = subprocess.run([sys.executable, '-B', str(HERE / 'refusals.py'), payload['law'], str(payload['seed']), str(N)],
                           capture_output=True, text=True, cwd=ROOT, check=True)
        return json.loads(p.stdout.strip().splitlines()[-1])
    knots = prefix(load(payload['name']), N)
    seed = int(payload['name'].split('_')[1])
    if kind == 'free':
        ch = SW.Chain(knots, N, seed, joined_required=False)
        while ch.tally['kept'] < FREE_KEPT:
            ch.step()
        sets, other = read_kinds(list(ch.K), seed)
        return {'kinds': len(sets), 'other_candidates': other, 'degrees': degree_summary(ch.K, N),
                'joined': SW.joined(ch.K), 'tally': dict(ch.tally)}
    out = {'W0': read_stage(knots, N, seed, True)}
    out['W1'] = run_chain(SW.Chain(knots, N, seed), W1_READS, N, seed, False)
    out['W2'] = run_chain(SW.DegreeChain(knots, N, seed), W2_READS, N, seed, True)
    return out
