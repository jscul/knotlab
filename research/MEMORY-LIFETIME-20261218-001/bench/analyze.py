"""MEMORY-LIFETIME-20261218-001: the frozen analysis of the free continuations.

    systemd-run --user --scope -q -p MemoryMax=8G .venv/bin/python -B \
        research/MEMORY-LIFETIME-20261218-001/bench/analyze.py
Reads bench/out/cont_*.json; writes bench/out/analysis.json.

Per run: the draw at which no output of the transfer pays any more (the paid reading's memory ends
there in that run), the first settled draw, the lists' shape at the start, at the first settlement
and at the horizon (second payer; first payer as a check), the co-presence shape at the horizon.
Per branch: their distributions, and the total-variation distance between the two branches'
empirical laws of each shape at the horizon (16 runs each; a sample, not a law).

The stop test on the law's own fixed states: for every pair (branch-1 run i, branch-2 run j) whose
first-settled states have descendant-draw counts within 4 of each other, search pure moves
(pure.py, validated by names) for a joining with equal descendant counts: layers to depth 8 from
each settled state, layer cap 300,000 (a cut layer is recorded, and the pair reported as "cut" if
no joining was found before the cut); then up to four joinings are replayed by names (the runs
rebuilt from their seeds to the settled draw) and the two descendant tables tested for renaming.
"""
from fractions import Fraction as F
from collections import Counter
from pathlib import Path
import json
import resource
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import pure  # noqa: E402

T0 = time.time()
OUT = Path(__import__('os').environ.get('ML_OUT', str(HERE / 'out')))
DEPTH, CAP, WINDOW, REPLAYS = 8, 150_000, 4, 4


def tick(m):
    print('%7.1f s  %s' % (time.time() - T0, m), flush=True)


def load(pattern):
    runs = []
    for p in sorted(OUT.glob(pattern)):
        runs.append(json.loads(p.read_text()))
    return runs


def copresence_graph(cop):
    """Pairs of issues whose descendants share a part, up to renaming of the four issues."""
    from itertools import permutations, combinations
    edges = set()
    for st in cop:
        for a, b in combinations(sorted(set(st)), 2):
            edges.add((a, b))
    best = None
    for p in permutations('UPQR'):
        m = dict(zip('UPQR', p))
        t = tuple(sorted(''.join(sorted((m[a], m[b]))) for a, b in edges))
        if best is None or t < best:
            best = t
    return ','.join(best) if best else 'none'


def run_summary(d):
    rows = [r for r in d['draws'] if r['descendants']]
    shape0 = d['checkpoints'][0]['lists_shape']
    fs = d['first_settled']
    at_fs = None
    changed_after = None
    if fs:
        at_fs = next(r['lists_shape'] for r in rows if r['t'] == fs['t'])
        changed_after = any(r['lists_shape'] != at_fs for r in rows if r['t'] > fs['t'])
    last = d['checkpoints'][-1]
    shapes = [r['lists_shape'] for r in rows]
    after = [r['settled'] for r in rows if fs and r['t'] > fs['t']]
    returns = sum(1 for a, b in zip(after, after[1:]) if a and not b)
    first_change = next((r['t'] for r in rows if r['lists_shape'] != shape0), None)
    return dict(seed=d['seed'], start=d['start'], weighting=d['weighting'], horizon=d['horizon'],
                paid_start=d['checkpoints'][0]['paying'], paid_zero=d['paid_zero'],
                first_settled=dict(t=fs['t'], nD=fs['nD']) if fs else None,
                shape_start=shape0, shape_at_first_settled=at_fs, shape_changed_after_first_settled=changed_after,
                first_shape_change=first_change, distinct_shapes=sorted(set(shapes)),
                shape_horizon=last['lists_shape'], first_payer_shape_horizon=last['lists_first_payer_shape'],
                copresence_horizon=last['copresence_shape'], paying_horizon=last['paying'],
                copresence_graph_start=copresence_graph(d['checkpoints'][0]['copresence']),
                copresence_graph_horizon=copresence_graph(last['copresence']),
                nD_horizon=last['nD'], parts_horizon=last['descendant_parts'][:8],
                settled_share_after_first=(sum(after) / len(after)) if after else None,
                guard_returns_after_first=returns,
                reader_prices_start={X: v.get('named_price') for X, v in d['checkpoints'][0]['outputs'].items()})


