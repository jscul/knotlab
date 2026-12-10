"""Referee R1: further reads of the stored out/f_*.json (own code): the share F4 explains at matched S-bits by order,
F4' run through the same rule, name ages, the grid medians and P0/P1."""
import json, glob, os
from math import log2
import numpy as np
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out')
RE = ('peeling 1', 'peeling 2', 'pair rule')
H = {}
for f in sorted(glob.glob(os.path.join(D, 'f_*.json'))):
    h = json.load(open(f)); H[f"{h['arm']}_{h['seed']}"] = h


def gamma(o, key, t='0.5'):
    a, f = o['matched'][t], o['grid']['1200']
    den = f['H']['4'] - a['H']['4']
    return None if den < 0.3 else (f[key]['E']['4'] - a[key]['E']['4']) / den


print('== share of H4 explained by F4 at matched t, law vs re-readings (median), and E4 itself')
for t in ('0.5', '0.75'):
    for arm in ('A', 'W'):
        wins = 0; n = 0; diffs = []; ediffs = []; pairw = 0; pn = 0
        for k, h in H.items():
            if h['arm'] != arm:
                continue
            O = h['orders']
            sh = lambda o: o['matched'][t]['F4']['E']['4'] / o['matched'][t]['H']['4']
            law = sh(O['law'])
            res = [sh(O[r]) for r in RE if O.get(r)]
            peel = [sh(O[r]) for r in ('peeling 1', 'peeling 2') if O.get(r)]
            m = float(np.median(res))
            n += 1; wins += law > m; diffs.append(law - m)
            ediffs.append(O['law']['matched'][t]['F4']['E']['4'] - float(np.median([O[r]['matched'][t]['F4']['E']['4'] for r in RE if O.get(r)])))
            if O.get('pair rule'):
                pn += 1; pairw += law > sh(O['pair rule'])
            if t == '0.5':
                print(' ', k, 'law', round(law, 3), 'peel', [round(x, 3) for x in peel], 'pair', round(sh(O['pair rule']), 3) if O.get('pair rule') else None)
        print(f't={t} arm {arm}: law share > median re-reading share on {wins} of {n}; share diff median {np.median(diffs):.3f} '
              f'range {min(diffs):.3f}..{max(diffs):.3f}; E4 diff median {np.median(ediffs):.3f} range {min(ediffs):.3f}..{max(ediffs):.3f}; '
              f'law > pair rule on {pairw} of {pn}')

print("== F4' through the frozen rule (i at 1/2 >= 3.0 and gamma >= 0.8)")
for arm in ('A', 'W'):
    nl = nr = nb = 0; cnt = 0
    for k, h in H.items():
        if h['arm'] != arm:
            continue
        O = h['orders']
        li = O['law']['matched']['0.5']["F4'"]['i']; lg = gamma(O['law'], "F4'")
        ri = float(np.median([O[r]['matched']['0.5']["F4'"]['i'] for r in RE if O.get(r)]))
        rgs = [gamma(O[r], "F4'") for r in RE if O.get(r)]
        rg = float(np.median([g for g in rgs if g is not None]))
        ly = li >= 3.0 and lg is not None and lg >= 0.8
        ry = ri >= 3.0 and rg >= 0.8
        nl += ly; nr += ry; nb += ly and ry; cnt += 1
        print(' ', k, "F4'", h['F']["F4'"], 'law i', round(li, 3), 'gamma', round(lg, 3) if lg is not None else None,
              '| re i', round(ri, 3), 'gamma', round(rg, 3), '|', ly, ry, '| F4 law', round(O['law']['matched']['0.5']['F4']['i'], 3), round(gamma(O['law'], 'F4'), 3))
    print(f"arm {arm}: F4' yes law {nl}, re-readings {nr}, both {nb} of {cnt}")

print('== names')
for arm in ('A', 'W'):
    f4 = [v for h in H.values() if h['arm'] == arm for v in h['F']['F4']]
    f4p = [v for h in H.values() if h['arm'] == arm for v in h['F']["F4'"]]
    print(arm, 'F4 range', min(f4), max(f4), "F4' range", min(f4p), max(f4p), "F4' >= 116:", sorted(v for v in f4p if v >= 116))
    for k, h in H.items():
        if h['arm'] == arm:
            top = h['top']
            print('  ', k, 'top exact i', [(d['name'], round(d['i'], 3)) for d in top[:9]], 'gap 4th-5th', round(top[3]['i'] - top[4]['i'], 4))

print('== grid medians (law A)')
for o in ('law', 're'):
    for N in ('150', '300', '600', '1200'):
        sb, ii = [], []
        for k, h in H.items():
            if h['arm'] != 'A':
                continue
            if o == 'law':
                g = h['orders']['law']['grid'][N]; sb.append(g['S_bits']); ii.append(g['F4']['i'])
            else:
                for r in RE:
                    if h['orders'].get(r):
                        g = h['orders'][r]['grid'][N]; sb.append(g['S_bits']); ii.append(g['F4']['i'] if g['F4']['i'] is not None else np.nan)
        print(o, N, 'S bits median', round(float(np.median(sb)), 3), 'i(F4) median', round(float(np.nanmedian(ii)), 3), 'n', len(sb))
p1 = []
for k, h in H.items():
    if h['arm'] != 'A':
        continue
    for r in RE:
        if h['orders'].get(r):
            g = h['orders'][r]['grid']['600']
            if g['words'] == 65536:
                p1.append(g['F4']['i'])
print('P1 values: n', len(p1), 'median', round(float(np.median(p1)), 3), 'range', round(min(p1), 3), round(max(p1), 3), '>=0.3:', sum(x >= 0.3 for x in p1))
