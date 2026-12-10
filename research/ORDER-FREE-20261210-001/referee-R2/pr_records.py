"""Referee R2: my own tallies of the study's records (runs/reread `ord:` and `big:`, runs/weigh `wt:`), read with
scripts/longrun.load_results (latest record per case). Prints JSON.
Run from the repository root:  .venv/bin/python -B .../referee-R2/pr_records.py OUT.json
"""
from collections import defaultdict
from pathlib import Path
from statistics import mean, median
import json
import os
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'scripts'))
from longrun import load_results  # noqa: E402

HERE = Path(__file__).resolve().parents[1]


def ok(run, prefix):
    p = HERE / 'runs' / run
    return {c: r['result'] for c, r in load_results(str(p)).items() if c.startswith(prefix) and r['status'] == 'ok'}


def orders():
    recs = ok('reread', 'ord:A_')
    out = {'stages': len(recs), 'stages_with_kind': sum(1 for v in recs.values() if v['kinds']),
           'kinds': sum(len(v['kinds']) for v in recs.values())}
    sp = defaultdict(list)
    pooled = defaultdict(lambda: [0, 0])
    per_stage = defaultdict(list)
    same = tot = 0
    law_ff_index = []
    re_ff_index = []
    failed = defaultdict(int)
    for c, v in recs.items():
        nk = len(v['kinds'])
        for o, r in v['orders'].items():
            t = o.rstrip('0123456789')
            if r is None:
                failed[t] += 1
                continue
            sp[t].append(r['spearman_rank_degree'])
            if nk:
                pooled[t][0] += r['kinds_on_first10']
                pooled[t][1] += nk
        if nk:
            for t in ('law', 'peel', 'pair'):
                rs = [r for o, r in v['orders'].items() if r and o.rstrip('0123456789') == t]
                per_stage[t].append(sum(r['kinds_on_first10'] for r in rs) / (nk * len(rs)))
            law = v['orders']['law']
            for i in range(nk):
                lk = tuple(law['forcing'][i]['knot'])
                law_ff_index.append(law['forcing'][i]['index'])
                for o, r in v['orders'].items():
                    if o == 'law' or r is None:
                        continue
                    tot += 1
                    same += tuple(r['forcing'][i]['knot']) == lk
                    re_ff_index.append(r['forcing'][i]['index'])
    out['spearman'] = {t: {'median': median(x), 'mean': mean(x), 'n': len(x)} for t, x in sp.items()}
    out['kinds_on_first10_pooled'] = {t: [a, b, a / b] for t, (a, b) in pooled.items()}
    out['kinds_on_first10_per_stage_median'] = {t: median(x) for t, x in per_stage.items()}
    out['kinds_on_first10_per_stage_mean'] = {t: mean(x) for t, x in per_stage.items()}
    big = sorted(((len(v['kinds']), c) for c, v in recs.items()), reverse=True)[:4]
    out['largest_kind_counts'] = big
    out['law_first_forcing_same_in_reorders'] = [same, tot]
    out['first_forcing_index_median'] = {'law': median(law_ff_index), 'reorders': median(re_ff_index)}
    out['orders_failed'] = dict(failed)
    return out


def big():
    recs = ok('reread', 'big:')
    out = {'histories': len(recs)}
    for o in ('law', 'peel0', 'pair0'):
        for s in ('law_100_115', 'order_100_115'):
            rows = []
            for v in recs.values():
                if v.get(o):
                    b = v[o]['sets'][s]['bits']
                    rows.append([b['150'], b['300'], b['600'], b['1200']])
            if rows:
                out[f'{o} {s}'] = {'n': len(rows),
                                   'gain_medians': [median(r[i + 1] - r[i] for r in rows) for i in range(3)],
                                   'first_gain_median': median(r[0] for r in rows),
                                   'zero_until_600': sum(1 for r in rows if max(r[:3]) < 1e-9),
                                   'bits_600_median': median(r[2] for r in rows),
                                   'bits_1200_median': median(r[3] for r in rows)}
    return out