def tv(a, b):
    ca, cb = Counter(a), Counter(b)
    keys = set(ca) | set(cb)
    return F(sum(abs(F(ca[k], len(a)) - F(cb[k], len(b))) for k in keys), 2)


def branch_summary(S):
    pz = [s['paid_zero']['t'] for s in S if s['paid_zero']]
    fs = [s['first_settled']['t'] for s in S if s['first_settled']]
    return dict(runs=len(S), paid_zero_reached=len(pz), paid_zero_t=sorted(pz),
                paid_zero_mean=(sum(pz) / len(pz)) if pz else None,
                first_settled_reached=len(fs), first_settled_t=sorted(fs),
                shape_at_first_settled=Counter(s['shape_at_first_settled'] for s in S),
                shape_changed_after_first_settled=sum(1 for s in S if s['shape_changed_after_first_settled']),
                settled_share_after_first=[round(s['settled_share_after_first'], 3) for s in S
                                           if s['settled_share_after_first'] is not None],
                shape_horizon=Counter(s['shape_horizon'] for s in S),
                copresence_graph_start=Counter(s['copresence_graph_start'] for s in S),
                copresence_graph_horizon=Counter(s['copresence_graph_horizon'] for s in S))


def settled_state(d):
    fs = d['first_settled']
    return tuple(sorted((tuple(p[0]), p[1]) for p in fs['parts'])), fs['nD']


def hashed_layers(st):
    flag = {}
    L = pure.layers(st, DEPTH, CAP, flag)
    return [frozenset(hash(x) for x in layer) for layer in L], flag.get('cut')


def join_pair(La, ca, n1, Lb, cb, n2):
    """Equal descendant counts: n1 + d1 = n2 + d2.  Returns (d1, d2) or None, and whether a cut
    round could hide a joining."""
    for d1 in range(len(La)):
        d2 = n1 + d1 - n2
        if d2 < 0:
            continue
        if d2 >= len(Lb):
            break
        if La[d1] & Lb[d2]:
            return (d1, d2), False
    return None, bool(ca or cb)


def joinability(B1, B2):
    """B1, B2: lists of run dicts (main runs).  Rounds are cached as sets of state hashes (memory);
    a hash match is confirmed on the states themselves when its path is extracted."""
    states = {}
    for b, runs in (('1', B1), ('2', B2)):
        for d in runs:
            if d['first_settled']:
                states[(b, d['seed'])] = settled_state(d)
    cache = {}
    for key, (st, n) in sorted(states.items()):
        cache[key] = hashed_layers(st)
        tick('rounds for branch %s run %d (nD %d): %s%s' % (key[0], key[1], n, [len(x) for x in cache[key][0]],
                                                         ' cut' if cache[key][1] else ''))
    out = {'across': [], 'within branch 1': [], 'within branch 2': []}
    keys = sorted(states)
    for i, ka in enumerate(keys):
        for kb in keys[i + 1:]:
            (sa, na), (sb, nb) = states[ka], states[kb]
            if abs(na - nb) > WINDOW:
                continue
            if ka[0] == kb[0]:
                where = 'within branch ' + ka[0]
            elif ka[0] == '1':
                where = 'across'
            else:
                continue
            hit, cut = join_pair(cache[ka][0], cache[ka][1], na, cache[kb][0], cache[kb][1], nb)
            out[where].append(dict(run1=ka[1], run2=kb[1], nD=[na, nb], joined=bool(hit), cut=cut,
                                   d=list(hit) if hit else None))
    for where, J in out.items():
        tick('%s: %d pairs tested, %d joined, %d cut, %d none within depth' % (
            where, len(J), sum(q['joined'] for q in J), sum(q['cut'] for q in J),
            sum(1 for q in J if not q['joined'] and not q['cut'])))
    return out, states


