"""Medians and ranges per arm of the protected-set counts (counts/*.json), and the contract's predictions.

lawA_c0.3 is a density control added after the registered arms were read (law A at 3/10 writes about as many knots
per name as the walk law at 1/2); it enters no prediction.
Run from the repository root: .venv/bin/python -B research/PROTECTED-SETS-20261208-001/analyze.py
"""
from pathlib import Path
from statistics import median
import json

HERE = Path(__file__).resolve().parent
ARMS = ['walk_c0.5_s0.5', 'walk_c0.5_s0.2', 'lawA_c0.5', 'walk_c0.9_s0.5', 'lawA_c0.9', 'lawA_c0.3']
KEYS = ['knots', 'old_writes', 'sets', 'largest', 'size_1', 'size_2-3', 'size_4-7', 'size_8+', 'size_4-7_old2',
        'size_8+_old2']


def main():
    out = {}
    for arm in ARMS:
        rows = json.loads((HERE / 'counts' / f'{arm}.json').read_text())
        out[arm] = {'histories': len(rows)}
        for W in (250, 500):
            vals = [r[f'W{W}'] for r in rows if r[f'W{W}']]
            out[arm][f'W{W}'] = {k: {'median': median(v[k] for v in vals), 'min': min(v[k] for v in vals),
                                     'max': max(v[k] for v in vals)} for k in KEYS}
            out[arm][f'W{W}']['histories_with_8+_old2'] = sum(1 for v in vals if v['size_8+_old2'] > 0)
            out[arm][f'W{W}']['largest_each'] = [v['largest'] for v in vals]
    m = lambda arm, k, W=500: out[arm][f'W{W}'][k]['median']
    p1 = m('walk_c0.5_s0.5', 'size_8+_old2') >= 3 and out['lawA_c0.5']['W500']['histories_with_8+_old2'] <= 4
    p2 = m('walk_c0.5_s0.5', 'largest') >= 2 * m('lawA_c0.5', 'largest')
    p3 = m('walk_c0.9_s0.5', 'largest') <= 4 and m('lawA_c0.9', 'largest') <= 4
    lo, hi = sorted((m('lawA_c0.5', 'largest'), m('walk_c0.5_s0.5', 'largest')))
    p4 = lo <= m('walk_c0.5_s0.2', 'largest') <= hi
    rule = m('walk_c0.5_s0.5', 'largest') > m('lawA_c0.5', 'largest') and m('walk_c0.5_s0.2', 'largest') > m('lawA_c0.5', 'largest')
    out['predictions'] = {'P1': p1, 'P2': p2, 'P3': p3, 'P4': p4, 'claim_rule_both_walks_larger_than_lawA': rule}
    (HERE / 'analysis.json').write_text(json.dumps(out, indent=1) + '\n')
    for arm in ARMS:
        for W in (250, 500):
            s = out[arm][f'W{W}']
            print(arm, W, {k: s[k]['median'] for k in ('knots', 'sets', 'largest', 'size_4-7', 'size_8+', 'size_8+_old2')},
                  'with8+old2:', s['histories_with_8+_old2'], 'largest:', sorted(s['largest_each']))
    print(out['predictions'])


if __name__ == '__main__':
    main()
