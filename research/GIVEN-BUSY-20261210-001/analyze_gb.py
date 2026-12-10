"""Score the given-busy-names study (instrument.md) from out/*.json.

Run from the repository root:
  .venv/bin/python -B research/GIVEN-BUSY-20261210-001/analyze_gb.py
"""
from pathlib import Path
import json

import numpy as np
from scipy.stats import rankdata, spearmanr

D = Path(__file__).resolve().parent
MS = ('2', '3', '4', '5')


def share(E, H, m):
    return E[m] / H[m] if H[m] > 1e-9 else None


def partial(y, x, z):
    """Partial Spearman of y with x given z: correlation of the rank residuals after a linear fit on z's ranks."""
    ry, rx, rz = rankdata(y), rankdata(x), rankdata(z)
    A = np.c_[np.ones_like(rz), rz]
    res = lambda v: v - A @ np.linalg.lstsq(A, v, rcond=None)[0]
    a, b = res(ry), res(rx)
    return float(a @ b / np.sqrt((a @ a) * (b @ b))) if (a @ a) > 0 and (b @ b) > 0 else 0.0


def at_i(points, target, m):
    """E_m share along an order at support information `target` (linear between points; first crossing), else None."""
    xs = [p['i'] for p in points]
    ys = [p['E_share'][m] for p in points]
    if not xs or None in ys:
        return None
    if xs[0] >= target:
        return ys[0] if abs(xs[0] - target) < 1e-9 else None
    for a in range(1, len(xs)):
        if xs[a - 1] < target <= xs[a]:
            return ys[a - 1] + (ys[a] - ys[a - 1]) * (target - xs[a - 1]) / (xs[a] - xs[a - 1])
    return None


