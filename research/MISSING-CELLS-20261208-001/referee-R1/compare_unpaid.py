"""Referee R1: compare the referee ladder (out_unpaid/) with the authors' rows_v2/ and rows/ (frozen), and recount
the finding's table. Reads JSON only. Run from the repository root:
  .venv/bin/python -B research/MISSING-CELLS-20261208-001/referee-R1/compare_unpaid.py
"""
from collections import Counter, defaultdict
from pathlib import Path
import glob
import json

R = Path('research/MISSING-CELLS-20261208-001/referee-R1')
U = Path('research/UNPAID-READINGS-20261208-001')


def study(name):
    if name.startswith('TWO_closed'):
        return 'TWO closed'
    if name.startswith('TWO_open'):
        return 'TWO open'
    if name.startswith('RUNNING'):
        return 'RUNNING'
    return 'NEIGHBOUR'


out = {'rows': 0, 'by_study': Counter(), 'mismatch_v2': [], 'mismatch_frozen_beyond_table': [], 'per_pairing_mismatch': [],
       'table_mine': defaultdict(Counter), 'table_v2': defaultdict(Counter), 'pairings': Counter(), 'built10': [],
       'paid_outside_controls': [], 'z_in_panel_pairings': 0, 'z_in_panel_rows_full': 0}
for f in sorted(glob.glob(str(R / 'out_unpaid/*.json'))):
    name = Path(f).name
    mine = json.loads(Path(f).read_text())['rows']
    v2 = json.loads((U / 'rows_v2' / name).read_text())['rows']
    fz = json.loads((U / 'rows' / name).read_text())['rows']
    assert [r['birth'] for r in mine] == [r['birth'] for r in v2] == [r['birth'] for r in fz], name
    for m, a, z in zip(mine, v2, fz):
        out['rows'] += 1
        out['by_study'][study(name)] += 1
        ctrl = m['birth'] == 10 and ('after10' in name or 'after_ten' in name)
        key = study(name) + (' (built10)' if ctrl else '')
        out['table_mine'][key][m['first_failing'] or 'all_six'] += 1
        out['table_v2'][key][a['first_failing'] or 'all_six'] += 1
        if m['first_failing'] != a['first_failing']:
            out['mismatch_v2'].append((name, m['birth'], m['first_failing'], a['first_failing']))
        if m['by_pairing'] != a['furthest_by_pairing'] or m['pairings'] != a['pairings']:
            out['per_pairing_mismatch'].append((name, m['birth']))
        beyond = lambda x: x if x not in ('full', 'table') else 'full_or_table'
        if beyond(m['first_failing']) != beyond(z['first_failing']):
            out['mismatch_frozen_beyond_table'].append((name, m['birth'], m['first_failing'], z['first_failing']))
        for k, v in m['by_pairing'].items():
            out['pairings'][k] += v
        if ctrl:
            out['built10'].append((name, m['first_failing'], len(m['paid'])))
        elif m['first_failing'] is None:
            out['paid_outside_controls'].append((name, m['birth'], m['write'], [(p['operands'], p['parents'], p['causes']) for p in m['paid']]))
out['table_mine'] = {k: dict(v) for k, v in out['table_mine'].items()}
out['table_v2'] = {k: dict(v) for k, v in out['table_v2'].items()}
(R / 'compare_unpaid.json').write_text(json.dumps(out, indent=1, default=list) + '\n')
print(json.dumps({k: v for k, v in out.items()}, indent=1, default=list))
