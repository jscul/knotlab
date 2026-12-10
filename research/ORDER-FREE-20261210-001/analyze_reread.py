"""Tables for the re-order arm, the refusal split and the W1 scaffold test (runs/reread), and the weightings' mixing
checks (runs/weigh). Written after the freeze, beside analyze_of.py (frozen), which reads the gate and the weightings.
Run from the repository root:  .venv/bin/python -B research/ORDER-FREE-20261210-001/analyze_reread.py
Writes analysis_reread.json beside this file and prints it.
"""
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean, median
import gzip
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from longrun import load_results  # noqa: E402

STORED = ROOT / 'research/LATE-KINDS-20261209-001/histories'


def recs(run, prefix):
    p = HERE / 'runs' / run
    if not (p / 'results.jsonl').exists():
        return []
    return [(c, r['result']) for c, r in load_results(str(p)).items() if c.startswith(prefix) and r['status'] == 'ok']


def law_new_names(name):
    """For the law's order (the stored order, start first), the name each birth brings, or None."""
    h = json.loads(gzip.decompress((STORED / f'{name}.json.gz').read_bytes()))
    seen, out = set(), []
    for k in [tuple(k) for k in h['start']] + [tuple(k) for k in h['accepted']]:
        new = set(k) - seen
        out.append(sorted(new)); seen |= set(k)
    return out


def stage_knots(name, n=150):
    """Knots in the stage just before name n + 1 is born (the stage every order of the `ord:` case reads)."""
    h = json.loads(gzip.decompress((STORED / f'{name}.json.gz').read_bytes()))
    seen, m = set(), 0
    for k in [tuple(k) for k in h['start']] + [tuple(k) for k in h['accepted']]:
        if len(seen | set(k)) > n:
            break
        seen |= set(k); m += 1
    return m


def boot(vals, draws=4000, seed=20261210):
    import random as _r
    rng = _r.Random(seed)
    n = len(vals)
    ms = sorted(sum(vals[rng.randrange(n)] for _ in range(n)) / n for _ in range(draws))
    return [round(sum(vals) / n, 4), round(ms[int(0.025 * draws)], 4), round(ms[int(0.975 * draws)], 4)]


def per_stage(law='A'):
    """Part 6 per stage, each stage holding the kind counted once (the close advisor's read)."""
    rows = [(c, v) for c, v in recs('reread', f'ord:{law}_') if v['kinds']]
    first10 = {'law': [], 'peel': [], 'pair': []}
    inset = {'law': [], 'peel': [], 'pair': []}
    busiest, same = [], []
    for c, v in rows:
        name = c.split(':')[1]
        h = json.loads(gzip.decompress((STORED / f'{name}.json.gz').read_bytes()))
        m = stage_knots(name)
        K = ([tuple(k) for k in h['start']] + [tuple(k) for k in h['accepted']])[:m]
        deg = Counter(x for k in K for x in k)
        top = max(deg, key=lambda x: (deg[x], -x))
        nk = len(v['kinds'])
        busiest.append(sum(1 for kd in v['kinds'] if top in kd['set']) / nk)
        per = {'law': [], 'peel': [], 'pair': []}
        ins = {'law': [], 'peel': [], 'pair': []}
        for o, rec in v['orders'].items():
            if rec is None:
                continue
            t = o.rstrip('0123456789')
            per[t].append(rec['kinds_on_first10'] / nk)
            ins[t].append(sum(1 for kd, f in zip(v['kinds'], rec['forcing']) if set(f['knot']) & set(kd['set'])) / nk)
        for t in per:
            if per[t]:
                first10[t].append(mean(per[t])); inset[t].append(mean(ins[t]))
        lo = v['orders']['law']
        agree = []
        for i in range(nk):
            lk = tuple(lo['forcing'][i]['knot'])
            others = [tuple(r['forcing'][i]['knot']) for o, r in v['orders'].items() if o != 'law' and r]
            agree.append(sum(1 for k in others if k == lk) / len(others))
        same.append(mean(agree))
    return {'stages': len(rows),
            'kinds_on_first10_per_stage': {t: boot(x) for t, x in first10.items()},
            'kinds_holding_busiest_name_per_stage': boot(busiest),
            'first_forcing_write_holds_a_set_name_per_stage': {t: boot(x) for t, x in inset.items()},
            'reorders_agreeing_with_law_first_forcing_per_stage': boot(same)}