def extract(states, q, b1, b2):
    """Full rounds for one joined pair, the joining state and both move lists (confirms the hash match)."""
    (sa, na), (sb, nb) = states[(b1, q['run1'])], states[(b2, q['run2'])]
    d1, d2 = q['d']
    La = pure.layers(sa, d1, 10 ** 9)
    Lb = pure.layers(sb, d2, 10 ** 9)
    common = set(La[d1]) & set(Lb[d2])
    assert common, 'hash match not confirmed'
    st = min(common)
    return dict(state=[[list(p[0]), p[1]] for p in st], moves1=pure.path(La, d1, st), moves2=pure.path(Lb, d2, st))


def replay(pairs, B):
    """Rebuild each run to its first settled draw by its seed, apply the joining moves by names (parts
    located by their natural groups), and test the two descendant tables for renaming; the lineage
    lists' shapes at both ends are recorded."""
    import core as C
    import cont
    out = []
    cache = {}

    def P(f):
        if f not in cache:
            cache[f] = C.Part(f)
        return cache[f]

    def rebuild(branch, seed, t):
        r = cont.Run(branch, seed)
        r.paying_now = 0
        while r.t < t:
            r.draw()
        return r

    def groups_of(r, i):
        gs = {}
        for x in r.w.menus()[i][0]:
            gs.setdefault(r.group[x], []).append(x)
        return sorted((sorted(g) for g in gs.values()), key=lambda g: g[0])

    def apply(r, move):
        sizes, c = tuple(move['part'][0]), move['part'][1]
        lab = move['move']
        for i in r.descendant_factors():
            gs = groups_of(r, i)
            if tuple(sorted(len(g) for g in gs)) != sizes or cont.pure_over(r.w.factors[i], gs) != c:
                continue
            if lab.startswith('cross'):
                a, b = map(int, lab.split()[1].split(','))
                ga = next(g for g in gs if len(g) == a)
                gb = next(g for g in gs if len(g) == b and g is not ga)
                x, y = ga[0], gb[0]
            else:
                n = int(lab.split()[1])
                g = next(g for g in gs if len(g) == n)
                x, y = g[0], g[1]
            z0 = C.first_name(r.w.k)
            r.w = r.w.pay(x, y)
            gid = r.gid
            r.gid += 1
            for z in range(z0, z0 + 6):
                r.desc[z] = r.desc[x] | r.desc[y]
                r.group[z] = gid
            for v in (x, y):
                r.desc.pop(v, None)
                r.group.pop(v, None)
            return
        raise AssertionError(('no part of that form', move))
    for q in pairs:
        d1 = next(d for d in B['1'] if d['seed'] == q['run1'])
        d2 = next(d for d in B['2'] if d['seed'] == q['run2'])
        r1 = rebuild(1, q['run1'], d1['first_settled']['t'])
        r2 = rebuild(2, q['run2'], d2['first_settled']['t'])
        start_shapes = [cont.shape(r1.lists(r1.w.lineage)), cont.shape(r2.lists(r2.w.lineage))]
        for m in q['joining']['moves1']:
            apply(r1, m)
        for m in q['joining']['moves2']:
            apply(r2, m)
        p1 = [P(r1.w.factors[i]) for i in r1.descendant_factors()]
        p2 = [P(r2.w.factors[i]) for i in r2.descendant_factors()]
        same = C.renamings(p1, p2)
        out.append(dict(run1=q['run1'], run2=q['run2'], renamings_by_names=same,
                        descendant_names=[sum(p.n for p in p1), sum(p.n for p in p2)],
                        lists_shapes_at_settlement=start_shapes,
                        lists_shapes_at_the_joining=[cont.shape(r1.lists(r1.w.lineage)), cont.shape(r2.lists(r2.w.lineage))]))
        tick('replay runs %d and %d: renamings by names = %s, shapes %s' % (q['run1'], q['run2'], same,
                                                                           out[-1]['lists_shapes_at_the_joining']))
    return out


