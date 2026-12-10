"""Referee R1: compare my reader's runs (runs/m_*.json) with the study's out/x_*.json, field by field."""
import json, sys
from pathlib import Path
D = Path(__file__).resolve().parents[1]
worst = 0.0
for f in sorted((D / 'referee-R1' / 'runs').glob('m_*.json')):
    mine = json.loads(f.read_text())
    key = f.stem[2:]
    theirs = json.loads((D / 'out' / f'x_{key}.json').read_text())
    th = {x['name']: x for x in theirs['scan']}
    dH = max(abs(mine['H'][m] - theirs['H'][m]) for m in '2345')
    print(key, 'words', mine['words'], theirs['words'], 'max|dH|', f'{dH:.2e}', 'busiest old', mine['busiest_old'], mine['busiest_old_knots'],
          'C2 all', mine['C2_is_all'], 'complement-closed', mine['complement_closed'])
    for x in mine['scan']:
        t = th[x['name']]
        d = max([abs(x['E'][m] - t['E'][m]) for m in '2345'] + [abs(x['D'][m] - t['D'][m]) for m in '2345'] +
                [abs(x['i'] - t['i']), abs(x['seen_mean'] - t['seen_by_pairs_mean'])])
        worst = max(worst, d, dH)
        H = mine['H']
        print(f"  name {x['name']:4d} knots {x['knots']:3d} (theirs {t['knots']:3d}) i {x['i']:.3f} E4 {x['E']['4']:.3f} share {x['E']['4']/H['4']:.3f}"
              f" E2..E5 {[round(x['E'][m],3) for m in '2345']} <=H {all(-1e-9 <= x['E'][m] <= H[m] + 1e-9 for m in '2345')}"
              f" D4 {x['D']['4']:.3f} share {x['D']['4']/H['4']:.3f} D5 {x['D']['5']:.3f} max|diff| {d:.1e}"
              f" explained4 words {x['explained4_words']} inside R {x['explained4_inside_R']} halves symmetric {x['symmetric_halves']}"
              f" hidden4 {x['hidden4_words']} removed by deletion {x['hidden4_removed_by_deletion']} still {x['hidden4_still_hidden']}"
              f" new {x['new_hidden4_after_deletion']} explained&removed {x['explained4_also_removed_by_deletion']}")
print('worst abs difference', worst)