def order_arm():
    out = {}
    for law in ('A', 'W'):
        rows = [(c, v) for c, v in recs('reread', f'ord:{law}_')]
        if not rows:
            continue
        agg = defaultdict(lambda: {'sp': [], 'k1': 0, 'kn': 0, 'ft': [], 'stages_with_kinds': 0, 'none': 0,
                                   'fresh': 0, 'forcing': 0, 'frac': []})
        same = tot = 0
        distinct, law_fresh_inside, law_fresh_outside = [], 0, 0
        for c, v in rows:
            nk = len(v['kinds'])
            for o, rec in v['orders'].items():
                t = o.rstrip('0123456789')
                a = agg[t]
                if rec is None:
                    a['none'] += 1
                    continue
                a['sp'].append(rec['spearman_rank_degree']); a['ft'].append(rec['first10_in_top10'])
                if nk:
                    a['k1'] += rec['kinds_on_first10']; a['kn'] += nk; a['stages_with_kinds'] += 1
                for f in rec['forcing']:
                    a['forcing'] += 1; a['fresh'] += f['fresh']
            lo = v['orders']['law']
            if nk:
                news = law_new_names(c.split(':')[1])
                m = stage_knots(c.split(':')[1])
                for i, kd in enumerate(v['kinds']):
                    f = lo['forcing'][i]
                    if f['fresh']:
                        if set(news[f['index']]) <= set(kd['set']):
                            law_fresh_inside += 1
                        else:
                            law_fresh_outside += 1
                    ks = set()
                    for o, rec in v['orders'].items():
                        if rec is None:
                            continue
                        k = tuple(rec['forcing'][i]['knot']); ks.add(k)
                        agg[o.rstrip('0123456789')]['frac'].append(rec['forcing'][i]['index'] / m)
                        if o != 'law':
                            tot += 1; same += k == tuple(f['knot'])
                    distinct.append(len(ks))
        o = {'stages': len(rows), 'stages_holding_kind': sum(1 for c, v in rows if v['kinds']),
             'kinds': sum(len(v['kinds']) for c, v in rows)}
        for t, a in agg.items():
            o[t] = {'orders': len(a['sp']), 'orders_failed': a['none'],
                    'spearman_rank_knots_median': median(a['sp']), 'spearman_rank_knots_mean': mean(a['sp']),
                    'first10_in_top10_median': median(a['ft']),
                    'kinds_on_first10': a['k1'], 'kinds_read': a['kn'],
                    'share_kinds_on_first10': a['k1'] / a['kn'] if a['kn'] else None,
                    'first_forcing_fresh': a['fresh'], 'first_forcing_reads': a['forcing'],
                    'first_forcing_place_median': median(a['frac']) if a['frac'] else None}
        o['law_first_forcing_same_in_reorders'] = [same, tot]
        o['distinct_first_forcing_knots_per_kind_median'] = median(distinct) if distinct else None
        o['law_fresh_first_forcing_new_name_inside_set'] = law_fresh_inside
        o['law_fresh_first_forcing_new_name_outside_set'] = law_fresh_outside
        # O1: peel spearman >= 0.7 x law's, per stage
        o1 = 0
        for c, v in rows:
            lw = v['orders']['law']['spearman_rank_degree']
            ps = [r['spearman_rank_degree'] for k, r in v['orders'].items() if k.startswith('peel') and r]
            if ps and mean(ps) >= 0.7 * lw:
                o1 += 1
        o['O1_stages_peel_ge_0.7_law'] = o1
        out[f'orders_{law}'] = o
    return out


def big_arm():
    rows = recs('reread', 'big:')
    o = {'histories': len(rows)}
    for oname in ('law', 'peel0', 'pair0'):
        for sname in ('order_100_115', 'law_100_115'):
            g = []
            fewer = 0; n = 0
            for c, v in rows:
                r = v.get(oname)
                if not r:
                    continue
                b = r['sets'][sname]['bits']
                seq = [b['150'], b['300'], b['600'], b['1200']]
                gains = [seq[i + 1] - seq[i] for i in range(3)]
                g.append(gains)
                n += 1; fewer += gains[2] < gains[1] < gains[0]
            if g:
                o[f'{oname} {sname}'] = {'n': n, 'gains_median': [median(x[i] for x in g) for i in range(3)],
                                         
                                         'shrinks_every_doubling': fewer,
                                         'bits_median_by_size': [median(v[oname]['sets'][sname]['bits'][k] for c, v in rows
                                                                        if v.get(oname)) for k in ('150', '300', '600', '1200')]}
        sp = [v[oname]['spearman_rank_degree'] for c, v in rows if v.get(oname)]
        if sp:
            o[f'{oname} spearman_median'] = median(sp)
    return o


def ref_split():
    out = {}
    for law in ('A', 'W'):
        rows = [v for c, v in recs('reread', f'ref2:{law}_')]
        if not rows:
            continue
        tot, split, core = Counter(), Counter(), Counter()
        for v in rows:
            for k, n in v['tally'].items():
                tot[k.split('|')[2]] += n
            split.update(v.get('order_only_split', {}))
            core.update({int(k): n for k, n in v.get('core_sizes', {}).items()})
        n = sum(tot.values())
        out[f'refusals_{law}'] = {'histories': len(rows), 'refused': n, 'by_class': dict(tot),
                                  'order_only_split': dict(split), 'core_sizes': dict(sorted(core.items())),
                                  'avoidable_share_of_all': split['avoidable'] / n if n else None}
    return out


def free_arm():
    rows = [v for c, v in recs('reread', 'free:')]
    if not rows:
        return None
    return {'stages': len(rows), 'holding_kind': sum(1 for v in rows if v['kinds']),
            'other_candidates_median': median(v['other_candidates'] for v in rows),
            'still_pair_joined': sum(1 for v in rows if v['joined'])}


