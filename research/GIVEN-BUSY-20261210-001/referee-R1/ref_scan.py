"""Referee R1: re-reads the study's out/x_*.json with my own code (no import of analyze_gb.py).
Ranks are average ranks; partial Spearman by the textbook formula on rank correlations.
Run from the repository root: .venv/bin/python -B research/GIVEN-BUSY-20261210-001/referee-R1/ref_scan.py
"""
from pathlib import Path
import json
import statistics as st

import numpy as np

D = Path(__file__).resolve().parents[1]


def ranks(a):
    a = np.asarray(a, dtype=float)
    o = np.argsort(a, kind='mergesort')
    r = np.empty(len(a))
    i = 0
    while i < len(a):
        j = i
        while j + 1 < len(a) and a[o[j + 1]] == a[o[i]]:
            j += 1
        r[o[i:j + 1]] = (i + j) / 2 + 1
        i = j + 1
    return r


def pear(x, y):
    x = np.asarray(x, float) - np.mean(x); y = np.asarray(y, float) - np.mean(y)
    d = np.sqrt((x @ x) * (y @ y))
    return float(x @ y / d) if d > 0 else float('nan')


def sp(x, y):
    return pear(ranks(x), ranks(y))


def psp(y, x, z):
    rxy, ryz, rxz = sp(x, y), sp(y, z), sp(x, z)
    return (rxy - rxz * ryz) / np.sqrt((1 - rxz ** 2) * (1 - ryz ** 2))


def interp(points, target, key, m):
    """First crossing of i >= target, linear between points; None if never reached or the first point overshoots."""
    prev = None
    for p in points:
        if p['i'] >= target:
            if prev is None:
                return p[key][m] if abs(p['i'] - target) < 1e-9 else None
            f = (target - prev['i']) / (p['i'] - prev['i'])
            return prev[key][m] + f * (p[key][m] - prev[key][m])
        prev = p
    return None


def med(v):
    v = [x for x in v if x is not None]
    return round(st.median(v), 3) if v else None


