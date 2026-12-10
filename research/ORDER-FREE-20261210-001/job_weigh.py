"""Shared-runner job for the order-free study's second run, after the advisor's design check (scripts/longrun.py).
The gate part ran from job.py, which is left as it was frozen; this file imports its readers.

part=weigh
- wt:<law>_<seed>   the 150-name stage under W0 (as grown), W1 (even on stages with the same names and knots; read at
                    5,000 and 10,000 kept swaps), W2 (even keeping every name's count of knots; read at 2,000 and 4,000)
                    and, for law A, W3 (W1 with every knot of the 50-name prefix held fixed; 10,000 kept swaps).
part=reread
- ord:<law>_<seed>  the same 150-name stage read in nine orders: the law's, four drawn by random peeling and four by the
                    pair rule on the stage's own knots (reorder.py). Per order: each name's birth rank, the kinds on the ten
                    first-born names, and for each kind the write that first forces its eight missing words.
- big:A_<seed>      the 1,200-name law-A stage read in three orders (the law's, one peeled, one by the pair rule): the
                    bits of the order's names 100 to 115 and of the law's names 100 to 115, at the prefixes with 150, 300,
                    600 and 1,200 names.
- ref2:<law>_<seed> the gate's refusals to 150 names with the order-only ones split three ways (refusals2.py).
- free:<seed>       W1 without the pair-joined condition (16 law-A stages).
"""
from collections import Counter
from pathlib import Path
import json
import random
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import job as J          # noqa: E402
import reorder as RO     # noqa: E402
import swap as SW        # noqa: E402
import wholes as WH      # noqa: E402

N = 150
W1_READS = (5000, 10000)
W2_READS = (2000, 4000)
W3_KEPT = 10000
WT_LAW_A = J.WEIGH_A[:32]
CFG = {}


def setup(params):
    CFG.update(params)


def cases():
    part = CFG.get('part')
    W = J.stored('W')
    if part in (None, 'weigh'):
        for s in WT_LAW_A + W[:8]:
            yield f'wt:{s}', {'name': s}
    if part in (None, 'reread'):
        for s in J.WEIGH_A + W:
            yield f'ord:{s}', {'name': s}
        for s in J.LOC:
            if s.startswith('A_'):
                yield f'big:{s}', {'name': s}
        for s in J.WEIGH_A + W:
            yield f'ref2:{s}', {'law': s[0], 'seed': int(s[2:])}
        for s in J.WEIGH_A[:16]:
            yield f'free:{s}', {'name': s}


class EarlyFixed(SW.Chain):
    """W3: the W1 move, but the knots of the early stage are never removed (symmetric: the count of movable knots is
    fixed)."""

    def __init__(self, knots, n, seed, fixed):
        super().__init__(knots, n, seed)
        self.fixed = set(fixed)

    def step(self):
        rng = self.rng
        movable = [i for i, k in enumerate(self.K) if k not in self.fixed]
        i = movable[rng.randrange(len(movable))]
        # reuse the parent's move with the chosen index
        k = self.K[i]
        t = tuple(sorted(rng.sample(range(self.n), 3)))
        if t in self.have:
            self.tally['repeat'] += 1
            return False
        for v in k:
            if self.deg[v] == 1 and v not in t:
                self.tally['bare'] += 1
                return False
        Kp = self.K[:i] + self.K[i + 1:]
        held = set()
        for u in Kp:
            held.update(SW.pairs_of(u))
        if not any(p in held for p in SW.pairs_of(t)):
            self.tally['unheld'] += 1
            return False
        Kp.append(t)
        if not SW.joined(Kp):
            self.tally['split'] += 1
            return False
        if not self._gate(Kp, len(Kp) - 1):
            return False
        self.K = Kp
        self.have.discard(k); self.have.add(t)
        for v in k:
            self.deg[v] -= 1
        for v in t:
            self.deg[v] += 1
        self.tally['kept'] += 1
        return True


def prune(knots, W):
    """Lemma 4, repeated: a knot holding a name outside W that no other knot holds says nothing about W."""
    K = [tuple(k) for k in knots]
    Ws = set(W)
    while True:
        cnt = Counter(v for k in K for v in k)
        keep = [k for k in K if not any(cnt[v] == 1 and v not in Ws for v in k)]
        if len(keep) == len(K):
            return K
        K = keep