def mixing():
    rows = recs('weigh', 'wt:')
    if not rows:
        return None
    from scipy.stats import spearmanr
    out = {}
    for law in ('A', 'W'):
        rr = [(c, v) for c, v in rows if c.startswith(f'wt:{law}_')]
        if not rr:
            continue
        o = {'stages': len(rr)}
        for w, (e, l) in (('W1', ('5000', '10000')), ('W2', ('2000', '4000'))):
            early = [v[w][e] for c, v in rr]; late = [v[w][l] for c, v in rr]
            o[f'{w} kinds early/late'] = [sum(1 for s in early if s['kinds']), sum(1 for s in late if s['kinds'])]
            o[f'{w} other median early/late'] = [median(s['other_candidates'] for s in early),
                                                  median(s['other_candidates'] for s in late)]
            o[f'{w} first10 knots median early/late'] = [median(s['degrees']['first10_knots'] for s in early),
                                                          median(s['degrees']['first10_knots'] for s in late)]
            if len(rr) > 3:
                o[f'{w} start-late correlation (first10 knots)'] = float(spearmanr(
                    [v['W0']['degrees']['first10_knots'] for c, v in rr],
                    [v[w][l]['degrees']['first10_knots'] for c, v in rr]).correlation)
                o[f'{w} start-late correlation (other candidates)'] = float(spearmanr(
                    [v['W0']['other_candidates'] for c, v in rr],
                    [v[w][l]['other_candidates'] for c, v in rr]).correlation)
            o[f'{w} self-implying cores (must be 0)'] = sum(s['self_implying_core'] for s in late)
            o[f'{w} knots'] = median(s['degrees']['knots'] for s in late)
        if law == 'A':
            o['W3 holding kind'] = sum(1 for c, v in rr if v['W3']['10000']['kinds'])
        out[law] = o
    return out


def weightings():
    """Part 4 as run (deviation.md): W0, W1 (5,000 and 10,000 kept swaps), W2 (2,000 and 4,000), W3 (10,000)."""
    rows = recs('weigh', 'wt:')
    out = {}
    for law in ('A', 'W'):
        rr = [v for c, v in rows if c.startswith(f'wt:{law}_')]
        if not rr:
            continue
        o = {'stages': len(rr)}
        reads = {'W0': lambda v: v['W0'], 'W1': lambda v: v['W1']['10000'], 'W1_early': lambda v: v['W1']['5000'],
                 'W2': lambda v: v['W2']['4000'], 'W2_early': lambda v: v['W2']['2000']}
        if law == 'A':
            reads['W3'] = lambda v: v['W3']['10000']
        for w, get in reads.items():
            ss = [get(v) for v in rr]
            row = {'holding_kind': sum(1 for s in ss if s['kinds']), 'kind_sets': sum(s['kinds'] for s in ss),
                   'other_candidates_median': median(s['other_candidates'] for s in ss),
                   'redundant_median': median(s['redundant'] for s in ss),
                   'self_implying_core_total': sum(s['self_implying_core'] for s in ss),
                   'top10_knots_median': median(s['degrees']['top10_knots'] for s in ss),
                   'first10_knots_median': median(s['degrees']['first10_knots'] for s in ss),
                   'max_pair_knots_median': median(s['degrees']['max_pair_knots'] for s in ss),
                   'pairs_with_3plus_median': median(s['degrees']['pairs_with_3plus'] for s in ss),
                   'held_pairs_median': median(s['degrees']['held_pairs'] for s in ss),
                   'names_in_one_knot_median': median(s['degrees']['names_in_one_knot'] for s in ss)}
            tot = row['kind_sets']
            if tot:
                row['kind_sets_on_top10'] = sum(s['kinds_on_top10'] for s in ss) / tot
                row['kind_sets_on_first10'] = sum(s['kinds_on_first10'] for s in ss) / tot
            bits = [b for s in ss for b in s.get('sets', [])]
            if bits:
                row['bits_median'] = median(b['total'] for b in bits)
                row['bits_mean'] = mean(b['total'] for b in bits)
                for k in ('four', 'five', 'wider'):
                    row[f'bits_{k}_mean'] = mean(b.get(k, 0.0) for b in bits)
                arms = [b for b in bits if 'no_top10' in b]
                if arms:
                    row['no_top10_kept_median'] = median(b['no_top10'] / b['total'] for b in arms)
                    row['no_random10_kept_median'] = median(mean(b['no_random10']) / b['total'] for b in arms)
            o[w] = row
        out[law] = o
    return out


def main():
    res = {'per_stage_A': per_stage('A'), 'weightings': weightings(), 'orders': order_arm(), 'big': big_arm(), 'refusal_split': ref_split(), 'W1_without_pair_joined': free_arm(),
           'mixing': mixing()}
    (HERE / 'analysis_reread.json').write_text(json.dumps(res, indent=1, sort_keys=True) + '\n')
    print(json.dumps(res, indent=1, sort_keys=True))


if __name__ == '__main__':
    main()
