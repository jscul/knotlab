"""Tables for the counting-once study from runs/files and out/census_*.json. Writes analysis.json beside this file.
Run from the repository root:  .venv/bin/python -B research/COUNT-ONCE-20261210-001/analyze_co.py
"""
from pathlib import Path
from statistics import median
import json

from scipy.stats import spearmanr

HERE = Path(__file__).resolve().parent


def main():
    res = {'census': {}, 'ladders': {}}
    for n in range(4, 9):
        p = HERE / 'out' / f'census_{n}.json'
        if p.exists():
            d = json.loads(p.read_text())
            tot = d['faithful_using_every_name']
            res['census'][n] = {'total': tot, 'share_by_tau': {k: v / tot for k, v in d['by_tau'].items()},
                                'single_write': d.get('single_write'),
                                'pair_joined_by_tau': d['pair_joined_by_tau']}
    for n in (12, 15, 18, 21, 24, 27, 30):
        runs = []
        for seed in (1, 2, 3):
            p = HERE / 'runs' / 'files' / f'ladder_{n}_{seed}.json'
            if p.exists():
                runs.append(json.loads(p.read_text()))
        if not runs:
            continue
        fam = [r['log2_family'] for r in runs]
        one = runs[0]['log2_one_name']
        flags = 0
        peak = []
        for r in runs:
            pm = str(r['peak_m'])
            sh = r['shapes'][pm]
            peak.append({'peak_m': r['peak_m'], 'top_share': sh['top_share'], 'tau': sh['tau']})
            for m, v in r['logN'].items():
                o = r['log2_one_name_by_m'].get(m)
                sampled = r['shapes'][m]['tau'].get('1', 0) + r['shapes'][m]['tau'].get(1, 0)
                if o is not None and o >= v - 4.32 and sampled == 0:
                    flags += 1
        res['ladders'][n] = {
            'log2_family_by_seed': fam, 'log2_family_median': median(fam), 'spread_bits': max(fam) - min(fam),
            'log2_one_name_exact': one, 'lead_bits': median(fam) - one,
            'one_name_share_of_both': 1 / (1 + 2 ** (median(fam) - one)),
            'peak': peak, 'peak_m_over_n2': median(p['peak_m'] for p in peak) / n ** 2,
            'peak_top_share': median(p['top_share'] for p in peak), 'n1_check_flags': flags,
            'seconds': [r['seconds'] for r in runs]}
    L = res['ladders']
    if len(L) >= 3:
        ns = sorted(L)
        res['lead_spearman'] = float(spearmanr(ns, [L[n]['lead_bits'] for n in ns]).correlation)
        res['top_share_spearman'] = float(spearmanr(ns, [L[n]['peak_top_share'] for n in ns]).correlation)
    g = HERE / 'runs' / 'files' / 'global_30.json'
    if g.exists():
        res['global_30'] = json.loads(g.read_text())
    (HERE / 'analysis.json').write_text(json.dumps(res, indent=1, sort_keys=True) + '\n')
    for n, v in sorted(L.items()):
        print(n, [round(x, 1) for x in v['log2_family_by_seed']], 'one-name', round(v['log2_one_name_exact'], 1),
              'lead', round(v['lead_bits'], 1), 'peak m/n2', round(v['peak_m_over_n2'], 3), 'top', round(v['peak_top_share'], 3),
              'flags', v['n1_check_flags'])
    print({k: res.get(k) for k in ('lead_spearman', 'top_share_spearman')})
    print(res.get('global_30'))


if __name__ == '__main__':
    main()