def words_fast(knots, W):
    """Every word W takes, by a depth-first walk over W's names under SAT assumptions (no blocking clauses), after
    pruning; a name of W in no remaining knot is free. Returns the words as ints with W[j] at bit j."""
    import numpy as np
    K = prune(knots, W)
    present = {v for k in K for v in k}
    if not K:
        return np.arange(1 << len(W), dtype=np.int64)
    s = WH.solver_for(K)
    out = []
    order = [j for j, v in enumerate(W) if v in present]
    free = [j for j, v in enumerate(W) if v not in present]

    def rec(i, ass, val):
        if not s.solve(assumptions=ass):
            return
        if i == len(order):
            out.append(val)
            return
        j = order[i]
        rec(i + 1, ass + [WH.lit(W[j], 0)], val)
        rec(i + 1, ass + [WH.lit(W[j], 1)], val | (1 << j))
    rec(0, [], 0)
    s.delete()
    R = np.array(out, dtype=np.int64)
    for j in free:
        R = np.concatenate([R, R | (1 << j)])
    return np.sort(R)


def bits_fast(knots, W, split=False):
    from math import log2
    import windows as WN
    R = words_fast(knots, W)
    m = len(W)
    rec = {'total': m - log2(len(R))}
    if split:
        c = WN.closures(R, m)
        lr = log2(len(R))
        rec.update({'seen_by_pairs': m - log2(c[2]), 'three': log2(c[2]) - log2(c[3]), 'four': log2(c[3]) - log2(c[4]),
                    'five': log2(c[4]) - log2(c[5]), 'wider': log2(c[5]) - lr})
    return rec


def read_stage(knots, n, seed, first10, bits=True):
    rng = random.Random(seed)
    t0 = time.time()
    ds = J.degree_summary(knots, n)
    sets, other = J.read_kinds(knots, seed)
    top10 = set(ds['top10_names'])
    rec = {'degrees': ds, 'kind_sets': sets, 'kinds': len(sets), 'other_candidates': other,
           'kinds_on_top10': sum(1 for s in sets if set(s['set']) & top10),
           'kinds_on_first10': sum(1 for s in sets if set(s['set']) & set(range(10))),
           'redundant': len(WH.redundant(knots)), 'self_implying_core': len(RO.self_implying_core(knots))}
    if bits:
        out = []
        for W in J.no_knot_sets(knots, n, rng, J.SETS):
            b = bits_fast(knots, W, split=True)
            if b['total'] >= 0.05:
                top = [v for v in J.top_names(knots, 10 + len(W)) if v not in W][:10]
                b['no_top10'] = bits_fast(J.without(knots, top), W)['total']
                b['no_random10'] = [bits_fast(J.without(knots, rng.sample([v for v in range(n) if v not in W], 10)),
                                              W)['total'] for _ in range(J.RANDOM)]
            out.append({'W': W, **b})
        rec['sets'] = out
    rec['read_seconds'] = round(time.time() - t0, 1)
    return rec


def run_chain(chain, reads, n, seed, first10):
    out = {}
    t0 = time.time()
    steps = 0
    for target in reads:
        while chain.tally['kept'] < target:
            chain.step(); steps += 1
        out[str(target)] = read_stage(list(chain.K), n, seed, first10, bits=target == reads[-1])
        out[str(target)]['steps'] = steps
    out['tally'] = dict(chain.tally)
    out['chain_seconds'] = round(time.time() - t0, 1)
    return out


def words5(knots, S):
    """The words a set S takes on the stage `knots`; a name in no knot is free."""
    from itertools import product
    present = {v for k in knots for v in k}
    s = WH.solver_for(knots)
    out = set()
    for w in product((0, 1), repeat=len(S)):
        if s.solve(assumptions=[WH.lit(v, b) for v, b in zip(S, w) if v in present]):
            out.add(w)
    s.delete()
    return out


def first_forcing(order, S, missing):
    """The least prefix length L at which every word in `missing` is missing on S (missing words only grow)."""
    lo, hi = 1, len(order)
    while lo < hi:
        mid = (lo + hi) // 2
        if missing.isdisjoint(words5(order[:mid], S)):
            hi = mid
        else:
            lo = mid + 1
    return lo


def spearman_rank_degree(order):
    from scipy.stats import spearmanr
    rank = RO.birth_ranks(order)
    deg = Counter(v for k in order for v in k)
    names = sorted(rank)
    return float(spearmanr([rank[v] for v in names], [-deg[v] for v in names]).correlation)