def weigh():
    recs = ok('weigh', 'wt:')
    out = {'cases': sorted(recs), 'read_at_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
           'results_jsonl_bytes': os.path.getsize(HERE / 'runs/weigh/results.jsonl')}
    for law in ('A', 'W'):
        rr = {c: v for c, v in recs.items() if c.startswith(f'wt:{law}_')}
        if not rr:
            continue
        o = {'stages': len(rr)}
        o['W0 holding kind'] = sum(1 for v in rr.values() if v['W0']['kinds'])
        o['W0 kinds'] = [v['W0']['kinds'] for v in rr.values()]
        for w, reads in (('W1', ('5000', '10000')), ('W2', ('2000', '4000')), ('W3', ('10000',))):
            have = [v for v in rr.values() if w in v]
            if not have:
                continue
            for L in reads:
                o[f'{w}@{L} holding kind'] = sum(1 for v in have if v[w][L]['kinds'])
                o[f'{w}@{L} kinds'] = [v[w][L]['kinds'] for v in have]
                o[f'{w}@{L} first10 knots'] = [v[w][L]['degrees']['first10_knots'] for v in have]
                o[f'{w}@{L} 3m/n x 10'] = [round(30 * v[w][L]['degrees']['knots'] / 150, 1) for v in have]
                o[f'{w}@{L} redundant'] = [v[w][L]['redundant'] for v in have]
                o[f'{w}@{L} self-implying cores'] = sum(v[w][L]['self_implying_core'] for v in have)
                o[f'{w}@{L} other'] = [v[w][L]['other_candidates'] for v in have]
            if w == 'W2':
                keys = ('knots', 'top10_knots', 'max_knots', 'names_in_one_knot', 'first10_knots')
                o['W2 degree summary equals W0'] = sum(
                    1 for v in have for L in reads if all(v[w][L]['degrees'][k] == v['W0']['degrees'][k] for k in keys))
            o[f'{w} tally'] = [v[w]['tally'] for v in have]
        o['W0 first10 knots'] = [v['W0']['degrees']['first10_knots'] for v in rr.values()]
        if len(rr) > 3:
            from scipy.stats import spearmanr
            for w, L in (('W1', '10000'), ('W2', '4000'), ('W3', '10000')):
                have = [v for v in rr.values() if w in v]
                if len(have) > 3:
                    o[f'{w}@{L} start-late Spearman (first10 knots)'] = float(spearmanr(
                        [v['W0']['degrees']['first10_knots'] for v in have],
                        [v[w][L]['degrees']['first10_knots'] for v in have]).correlation)
                    o[f'{w}@{L} start-late Spearman (other candidates)'] = float(spearmanr(
                        [v['W0']['other_candidates'] for v in have],
                        [v[w][L]['other_candidates'] for v in have]).correlation)
            o['W1 first10 minus 3m/n x 10 at 10000 (median)'] = median(
                v['W1']['10000']['degrees']['first10_knots'] - 30 * v['W1']['10000']['degrees']['knots'] / 150
                for v in rr.values())
            o['W1 first10 minus 3m/n x 10 at 5000 (median)'] = median(
                v['W1']['5000']['degrees']['first10_knots'] - 30 * v['W1']['5000']['degrees']['knots'] / 150
                for v in rr.values())
            o['W0 first10 minus 3m/n x 10 (median)'] = median(
                v['W0']['degrees']['first10_knots'] - 30 * v['W0']['degrees']['knots'] / 150 for v in rr.values())
            o['W1 kinds by read (5000, 10000) agree on'] = sum(
                1 for v in rr.values() if bool(v['W1']['5000']['kinds']) == bool(v['W1']['10000']['kinds']))
            o['W2 kinds by read (2000, 4000) agree on'] = sum(
                1 for v in rr.values() if bool(v['W2']['2000']['kinds']) == bool(v['W2']['4000']['kinds']))
            for w, a, b in (('W1', '5000', '10000'), ('W2', '2000', '4000')):
                o[f'{w} other candidates median ({a}, {b})'] = [median(v[w][a]['other_candidates'] for v in rr.values()),
                                                              median(v[w][b]['other_candidates'] for v in rr.values())]
                o[f'{w} redundant median ({a}, {b})'] = [median(v[w][a]['redundant'] for v in rr.values()),
                                                       median(v[w][b]['redundant'] for v in rr.values())]
            o['W0 redundant median'] = median(v['W0']['redundant'] for v in rr.values())
        out[law] = o
    return out


if __name__ == '__main__':
    res = {'orders': orders(), 'big': big(), 'weigh': weigh()}
    Path(sys.argv[1]).write_text(json.dumps(res, indent=1) + '\n')
    print(json.dumps(res, indent=1))
