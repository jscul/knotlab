"""Referee R1: summarise lowt_*.json (t = 1/8, 1/4, referee's reads) beside the stored t = 1/2, 3/4."""
import glob, json, os
from math import log2
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
RE = ('peeling 1', 'peeling 2', 'pair rule')
rows = {}
for f in sorted(glob.glob(os.path.join(HERE, 'lowt_*.json'))):
    L = json.load(open(f)); k = L['key']
    S = json.load(open(os.path.join(HERE, '..', 'out', f'f_{k}.json')))
    regen_ok = all(abs(L['orders'][o]['stored_half_length_regenerated_bits'] - L['orders'][o]['stored_half_bits']) < 1e-9
                   for o in L['orders'] if L['orders'][o] is not None and 'stored_half_bits' in L['orders'][o])
    r = {'regen_ok': regen_ok}
    for t in ('0.125', '0.25', '0.5', '0.75'):
        def get(o):
            if t in ('0.125', '0.25'):
                x = L['orders'].get(o)
                if x is None:
                    return None
                x = x[t]; return x['i'], x['E']['4'] / x['H']['4'] if x['H']['4'] > 1e-9 else float('nan'), x['S_bits'], x['knots_share']
            x = S['orders'].get(o)
            if x is None:
                return None
            x = x['matched'][t]; return x['F4']['i'], x['F4']['E']['4'] / x['H']['4'], x['S_bits'], x['knots'] / S['orders']['law']['grid']['1200']['knots']
        law = get('law'); res = [get(o) for o in RE if get(o) is not None]
        r[t] = {'law_i': law[0], 'law_share': law[1], 're_i': [x[0] for x in res], 're_share': [x[1] for x in res],
                'law_knots': law[3], 're_knots': [x[3] for x in res]}
    rows[k] = r
print('regenerated orders reproduce the stored t=1/2 lengths\' S-bits on', sum(r['regen_ok'] for r in rows.values()), 'of', len(rows))
for t in ('0.125', '0.25', '0.5', '0.75'):
    for arm in ('A', 'W'):
        di, ds, wins_i, wins_s, n, spread = [], [], 0, 0, 0, []
        for k, r in rows.items():
            if not k.startswith(arm):
                continue
            x = r[t]
            mi = float(np.median(x['re_i'])); ms = float(np.nanmedian(x['re_share']))
            di.append(x['law_i'] - mi); ds.append(x['law_share'] - ms); n += 1
            wins_i += x['law_i'] > mi; wins_s += x['law_share'] > ms
            spread.append(max(x['re_i'] + [x['law_i']]) - min(x['re_i'] + [x['law_i']]))
        if n:
            print(f"t={t} arm {arm} n={n}: law i - median re i: median {np.median(di):+.3f} range {min(di):+.3f}..{max(di):+.3f} (law higher on {wins_i}); "
                  f"max-min of i over all orders: median {np.median(spread):.3f} max {max(spread):.3f}; "
                  f"law share - median re share: median {np.median(ds):+.3f} range {min(ds):+.3f}..{max(ds):+.3f} (law higher on {wins_s})")
print()
for k, r in rows.items():
    print(k, ' | '.join(f"t={t}: law i {r[t]['law_i']:.2f} re {[round(v, 2) for v in r[t]['re_i']]} share law {r[t]['law_share']:.2f} re {[round(v, 2) for v in r[t]['re_share']]} knots law {r[t]['law_knots']:.2f} re {[round(v, 2) for v in r[t]['re_knots']]}"
                         for t in ('0.125', '0.25', '0.5')))