def orders_of(knots, seed, n_random, n_pair):
    out = {'law': list(knots)}
    for i in range(n_random):
        out[f'peel{i}'] = RO.random_order(knots, random.Random(f'peel-{seed}-{i}'))
    for i in range(n_pair):
        out[f'pair{i}'] = RO.pair_order(knots, random.Random(f'pair-{seed}-{i}'))
    return out


def run(case_id, payload):
    kind = case_id.split(':')[0]
    if kind == 'ref2':
        p = subprocess.run([sys.executable, '-B', str(HERE / 'refusals2.py'), payload['law'], str(payload['seed']), str(N)],
                           capture_output=True, text=True, cwd=ROOT, check=True)
        return json.loads(p.stdout.strip().splitlines()[-1])
    name = payload['name']
    seed = int(name.split('_')[1])
    if kind == 'big':
        knots = J.prefix(J.load(name), 1200)
        if len({v for k in knots for v in k}) < 1200:
            return None
        orders = orders_of(knots, seed, 1, 1)
        law_rank = RO.birth_ranks(orders['law'])
        law_set = sorted(v for v, r in law_rank.items() if 100 <= r < 116)
        out = {}
        for oname, order in orders.items():
            if order is None:
                out[oname] = None
                continue
            rank = RO.birth_ranks(order)
            sets = {'order_100_115': sorted(v for v, r in rank.items() if 100 <= r < 116), 'law_100_115': law_set}
            rec = {'spearman_rank_degree': spearman_rank_degree(order), 'sets': {}}
            for sname, W in sets.items():
                rec['sets'][sname] = {'W': W, 'bits': {str(size): bits_fast(RO.prefix_names(order, size), W)['total']
                                                       for size in (150, 300, 600, 1200)}}
            out[oname] = rec
        return out
    knots = J.prefix(J.load(name), N)
    if kind == 'free':
        ch = SW.Chain(knots, N, seed, joined_required=False)
        while ch.tally['kept'] < J.FREE_KEPT:
            ch.step()
        sets, other = J.read_kinds(list(ch.K), seed)
        return {'kinds': len(sets), 'other_candidates': other, 'degrees': J.degree_summary(ch.K, N),
                'joined': SW.joined(ch.K), 'tally': dict(ch.tally)}
    if kind == 'ord':
        sets, other = J.read_kinds(knots, seed)
        kinds = []
        for s in sets:
            S = s['set']
            allowed = words5(knots, S)
            from itertools import product
            kinds.append({'set': S, 'class': s['class'], 'pair': s['pair'],
                          'missing': sorted(set(product((0, 1), repeat=5)) - allowed)})
        orders = orders_of(knots, seed, 4, 4)
        deg = Counter(v for k in knots for v in k)
        top10 = set(J.top_names(knots, 10))
        out = {'kinds': [{'set': k['set'], 'class': k['class']} for k in kinds], 'orders': {}}
        for oname, order in orders.items():
            if order is None:
                out['orders'][oname] = None
                continue
            rank = RO.birth_ranks(order)
            first10 = {v for v, r in rank.items() if r < 10}
            rec = {'spearman_rank_degree': spearman_rank_degree(order), 'first10': sorted(first10),
                   'first10_knots': sum(deg[v] for v in first10), 'first10_in_top10': len(first10 & top10),
                   'kinds_on_first10': sum(1 for k in kinds if set(k['set']) & first10), 'forcing': []}
            seen = set()
            names_before = []
            for k in order:
                names_before.append(set(seen)); seen |= set(k)
            for k in kinds:
                L = first_forcing(order, k['set'], set(map(tuple, k['missing'])))
                w = order[L - 1]
                rec['forcing'].append({'index': L - 1, 'knot': list(w), 'fresh': not set(w) <= names_before[L - 1],
                                       'ranks': [rank[v] for v in k['set']]})
            out['orders'][oname] = rec
        return out
    # wt
    out = {'W0': read_stage(knots, N, seed, True)}
    out['W1'] = run_chain(SW.Chain(knots, N, seed), W1_READS, N, seed, False)
    out['W2'] = run_chain(SW.DegreeChain(knots, N, seed), W2_READS, N, seed, True)
    if name.startswith('A_'):
        early = J.prefix(knots, 50)
        out['W3'] = run_chain(EarlyFixed(knots, N, seed, early), (W3_KEPT,), N, seed, True)
        out['W3']['early_knots'] = len(early)
    return out
