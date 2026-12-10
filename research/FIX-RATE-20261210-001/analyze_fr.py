"""Score the fixed-names rate study (instrument.md) from out/f_*.json.

Run from the repository root:
  .venv/bin/python -B research/FIX-RATE-20261210-001/analyze_fr.py
"""
from pathlib import Path
import json

import numpy as np

D = Path(__file__).resolve().parent
REREADS = ('peeling 1', 'peeling 2', 'pair rule')


def gamma(o):
    a, f = o['matched']['0.5'], o['grid']['1200']
    den = f['H']['4'] - a['H']['4']
    return None if den < 0.3 else (f['F4']['E']['4'] - a['F4']['E']['4']) / den


def verdict(o):
    if o is None:
        return None, None, False
    i = o['matched']['0.5']['F4']['i']
    g = gamma(o)
    return i, g, (i is not None and i >= 3.0 and g is not None and g >= 0.8)


def med(xs):
    xs = [x for x in xs if x is not None]
    return float(np.median(xs)) if xs else None


def rule(rows, n):
    big, small = (8, 4) if n == 12 else (round(8 * n / 12), round(4 * n / 12))
    n_law = sum(r['law_yes'] for r in rows)
    n_re = sum(r['reread_yes'] for r in rows)
    n_both = sum(r['law_yes'] and r['reread_yes'] for r in rows)
    if n_both >= big:
        v = "the stage's"
    elif n_law >= big and n_re <= small:
        v = "the order's"
    elif n_law <= small:
        v = 'no'
    else:
        v = 'mixed'
    return {'histories': n, 'law_yes': n_law, 'reread_yes': n_re, 'both_yes': n_both, 'verdict': v}


def main():
    hs = [json.loads(f.read_text()) for f in sorted((D / 'out').glob('f_*.json'))]
    rows = {}
    p0, p1 = [], []
    for h in hs:
        key = f"{h['arm']}_{h['seed']}"
        O = h['orders']
        li, lg, ly = verdict(O['law'])
        rv = [verdict(O.get(r)) for r in REREADS]
        ri, rg = med([x[0] for x in rv]), med([x[1] for x in rv])
        fin = O['law']['grid']['1200']
        row = {'law_i_half': li, 'law_gamma': lg, 'law_yes': ly, 'reread_i_half': ri, 'reread_gamma': rg,
               'reread_yes': ri is not None and ri >= 3.0 and rg is not None and rg >= 0.8,
               'rereads': {r: {'i_half': x[0], 'gamma': x[1], 'yes': x[2]} for r, x in zip(REREADS, rv)},
               'rho4_share': {t: (O['law']['matched'][t]['rho4'] / O['law']['matched'][t]['H']['4']
                                  if O['law']['matched'][t]['H']['4'] > 1e-9 else None) for t in ('0.5', '0.75')},
               'rho4_share_final': fin['rho4'] / fin['H']['4'] if fin['H']['4'] > 1e-9 else None,
               "F4'_share_final": fin["F4'"]['E']['4'] / fin['H']['4'] if fin['H']['4'] > 1e-9 else None,
               'F4_share_final': fin['F4']['E']['4'] / fin['H']['4'] if fin['H']['4'] > 1e-9 else None,
               'flip_disjoint_share': h['flip_pairs_disjoint_F4'] / h['flip_pairs'] if h['flip_pairs'] else None,
               'grid': {o: ({N: {'S_bits': g['S_bits'], 'H4': g['H']['4'], 'iF4': g['F4']['i'], 'E4F4': g['F4']['E']['4']}
                             for N, g in O[o]['grid'].items()} if O.get(o) else None) for o in ('law',) + REREADS},
               'matched_knots_share': {o: ({t: O[o]['matched'][t]['knots'] / O[o]['grid']['1200']['knots'] for t in ('0.5', '0.75')}
                                           if O.get(o) else None) for o in ('law',) + REREADS}}
        rows[key] = row
        if h['arm'] == 'A':
            for r in REREADS:
                if O.get(r):
                    g6 = O[r]['grid']['600']
                    p0.append(g6['H']['2'] <= 0.1)
                    if g6['words'] == 1 << 16 and g6['F4']['i'] is not None:
                        p1.append(g6['F4']['i'] >= 0.3)
    A = [r for k, r in rows.items() if k.startswith('A_')]
    W = [r for k, r in rows.items() if k.startswith('W_')]
    cnt = lambda rs, c: sum(1 for r in rs if c(r))
    pred = {
        'P0': {'share': float(np.mean(p0)) if p0 else None, 'n': len(p0)},
        'P1': {'share': float(np.mean(p1)) if p1 else None, 'n': len(p1)},
        'P2': {'histories': cnt(A, lambda r: r['law_i_half'] is not None and r['law_i_half'] >= 3.0)},
        'P3': {'histories': cnt(A, lambda r: r['law_gamma'] is not None and r['law_gamma'] >= 0.8)},
        'P4': {'histories': cnt(A, lambda r: all(v is not None and v <= 0.15 for v in list(r['rho4_share'].values()) + [r['rho4_share_final']]))},
        'P5': {'histories': cnt(A, lambda r: r['reread_i_half'] is not None and r['law_i_half'] is not None and r['reread_i_half'] >= r['law_i_half'] - 0.3)},
        'P6': {'histories': cnt(A, lambda r: r['reread_gamma'] is not None and r['reread_gamma'] >= 0.8)},
        'P7': {'histories': cnt(A, lambda r: r["F4'_share_final"] is not None and r["F4'_share_final"] >= 0.8)},
    }
    pred['P0']['held'] = pred['P0']['share'] is not None and pred['P0']['share'] >= 2 / 3
    pred['P1']['held'] = pred['P1']['share'] is not None and pred['P1']['share'] >= 2 / 3
    for k, need in (('P2', 9), ('P3', 9), ('P4', 8), ('P5', 8), ('P6', 8), ('P7', 8)):
        pred[k]['held'] = pred[k]['histories'] >= need
    fl = [r['flip_disjoint_share'] for r in rows.values() if r['flip_disjoint_share'] is not None]
    out = {'per_history': rows, 'predictions': pred, 'rule_law_A': rule(A, len(A)), 'rule_walk': rule(W, len(W)) if W else None,
           'flip_disjoint_median': float(np.median(fl)) if fl else None, 'flip_disjoint_range': [min(fl), max(fl)] if fl else None}
    (D / 'analysis.json').write_text(json.dumps(out, indent=1) + '\n')
    print(json.dumps({k: out[k] for k in ('predictions', 'rule_law_A', 'rule_walk', 'flip_disjoint_median', 'flip_disjoint_range')}, indent=1))


if __name__ == '__main__':
    main()
