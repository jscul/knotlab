"""Referee R1: Part 5 tables. Own runs (out/loc_*.json, out/loc2_*.json) against the study's runs/gate `loc:` records
(latest per case), and the scoring of L1 and L2 on the study's records, with own runs filling cases the study has not
finished (marked)."""
from pathlib import Path
from statistics import mean, median
import json

HERE = Path(__file__).resolve().parent
G = {}
for line in open(HERE.parent / 'runs/gate/results.jsonl'):
    if line.strip():
        r = json.loads(line)
        G[r['case']] = r
mine = {json.loads(p.read_text())['name']: json.loads(p.read_text()) for p in (HERE / 'out').glob('loc_A_*.json')}
mine2 = {json.loads(p.read_text())['name']: json.loads(p.read_text()) for p in (HERE / 'out').glob('loc2_*.json')}

rows = {}
for name, m in sorted(mine.items()):
    th = G.get(f'loc:{name}')
    th = th['result'] if th and th['status'] == 'ok' else None
    row = {'full': m['full']['bits']}
    agree = []
    for a, b in (('first10', 'no_first10'), ('top10', 'no_top10'), ('top10_out', 'no_top10_outside_first10')):
        row[a] = {'deleted': m[a]['deleted_knots'], 'bits': round(m[a]['bits'], 4),
                  'random': [round(x, 4) for x in m[a].get('study_random_bits', [])]}
        if th:
            agree.append(abs(th[b]['bits'] - m[a]['bits']) < 1e-9 and
                         all(abs(x - y) < 1e-9 for x, y in zip(th[b]['random_bits'], m[a].get('study_random_bits', []))))
    if th:
        agree.append(abs(th['full']['total'] - m['full']['bits']) < 1e-9)
    row['matches_study'] = (all(agree) if th else 'study record missing')
    for a in ('late_top10', 'block_10_19', 'rblock_0', 'rblock_1', 'rblock_2'):
        row[a] = {'deleted': m[a]['deleted_knots'], 'bits': round(m[a]['bits'], 4)}
    if name in mine2:
        for a, v in mine2[name].items():
            if isinstance(v, dict) and 'bits' in v:
                row[a] = {'deleted': v['deleted_knots'], 'mean_birth_rank': round(v['mean_birth_rank'], 1),
                          'bits': round(v['bits'], 4)}
    rows[name] = row

# L1 and L2 on law-A records (study's where ok, else own runs where available)
recs = {}
for c, r in G.items():
    if c.startswith('loc:A_') and r['status'] == 'ok' and r['result']:
        x = r['result']
        recs[c[4:]] = ('study', x['full']['total'], x['no_first10']['bits'], x['no_top10']['bits'],
                       x['no_top10_outside_first10']['bits'], mean(x['no_top10_outside_first10']['random_bits']))
for name, m in mine.items():
    if name not in recs and len(m['top10_out'].get('study_random_bits', [])) == 3:
        recs[name] = ('referee', m['full']['bits'], m['first10']['bits'], m['top10']['bits'], m['top10_out']['bits'],
                      mean(m['top10_out']['study_random_bits']))
L = list(recs.values())
score = {'histories': len(L), 'from_referee_runs': sorted(n for n, v in recs.items() if v[0] == 'referee'),
         'median_bits_no_first10': median(v[2] for v in L), 'median_bits_no_top10': median(v[3] for v in L),
         'L1_pass': median(v[3] for v in L) <= median(v[2] for v in L),
         'L2_count_top10_out_below_random_mean': sum(1 for v in L if v[4] < v[5]),
         'median_full': median(v[1] for v in L),
         'median_kept_share_first10': median(v[2] / v[1] for v in L),
         'median_kept_share_top10_out': median(v[4] / v[1] for v in L)}
print(json.dumps({'rows': rows, 'L_scoring': score}, indent=1))