def main():
    hs = []
    for f in sorted((D / 'out').glob('x_*.json')):
        r = json.loads(f.read_text())
        H = r['H']
        for x in r['scan']:
            x['E_share'] = {m: share(x['E'], H, m) for m in MS}
            x['D_share'] = {m: (x['D'][m] / H[m] if H[m] > 1e-9 else None) for m in MS}
        for o in r['orders'].values():
            for p in o['points']:
                p['E_share'] = {m: share(p['E'], H, m) for m in MS}
        hs.append(r)
    n = len(hs)
    out = {'histories': [f"{r['arm']}_{r['seed']}" for r in hs], 'n': n, 'per_history': {}}
    p1_seen0, p1_two = [], []
    p3 = []
    for r in hs:
        key = f"{r['arm']}_{r['seed']}"
        sc = r['scan']
        e4 = [x['E']['4'] for x in sc]
        ii = [x['i'] for x in sc]
        kk = [x['knots'] for x in sc]
        age = [-x['name'] for x in sc]
        b = next(x for x in sc if x['busiest_old'])
        for x in sc:
            p1_seen0.append(x['seen_by_pairs_mean'] < 1e-9)
            if x['seen_by_pairs_mean'] > 1e-9:
                p1_two.append(x['knots_with_two_of_S'] > 0)
            if x['knots'] <= 10 and x['E_share']['4'] is not None:
                p3.append(x['E_share']['4'] <= 0.20)
        ph = {'H': r['H'], 'scanned': len(sc), 'seconds': r['seconds'],
              'busiest_old': {'name': b['name'], 'knots': b['knots'], 'i': b['i'], 'E_share': b['E_share'], 'D_share': b['D_share']},
              'spearman_E4_i': float(spearmanr(e4, ii)[0]),
              'partial_E4_knots_given_i': partial(e4, kk, ii),
              'partial_E4_age_given_i': partial(e4, age, ii),
              'spearman_E4_D4': float(spearmanr(e4, [x['D']['4'] for x in sc])[0]),
              'by_choice': {c: {'names': sum(1 for x in sc if x['chosen'] == c),
                                'median_E4_share': float(np.median([x['E_share']['4'] for x in sc if x['chosen'] == c and x['E_share']['4'] is not None] or [np.nan]))}
                            for c in ('top one-step', 'equal one-step', 'farther', 'busiest old')},
              'orders': {}}
        for name, o in r['orders'].items():
            pts = o['points']
            ph['orders'][name] = {
                'points': len(pts),
                'E2_share_at_1_and_2': [p['E_share']['2'] for p in pts[:2]],
                'last': {'k': pts[-1]['k'], 'i': pts[-1]['i'], 'E_share': pts[-1]['E_share']} if pts else None,
                'at_i': {str(t): {m: at_i(pts, t, m) for m in ('2', '4')} for t in (0.5, 1.0, 2.0)}}
        out['per_history'][key] = ph
    P = out['per_history'].values()
    count = lambda c: sum(1 for ph in P if c(ph))
    bo4 = lambda ph: ph['busiest_old']['E_share']['4']
    pred = {}
    pred['1'] = {'seen_0_share': float(np.mean(p1_seen0)), 'with_seen_all_hold_two_of_S': all(p1_two),
                 'held': float(np.mean(p1_seen0)) >= 0.85 and all(p1_two)}
    pred['2'] = {'in_0.25_0.85': count(lambda ph: bo4(ph) is not None and 0.25 <= bo4(ph) <= 0.85),
                 'at_least_0.30': count(lambda ph: bo4(ph) is not None and bo4(ph) >= 0.30)}
    pred['2']['held'] = pred['2']['in_0.25_0.85'] >= 12 and pred['2']['at_least_0.30'] >= 11
    pred['3'] = {'share_at_most_0.20': float(np.mean(p3)) if p3 else None, 'names': len(p3)}
    pred['3']['held'] = bool(p3) and pred['3']['share_at_most_0.20'] >= 0.75
    pred['4'] = {'histories': count(lambda ph: ph['spearman_E4_i'] >= 0.5)}
    pred['4']['held'] = pred['4']['histories'] >= 11
    pred['5'] = {'histories': count(lambda ph: ph['partial_E4_knots_given_i'] >= 0.3)}
    pred['5']['held'] = pred['5']['histories'] >= 10
    small = lambda ph: all(v is not None and v < 0.05 for o in ph['orders'].values() for v in o['E2_share_at_1_and_2'])
    pred['6'] = {'histories': count(small)}
    pred['6']['held'] = pred['6']['histories'] >= 13
    last = lambda ph, o: (ph['orders'][o]['last'] or {}).get('E_share', {}).get('2')
    lb = [last(ph, 'busy old') for ph in P if last(ph, 'busy old') is not None]
    lr = [last(ph, 'random') for ph in P if last(ph, 'random') is not None]
    pred['7'] = {'busy_old_median': float(np.median(lb)) if lb else None, 'random_median': float(np.median(lr)) if lr else None}
    pred['7']['held_busy_old'] = bool(lb) and pred['7']['busy_old_median'] >= 0.6
    pred['7']['held_random'] = bool(lr) and pred['7']['random_median'] < 0.15

    def gap(ph):
        a = ph['orders']['busy old']['at_i']['1.0']['4']
        b = ph['orders']['near young']['at_i']['1.0']['4']
        return None if a is None or b is None else a - b
    pred['8'] = {'histories': count(lambda ph: gap(ph) is not None and gap(ph) >= 0.15),
                 'readable': count(lambda ph: gap(ph) is not None)}
    pred['8']['held'] = pred['8']['histories'] >= 9
    out['predictions'] = pred
    cont = pred['5']['held'] and pred['2']['at_least_0.30'] >= 11
    stop = count(lambda ph: ph['partial_E4_knots_given_i'] < 0.15 and ph['partial_E4_age_given_i'] < 0.15) >= 10
    out['stop_rule'] = 'continue' if cont else ('stop' if stop else 'mixed')
    (D / 'analysis.json').write_text(json.dumps(out, indent=1) + '\n')
    print(json.dumps({'predictions': pred, 'stop_rule': out['stop_rule']}, indent=1))


if __name__ == '__main__':
    main()
