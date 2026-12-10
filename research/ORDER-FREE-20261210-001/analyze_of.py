"""Tables for the order-free study from the shared runner's results (runs/gate, runs/weigh) and the census.
Run from the repository root:  .venv/bin/python -B research/ORDER-FREE-20261210-001/analyze_of.py
Writes analysis.json beside this file and prints the tables.
"""
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean, median
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from longrun import load_results  # noqa: E402


def records(run):
    p = HERE / 'runs' / run
    if not (p / 'results.jsonl').exists():
        return {}
    return {cid: r for cid, r in load_results(str(p)).items()}


def ok(rec):
    return rec.get('status') == 'ok'


def value(rec):
    return rec.get('result')


def gate_tables(R):
    out = {}
    # refusals
    for law in ('A', 'W'):
        rows = [value(r) for c, r in R.items() if c.startswith(f'ref:{law}_') and ok(r)]
        if not rows:
            continue
        tot = Counter()
        per = []
        for x in rows:
            t = Counter()
            for k, v in x['tally'].items():
                reason, kind_, cls = k.split('|')
                tot[cls] += v; t[cls] += v
            n = sum(t.values())
            per.append(t['order_only'] / n if n else 0.0)
        n = sum(tot.values())
        out[f'refusals_{law}'] = {
            'histories': len(rows), 'same_as_stored': sum(1 for x in rows if x['same_as_stored']),
            'refused': n, 'by_class': dict(tot), 'order_only_share_pooled': tot['order_only'] / n,
            'order_only_share_median': median(per), 'histories_under_10pct': sum(1 for p in per if p < 0.10),
            'max_share': max(per)}
    # redundant knots
    red = defaultdict(list)
    start = defaultdict(int)
    for c, r in R.items():
        if not c.startswith('red:') or not ok(r):
            continue
        arm = c[4:].split('_')[0]
        for size, v in value(r).items():
            if v is None:
                continue
            red[(arm, size)].append(v['redundant'] / v['knots'])
            start[(arm, size)] += v['start_knot_redundant']
    out['redundant'] = {f'{a} {s}': {'stages': len(v), 'mean_share': mean(v), 'min': min(v), 'max': max(v),
                                     'start_knot_redundant': start[(a, s)]}
                        for (a, s), v in sorted(red.items())}
    # locality at 1,200 names
    for law in ('A', 'W'):
        rows = [value(r) for c, r in R.items() if c.startswith(f'loc:{law}_') and ok(r) and value(r)]
        if not rows:
            continue
        o = {'histories': len(rows), 'full_median': median(x['full']['total'] for x in rows)}
        for arm in ('no_first10', 'no_top10', 'no_top10_outside_first10'):
            kept = [x[arm]['bits'] / x['full']['total'] for x in rows if x['full']['total'] > 0]
            rnd = [mean(x[arm]['random_bits']) / x['full']['total'] for x in rows if x['full']['total'] > 0]
            below = sum(1 for x in rows if x[arm]['bits'] < mean(x[arm]['random_bits']))
            o[arm] = {'kept_share_median': median(kept), 'random_share_median': median(rnd),
                      'below_random': below, 'kept_knots_median': median(x[arm]['kept_knots'] for x in rows)}
        o['top10_overlap_first10_median'] = median(len(set(x['top10']) & set(range(10))) for x in rows)
        o['no_top10_le_no_first10'] = sum(1 for x in rows if x['no_top10']['bits'] <= x['no_first10']['bits'])
        out[f'locality_{law}'] = o
    return out


def weigh_tables(R):
    out = {}
    by = defaultdict(lambda: defaultdict(list))
    for c, r in R.items():
        if not c.startswith('wt:') or not ok(r):
            continue
        law = c[3:].split('_')[0]
        v = value(r)
        stages = {'W0': v['W0']}
        for w, reads in (('W1', ('5000', '10000')), ('W2', ('2500', '5000'))):
            stages[w + '_early'] = v[w][reads[0]]
            stages[w] = v[w][reads[1]]
        for w, s in stages.items():
            by[law][w].append(s)
    for law, d in by.items():
        o = {}
        for w, ss in d.items():
            row = {'stages': len(ss), 'holding_kind': sum(1 for s in ss if s['kinds'] > 0),
                   'kind_sets_mean': mean(s['kinds'] for s in ss),
                   'other_candidates_median': median(s['other_candidates'] for s in ss),
                   'redundant_median': median(s['redundant'] for s in ss),
                   'top10_knots_median': median(s['degrees']['top10_knots'] for s in ss),
                   'first10_knots_median': median(s['degrees']['first10_knots'] for s in ss),
                   'max_pair_knots_median': median(s['degrees']['max_pair_knots'] for s in ss),
                   'pairs_with_3plus_median': median(s['degrees']['pairs_with_3plus'] for s in ss),
                   'held_pairs_median': median(s['degrees']['held_pairs'] for s in ss)}
            sets = [s['kinds_on_top10'] for s in ss]; tot = sum(s['kinds'] for s in ss)
            if tot:
                row['kind_sets_on_top10'] = sum(sets) / tot
                row['kind_sets_on_first10'] = sum(s['kinds_on_first10'] for s in ss) / tot
            bits = [b for s in ss for b in s.get('sets', [])]
            if bits:
                row['bits_mean'] = mean(b['total'] for b in bits)
                row['bits_median'] = median(b['total'] for b in bits)
                for k in ('three', 'four', 'five', 'wider'):
                    row[f'bits_{k}_mean'] = mean(b.get(k, 0.0) for b in bits)
            o[w] = row
        out[f'weightings_{law}'] = o
    free = [value(r) for c, r in R.items() if c.startswith('free:') and ok(r)]
    if free:
        out['W1_without_pair_joined'] = {'stages': len(free), 'holding_kind': sum(1 for f in free if f['kinds'] > 0),
                                         'other_candidates_median': median(f['other_candidates'] for f in free),
                                         'still_pair_joined': sum(1 for f in free if f['joined'])}
    return out


def main():
    res = {}
    G = records('gate')
    if G:
        res['gate'] = gate_tables(G)
        res['gate']['cases'] = dict(Counter(r.get('status') for r in G.values()))
    Wt = records('weigh')
    if Wt:
        res['weigh'] = weigh_tables(Wt)
        res['weigh']['cases'] = dict(Counter(r.get('status') for r in Wt.values()))
    (HERE / 'analysis.json').write_text(json.dumps(res, indent=1, sort_keys=True) + '\n')
    print(json.dumps(res, indent=1, sort_keys=True))


if __name__ == '__main__':
    main()