def urn(runs, at):
    """Share of the starting part that was largest just after the choice, among descendant names,
    at checkpoint t = at: mean and standard error over runs."""
    xs = []
    for d in runs:
        c = next((c for c in d['checkpoints'] if c['t'] == at and c['why'] == 'every'), None)
        if at == 0:
            c = d['checkpoints'][0]
        if c is None:
            continue
        sp, s0 = c['starting_parts'], c['starting_parts_at_choice']
        j = max(range(len(s0)), key=lambda i: s0[i])
        xs.append(sp[j] / sum(sp))
    n = len(xs)
    if not n:
        return dict(t=at, runs=0, mean='not run')
    m = sum(xs) / n
    se = (sum((x - m) ** 2 for x in xs) / (n - 1) / n) ** 0.5 if n > 1 else None
    return dict(t=at, runs=n, mean=round(m, 4), se=round(se, 4) if se else None)


def main():
    main1 = [d for d in load('cont_b1_s*.json') if d['start'] == 'UP' and d['weighting'] == 'frozen']
    main2 = [d for d in load('cont_b2_s*.json') if d['start'] == 'UQ' and d['weighting'] == 'frozen']
    res = {}
    S1, S2 = [run_summary(d) for d in main1], [run_summary(d) for d in main2]
    res['runs'] = dict(branch1=S1, branch2=S2)
    res['branch 1'], res['branch 2'] = branch_summary(S1), branch_summary(S2)
    res['total variation between the branches at the horizon (16 runs each)'] = dict(
        lists_shape=str(tv([s['shape_horizon'] for s in S1], [s['shape_horizon'] for s in S2])),
        copresence_graph=str(tv([s['copresence_graph_horizon'] for s in S1],
                                [s['copresence_graph_horizon'] for s in S2])),
        paying=str(tv([s['paying_horizon'] for s in S1], [s['paying_horizon'] for s in S2])))
    tick('summaries done')
    J, states = joinability(main1, main2)
    res['joinability of first-settled states'] = dict(
        window=WINDOW, depth=DEPTH, cap=CAP, **{w: dict(pairs=q, tested=len(q), joined=sum(x['joined'] for x in q),
                                                       cut=sum(x['cut'] for x in q),
                                                       none_within_depth=sum(1 for x in q if not x['joined'] and not x['cut']))
                                               for w, q in J.items()})
    joined = sorted((q for q in J['across'] if q['joined']), key=lambda q: (q['nD'][0] + q['nD'][1], q['run1'], q['run2']))
    for q in joined[:REPLAYS]:
        q['joining'] = extract(states, q, '1', '2')
    res['replays by names'] = replay(joined[:REPLAYS], {'1': main1, '2': main2})
    # the starting parts against the urn (advisor): mean share of the largest starting part
    res['starting parts against the urn'] = {
        'branch 1 (urn mean 44/92 = 0.4783, limit Beta(11, 12), sd 0.102)': [urn(main1, t) for t in (0, 500, 1000, 1500, 2000)],
        'branch 2 (urn mean 58/92 = 0.6304, limit Beta(14.5, 8.5), sd 0.099)': [urn(main2, t) for t in (0, 500, 1000, 1500, 2000)]}
    res['names without partner and survivors at the horizon'] = {
        b: dict(max_without_partner=max(c['descendant_names_without_partner'] for d in runs for c in d['checkpoints']),
                alive_at_choice_still_living=[d['checkpoints'][-1]['names_alive_at_choice_still_living'] for d in runs])
        for b, runs in (('branch 1', main1), ('branch 2', main2))}
    # scaffold variations
    var = {}
    for d in load('cont_b*_s*_*.json'):
        key = '%s %s' % (d['start'], d['weighting'])
        var.setdefault(key, []).append(run_summary(d))
    res['scaffold variations'] = {k: dict(runs=v, summary=branch_summary(v)) for k, v in sorted(var.items())}
    res['compute'] = dict(seconds=round(time.time() - T0, 1),
                          peak_resident_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    (OUT / 'analysis.json').write_text(json.dumps(res, indent=1, default=str))
    tick('written analysis.json')


if __name__ == '__main__':
    main()
