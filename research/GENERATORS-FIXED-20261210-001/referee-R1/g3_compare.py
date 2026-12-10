"""Compare own G3 records with the authors' mk_* and pasch_* records; summarise for the predictions."""
import json, glob, sys, os
import numpy as np
GF = '/home/jscul/p-vs-np-contact-first/research/GENERATORS-FIXED-20261210-001/'
def load(p): return [json.loads(l) for l in open(p)] if os.path.exists(p) else []
summary = {}
for n in (21, 27):
    mine = []; mk = []; pa = []
    for s in (4, 5, 6, 7, 8):
        mine += load(f'g3_{n}_{s}.jsonl')
        mk += [dict(r, file=s) for r in load(GF + ('pilot' if n == 21 else 'runs') + f'/mk_{n}_{s}.jsonl')]
        pa += [dict(r, file=s) for r in load(GF + f'runs/pasch_{n}_{s}.jsonl')]
    # align: mine has member index and file implicit by order of loading; rebuild keys
    keyed = {}
    for s in (4, 5, 6, 7, 8):
        for r in load(f'g3_{n}_{s}.jsonl'): keyed[(s, r['member'])] = r
    mk_agree = mk_dis = 0; dis = []
    for r in mk:
        m = keyed.get((r['file'], r['member']))
        if not m: continue
        same = (m['states'] == r['states'] and m['structural'] == r['structural'] and m['order_only'] == r['order_only']
                and m['made_hist'] == r['made_hist'] and m['three_part'] == r['three_part'])
        if 'order_only_crossing' in r:
            same = same and m.get('order_only_crossing') == r['order_only_crossing'] and m.get('structural_crossing') == r['structural_crossing']
        mk_agree += same; mk_dis += (not same)
        if not same and len(dis) < 5: dis.append({'file': r['file'], 'member': r['member'], 'theirs': {k: r[k] for k in ('states','structural','order_only','made_max')}, 'mine': {k: m[k] for k in ('states','structural','order_only','made_max')}})
    pa_agree = pa_dis = 0; pdis = []
    for r in pa:
        m = keyed.get((r['file'], r['member']))
        if not m: continue
        same = (abs(m['cross_implied_mean'] - r['implied_mean']) < 1e-9 and m['cross_implied_max'] == r['implied_max']
                and ((m['pasch_share'] is None and r['pasch_share_of_implied'] is None) or abs(m['pasch_share'] - r['pasch_share_of_implied']) < 1e-9)
                and abs(m['near_halves_mean'] - r['near_halves_mean']) < 1e-9 and abs(m['near_halves_random_authors_seed'][0] - r['near_halves_random_mean']) < 1e-9)
        pa_agree += same; pa_dis += (not same)
        if not same and len(pdis) < 5: pdis.append({'file': r['file'], 'member': r['member']})
    tp = [r for r in mine if r['three_part']]; ntp = [r for r in mine if not r['three_part']]
    allsizes = lambda rs: [int(k) for r in rs for k, v in r['made_hist'].items() for _ in range(v)]
    unw_tot = lambda rs: sum(r['structural'] + r['order_only'] for r in rs)
    S = {'draws_read': len(mine), 'three_part': len(tp), 'mk_records': len(mk), 'mk_agree': mk_agree, 'mk_disagree': mk_dis, 'mk_disagreements': dis,
         'pasch_records': len(pa), 'pasch_agree': pa_agree, 'pasch_disagree': pa_dis, 'pasch_disagreements': pdis,
         'faithful_all': all(r['faithful'] for r in mine),
         'structural_crossing_total_on_three_part': sum(r.get('structural_crossing', 0) for r in tp),
         'order_only_share_three_part': sum(r['order_only'] for r in tp) / max(1, unw_tot(tp)),
         'order_only_share_other': sum(r['order_only'] for r in ntp) / max(1, unw_tot(ntp)),
         'mean_made_per_order_only_three_part': float(np.mean(allsizes(tp))) if tp else None,
         'mean_made_per_order_only_other': float(np.mean(allsizes(ntp))) if ntp else None,
         'median_over_draws_mean_made_zeros_incl_unwritten': float(np.median([r['made_mean_over_unwritten_zeros_incl'] for r in mine])) if mine else None,
         'median_over_draws_mean_made_over_order_only': float(np.median([r['made_mean_over_order_only'] for r in mine if r['made_mean_over_order_only'] is not None])) if mine else None,
         'made_max_overall': max(r['made_max'] for r in mine if r['made_max'] is not None) if mine else None,
         'diameters': {str(d): sum(1 for r in mine if r['diameter'] == d) for d in sorted({r['diameter'] for r in mine}, key=lambda x: -1 if x is None else x)}}
    if tp:
        S['max_cross_implied_over_unwritten_crossing'] = max(r['cross_implied_max'] / r['order_only_crossing'] for r in tp)
        S['pasch_share_pooled'] = sum(r['pasch_hit'] for r in tp) / sum(r['implied_total'] for r in tp)
        S['pasch_share_per_draw_range'] = [min(r['pasch_share'] for r in tp if r['pasch_share'] is not None), max(r['pasch_share'] for r in tp if r['pasch_share'] is not None)]
        S['near_halves_draw_mean'] = float(np.mean([r['near_halves_mean'] for r in tp]))
        S['near_halves_random_mean_authors_seed'] = float(np.mean([r['near_halves_random_authors_seed'][0] for r in tp]))
        S['near_halves_random_mean_own_seed'] = float(np.mean([r['near_halves_random_own_seed'][0] for r in tp]))
        S['ratio_draw_to_random_mean'] = S['near_halves_draw_mean'] / S['near_halves_random_mean_own_seed']
        S['draws_below_random_mean_authors'] = sum(r['near_halves_mean'] < r['near_halves_random_authors_seed'][0] for r in tp)
        S['draws_below_random_mean_own'] = sum(r['near_halves_mean'] < r['near_halves_random_own_seed'][0] for r in tp)
        S['draws_at_most_half_random'] = sum(r['near_halves_mean'] <= 0.5 * r['near_halves_random_own_seed'][0] for r in tp)
    summary[n] = S
json.dump(summary, open('g3_summary.json', 'w'), indent=1)
print(json.dumps(summary, indent=1))