def main():
    hs = {}
    for f in sorted((D / 'out').glob('x_*.json')):
        r = json.loads(f.read_text())
        hs[f.stem[2:]] = r
    rule = lambda k: {'A': 'law A', 'W': 'walk law', 'D': 'arm D', 'T': 'tree start'}[k[0]]
    out = {'per_history': {}}
    pooled = []
    for key, r in hs.items():
        H = {m: r['H'][m] for m in '2345'}
        sc = r['scan']
        for x in sc:
            x['share'] = {m: (x['E'][m] / H[m] if H[m] > 1e-9 else None) for m in '2345'}
            x['dshare'] = {m: (x['D'][m] / H[m] if H[m] > 1e-9 else None) for m in '2345'}
            x['hist'] = key
            # checks on the stored values
            for m in '2345':
                assert -1e-9 <= x['E'][m] <= H[m] + 1e-9, (key, x['name'], m)
        pooled += sc
        e4 = [x['E']['4'] for x in sc]; ii = [x['i'] for x in sc]; kk = [x['knots'] for x in sc]; age = [-x['name'] for x in sc]
        b = next(x for x in sc if x['busiest_old'])
        order_e4 = sorted(sc, key=lambda x: -x['E']['4'])
        rank_b = 1 + sum(1 for x in sc if x['E']['4'] > b['E']['4'] + 1e-12)
        hi = [x for x in sc if x['i'] > 0.9]
        eq = [x for x in sc if x['chosen'] in ('equal one-step', 'farther')]
        ph = {
            'rule': rule(key), 'H': {m: round(H[m], 3) for m in H}, 'n': len(sc),
            'E2_all_zero': all(x['E']['2'] < 1e-9 for x in sc),
            'busiest_old': {'name': b['name'], 'knots': b['knots'], 'i': round(b['i'], 3), 'E4_share': round(b['share']['4'], 3),
                            'D4_share': round(b['dshare']['4'], 3), 'rank_by_E4': rank_b},
            'top_by_E4': {'name': order_e4[0]['name'], 'knots': order_e4[0]['knots'], 'i': round(order_e4[0]['i'], 3)},
            'sp_E4_i': round(sp(e4, ii), 3), 'psp_knots_given_i': round(psp(e4, kk, ii), 3), 'psp_age_given_i': round(psp(e4, age, ii), 3),
            'sp_E4_D4': round(sp(e4, [x['D']['4'] for x in sc]), 3),
            # within the nearly fixed names (i > 0.9): does knots or age still order E4?
            'n_i_gt_0.9': len(hi),
            'sp_E4_knots_within_i_gt_0.9': round(sp([x['E']['4'] for x in hi], [x['knots'] for x in hi]), 3) if len(hi) > 4 else None,
            'sp_E4_age_within_i_gt_0.9': round(sp([x['E']['4'] for x in hi], [-x['name'] for x in hi]), 3) if len(hi) > 4 else None,
            'sp_E4_i_within_i_gt_0.9': round(sp([x['E']['4'] for x in hi], [x['i'] for x in hi]), 3) if len(hi) > 4 else None,
            # on the equal-weight names only (no top-by-knots selection)
            'psp_knots_given_i_equal_weight': round(psp([x['E']['4'] for x in eq], [x['knots'] for x in eq], [x['i'] for x in eq]), 3),
            'psp_age_given_i_equal_weight': round(psp([x['E']['4'] for x in eq], [-x['name'] for x in eq], [x['i'] for x in eq]), 3),
            # partial of E4 with i given knots (the reverse question)
            'psp_i_given_knots': round(psp(e4, ii, kk), 3),
            'orders': {},
        }
        for name, o in r['orders'].items():
            pts = o['points']
            for p in pts:
                p['share'] = {m: (p['E'][m] / H[m] if H[m] > 1e-9 else None) for m in '2345'}
            ph['orders'][name] = {
                'points': len(pts), 'words_last': pts[-1]['words_of_B'], 'i_last': round(pts[-1]['i'], 3),
                'E2_last': round(pts[-1]['share']['2'], 3), 'E4_last': round(pts[-1]['share']['4'], 3),
                'at7': ({'i': round(pts[6]['i'], 3), 'E2': round(pts[6]['share']['2'], 3), 'E4': round(pts[6]['share']['4'], 3),
                         'words': pts[6]['words_of_B']} if len(pts) >= 7 else None),
                'at_i': {t: {m: interp(pts, t, 'share', m) for m in ('2', '4')} for t in (0.5, 1.0, 2.0, 3.0, 4.0, 5.0)},
            }
            # words of B at the first point with i >= t (no interpolation)
            ph['orders'][name]['words_first_reaching'] = {t: next((p['words_of_B'] for p in pts if p['i'] >= t), None) for t in (3.0, 4.0, 5.0)}
        out['per_history'][key] = ph
    P = out['per_history']
    # summary of the scan claims
    S = {}
    S['bo_E4_share_range'] = (min(p['busiest_old']['E4_share'] for p in P.values()), max(p['busiest_old']['E4_share'] for p in P.values()))
    S['bo_E4_share_median'] = med([p['busiest_old']['E4_share'] for p in P.values()])
    S['bo_E4_share_ge_0.30'] = sum(p['busiest_old']['E4_share'] >= 0.30 for p in P.values())
    S['bo_i_range'] = (min(p['busiest_old']['i'] for p in P.values()), max(p['busiest_old']['i'] for p in P.values()))
    S['E2_zero_every_history'] = all(p['E2_all_zero'] for p in P.values())
    for k in ('sp_E4_i', 'psp_knots_given_i', 'psp_age_given_i', 'sp_E4_D4', 'psp_knots_given_i_equal_weight', 'psp_age_given_i_equal_weight',
              'sp_E4_knots_within_i_gt_0.9', 'sp_E4_age_within_i_gt_0.9', 'sp_E4_i_within_i_gt_0.9', 'psp_i_given_knots'):
        v = [p[k] for p in P.values() if p[k] is not None and not np.isnan(p[k])]
        S[k] = {'min': min(v), 'median': med(v), 'max': max(v), 'ge_0.3': sum(x >= 0.3 for x in v), 'lt_0.15': sum(x < 0.15 for x in v), 'n': len(v)}
    S['both_partials_lt_0.15'] = sum(p['psp_knots_given_i'] < 0.15 and p['psp_age_given_i'] < 0.15 for p in P.values())
    S['bo_rank'] = sorted(p['busiest_old']['rank_by_E4'] for p in P.values())
    S['top_by_E4'] = [(k, p['top_by_E4']['name'], p['top_by_E4']['knots']) for k, p in P.items()]
    hi = [x for x in pooled if x['i'] > 0.9]
    lo = [x for x in pooled if x['i'] <= 0.9]
    S['nearly_fixed'] = {'n': len(hi), 'median_E4_share': med([x['share']['4'] for x in hi]), 'others_n': len(lo),
                         'others_median_E4_share': med([x['share']['4'] for x in lo]),
                         'old_frac': round(sum(x['name'] < 100 for x in hi) / len(hi), 3), 'median_knots': med([x['knots'] for x in hi]),
                         'top_one_step': sum(x['chosen'] == 'top one-step' for x in hi)}
    # how the nearly fixed names fall by how names were chosen
    S['i_gt_0.9_by_choice'] = {c: (sum(1 for x in pooled if x['chosen'] == c and x['i'] > 0.9), sum(1 for x in pooled if x['chosen'] == c))
                               for c in ('top one-step', 'equal one-step', 'farther', 'busiest old')}
    S['young_nearly_fixed'] = [(x['hist'], x['name'], x['knots'], round(x['i'], 3), round(x['share']['4'], 3)) for x in hi if x['name'] > 115]
    S['young_nearly_fixed_median_E4_share'] = med([x['share']['4'] for x in hi if x['name'] > 115])
    S['old_nearly_fixed_median_E4_share'] = med([x['share']['4'] for x in hi if x['name'] < 100])
    S['low_knot_nearly_fixed_median_E4_share'] = med([x['share']['4'] for x in hi if x['knots'] <= 20])
    S['low_knot_nearly_fixed_n'] = sum(1 for x in hi if x['knots'] <= 20)
    S['high_knot_nearly_fixed_median_E4_share'] = med([x['share']['4'] for x in hi if x['knots'] >= 50])
    # counterexamples: nearly fixed and explaining little
    S['nearly_fixed_low_E4'] = sorted([(x['hist'], x['name'], x['knots'], round(x['i'], 3), round(x['share']['4'], 3)) for x in hi if x['share']['4'] < 0.1],
                                      key=lambda t: t[4])[:12]
    S['nearly_fixed_low_E4_count'] = sum(1 for x in hi if x['share']['4'] < 0.1)
    S['i_lt_0.5_high_E4'] = sorted([(x['hist'], x['name'], x['knots'], round(x['i'], 3), round(x['share']['4'], 3)) for x in lo if x['i'] < 0.5 and x['share']['4'] > 0.1],
                                   key=lambda t: -t[4])[:8]
    # pooled medians of E4 share in bins of i
    bins = [(0, 0.1), (0.1, 0.3), (0.3, 0.5), (0.5, 0.7), (0.7, 0.9), (0.9, 0.97), (0.97, 1.01)]
    S['E4_share_by_i_bin'] = {f'{a}-{b}': (sum(1 for x in pooled if a <= x['i'] < b), med([x['share']['4'] for x in pooled if a <= x['i'] < b])) for a, b in bins}
    # deletion table by rule
    S['deletion_by_rule'] = {}
    for rl in ('law A', 'arm D', 'tree start', 'walk law'):
        ps = [p for p in P.values() if p['rule'] == rl]
        S['deletion_by_rule'][rl] = {'D4_share_median': med([p['busiest_old']['D4_share'] for p in ps]),
                                     'E4_share_median': med([p['busiest_old']['E4_share'] for p in ps]),
                                     'pairs': [(p['busiest_old']['D4_share'], p['busiest_old']['E4_share']) for p in ps]}
    # orders
    O = {}
    names = ('busy old', 'quiet old', 'busy young', 'near young', 'random')
    O['points'] = {o: sorted(P[k]['orders'][o]['points'] for k in P) for o in names}
    O['last'] = {o: {'E2_median': med([P[k]['orders'][o]['E2_last'] for k in P]), 'E2_range': (min(P[k]['orders'][o]['E2_last'] for k in P), max(P[k]['orders'][o]['E2_last'] for k in P)),
                     'i_median': med([P[k]['orders'][o]['i_last'] for k in P]), 'E4_median': med([P[k]['orders'][o]['E4_last'] for k in P])} for o in names}
    O['at7'] = {o: {'E2_median': med([(P[k]['orders'][o]['at7'] or {}).get('E2') for k in P]),
                    'E4_median': med([(P[k]['orders'][o]['at7'] or {}).get('E4') for k in P]),
                    'i_median': med([(P[k]['orders'][o]['at7'] or {}).get('i') for k in P]),
                    'words_median': med([(P[k]['orders'][o]['at7'] or {}).get('words') for k in P])} for o in names}
    O['at_i'] = {}
    for t in (0.5, 1.0, 2.0, 3.0, 4.0, 5.0):
        O['at_i'][t] = {}
        for o in names:
            for m in ('2', '4'):
                v = [P[k]['orders'][o]['at_i'][t][m] for k in P]
                O['at_i'][t][f'{o} E{m}'] = (sum(x is not None for x in v), med(v))
        # paired: busy old minus each other order, on histories where both reach t
        for o in names[1:]:
            for m in ('2', '4'):
                d = [P[k]['orders']['busy old']['at_i'][t][m] - P[k]['orders'][o]['at_i'][t][m] for k in P
                     if P[k]['orders']['busy old']['at_i'][t][m] is not None and P[k]['orders'][o]['at_i'][t][m] is not None]
                O['at_i'][t][f'paired busy old - {o} E{m}'] = (len(d), med(d), sum(x > 0 for x in d))
    O['words_first_reaching'] = {o: {t: med([P[k]['orders'][o]['words_first_reaching'][t] for k in P]) for t in (3.0, 4.0, 5.0)} for o in names}
    # paired at 7 names
    for o in names[1:]:
        d = [P[k]['orders']['busy old']['at7']['E2'] - P[k]['orders'][o]['at7']['E2'] for k in P if P[k]['orders'][o]['at7'] and P[k]['orders']['busy old']['at7']]
        di = [P[k]['orders']['busy old']['at7']['i'] - P[k]['orders'][o]['at7']['i'] for k in P if P[k]['orders'][o]['at7'] and P[k]['orders']['busy old']['at7']]
        O[f'at7 paired busy old - {o}'] = {'E2': (len(d), med(d), sum(x > 0 for x in d)), 'i': (len(di), med(di), sum(x > 0 for x in di))}
    out['summary'] = S
    out['orders'] = O
    (Path(__file__).resolve().parent / 'runs' / 'scan_reread.json').write_text(json.dumps(out, indent=1, default=str) + '\n')
    print(json.dumps({'summary': S, 'orders': O}, indent=1, default=str))


if __name__ == '__main__':
    main()
