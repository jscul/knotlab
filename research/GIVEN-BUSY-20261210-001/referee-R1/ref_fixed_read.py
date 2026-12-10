"""Referee R1: read runs/f_*.json beside the study's orders (out/x_*.json) at matched i and at matched names."""
import json, statistics as st, sys
from pathlib import Path
D = Path(__file__).resolve().parents[1]
R1 = Path(__file__).resolve().parent


def at(pts, t, key):
    prev = None
    for p in pts:
        if p['i'] >= t:
            if prev is None:
                return None
            f = (t - prev['i']) / (p['i'] - prev['i'])
            return prev[key] + f * (p[key] - prev[key])
        prev = p
    return None


for key in sys.argv[1:]:
    f = json.loads((R1 / 'runs' / f'f_{key}.json').read_text())
    x = json.loads((D / 'out' / f'x_{key}.json').read_text())
    H = {int(m): v for m, v in x['H'].items()}
    ii = {int(k): v for k, v in f['i_single'].items()}
    kn = {int(k): v for k, v in f['knots'].items()}
    nf = [v for v in ii if ii[v] > 0.9]
    print(key, 'names', len(ii), 'nearly fixed (i>0.9)', len(nf), 'old', sum(v < 100 for v in nf), 'young', sum(v > 115 for v in nf),
          'median knots', st.median(kn[v] for v in nf), 'with <=20 knots', sum(kn[v] <= 20 for v in nf),
          '| all names median knots', st.median(kn.values()))
    # check single-name i against the stored scan
    sc = {s['name']: s['i'] for s in x['scan']}
    print('  max |i - stored i| over scanned names', max(abs(ii[v] - sc[v]) for v in sc))
    orders = {}
    for name, pts in f['orders'].items():
        orders['R1 ' + name] = [{'k': p['k'], 'i': p['i'], 'w': p['words_of_B'], 'e2': p['E']['2'] / H[2], 'e4': p['E']['4'] / H[4]} for p in pts]
    for name, o in x['orders'].items():
        orders[name] = [{'k': p['k'], 'i': p['i'], 'w': p['words_of_B'], 'e2': p['E']['2'] / H[2], 'e4': p['E']['4'] / H[4]} for p in o['points']]
    # cross-check: my busy old points against the study's
    mine, theirs = orders.get('R1 busy old', [])[:7], orders['busy old']  # my run repeats the 7th point after it (order cut at 7)
    print('  busy old cross-check, max |diff| in i, E2, E4:', max([max(abs(a['i'] - b['i']), abs(a['e2'] - b['e2']), abs(a['e4'] - b['e4'])) for a, b in zip(mine, theirs)] or [None]), len(mine))
    print('  %-16s' % 'order', ' '.join(f'E2@{t}' for t in (3, 4, 5, 6)), '| at 7 names: i, words, E2 | last: k, i, E2')
    for name, pts in orders.items():
        if name == 'R1 busy old':
            continue
        a7 = next((p for p in pts if p['k'] == 7), None)
        row = ['  -  ' if at(pts, t, 'e2') is None else f'{at(pts, t, "e2"):.3f}' for t in (3, 4, 5, 6)]
        print('  %-16s' % name, ' '.join(row), '|', (f"{a7['i']:.2f} {a7['w']:3d} {a7['e2']:.3f}" if a7 else '-'), '|', pts[-1]['k'], f"{pts[-1]['i']:.2f}", f"{pts[-1]['e2']:.3f}")
