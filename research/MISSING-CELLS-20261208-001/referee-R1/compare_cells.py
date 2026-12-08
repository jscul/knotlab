"""Referee R1: recount the missing cells from the censuses, tapes and the referee ladder (out_cells/), compare with the
authors' rows/, rows_frozen/ and cells.json, and redo the Fisher tests and exact intervals with scipy.
Reads JSON only (no study code). Run from the repository root:
  .venv/bin/python -B research/MISSING-CELLS-20261208-001/referee-R1/compare_cells.py
"""
from collections import Counter, defaultdict
from pathlib import Path
import glob
import json

from scipy.stats import fisher_exact, beta

M = Path('research/MISSING-CELLS-20261208-001')
R = M / 'referee-R1'


def cp(k, n, a=0.05):
    lo = 0.0 if k == 0 else beta.ppf(a / 2, k, n - k + 1)
    hi = 1.0 if k == n else beta.ppf(1 - a / 2, k + 1, n - k)
    return round(lo, 4), round(hi, 4)


def held_with(before, p, q):
    return [list(k) for k in before if p in k and q in k]


cells = defaultdict(lambda: {'tapes': 0, 'complete': 0, 'births': [], 'names': [], 'reader_credits_by_depth': Counter(),
                             'nominal_two_census': 0, 'nominal_two_rows': 0, 'first_failing': Counter(),
                             'frozen_first_failing': Counter(), 'joins': [], 'tapes_with_join': 0, 'mismatch': [],
                             'frozen_mismatch_beyond_table': [], 'four_three_only': [], 'tape_births': []})
for c in sorted(glob.glob(str(M / 'census/*.json'))):
    name = Path(c).stem
    lower, arm, seed = name.split('_')
    key = f'{lower}_{arm}'
    cen = json.loads(Path(c).read_text())
    tape = json.loads(Path(cen['tape']).read_text())
    rec = cells[key]
    rec['tapes'] += 1
    rec['complete'] += bool(cen.get('complete'))
    rec['births'].append(cen['births'])
    rec['tape_births'].append(len(tape['accepted']))
    rec['names'].append(cen['windows'][-1]['names'])
    for r in cen['closings']:
        rec['reader_credits_by_depth'][r['depth']] += 1
    rec['nominal_two_census'] += sum(r['nominal_depth'] >= 2 for r in cen['closings'])
    mine = json.loads((R / 'out_cells' / (name + '.json')).read_text())['rows']
    theirs = json.loads((M / 'rows' / (name + '.json')).read_text())['rows']
    frozen = json.loads((M / 'rows_frozen' / (name + '.json')).read_text())['rows']
    assert [r['birth'] for r in mine] == [r['birth'] for r in theirs] == [r['birth'] for r in frozen], name
    rec['nominal_two_rows'] += len(mine)
    base = [tuple(k) for k in tape['base']]
    upper = [tuple(t) for t, _ in tape['accepted']]
    V = tape['lower']
    any_join = False
    for m, t, z in zip(mine, theirs, frozen):
        rec['first_failing'][m['first_failing'] or 'all_six'] += 1
        rec['frozen_first_failing'][z['first_failing'] or 'all_six'] += 1
        if m['first_failing'] != t['first_failing'] or m['by_pairing'] != t['furthest_by_pairing']:
            rec['mismatch'].append((name, m['birth'], m['first_failing'], t['first_failing']))
        b2 = lambda x: 'full_or_table' if x in ('full', 'table') else x
        if b2(m['first_failing']) != b2(z['first_failing']):
            rec['frozen_mismatch_beyond_table'].append((name, m['birth'], m['first_failing'], z['first_failing']))
        before = base + upper[:m['birth'] - 1]
        if m['first_failing'] is None:
            any_join = True
            for p in m['paid']:
                x, y = p['operands']
                h = held_with(before, x, y)
                rec['joins'].append({'tape': name, 'birth': m['birth'], 'write': m['write'], 'operands': [x, y],
                                     'free': p['free'], 'parents': p['parents'], 'causes': p['causes'],
                                     'held_with': h, 'thirds_original': [next(v for v in k if v not in (x, y)) < V for k in h],
                                     'reader_depth': m['reader_depth']})
        if m['first_failing'] == 'four_three':
            pairs = []
            for p in m['near']:
                x, y = p['operands']
                h = held_with(before, x, y)
                pairs.append({'operands': [x, y], 'held_with': h,
                              'thirds_original': [next(v for v in k if v not in (x, y)) < V for k in h]})
            rec['four_three_only'].append({'tape': name, 'birth': m['birth'], 'write': m['write'], 'near': pairs})
    rec['tapes_with_join'] += any_join

out = {}
for k, v in sorted(cells.items()):
    v['births_range'] = [min(v['births']), max(v['births'])]
    v['names_range'] = [min(v['names']), max(v['names'])]
    v['reader_credits_by_depth'] = dict(v['reader_credits_by_depth'])
    v['first_failing'] = dict(v['first_failing'])
    v['frozen_first_failing'] = dict(v['frozen_first_failing'])
    v['n_joins'] = len(v['joins'])
    v['join_rows'] = len({(j['tape'], j['birth']) for j in v['joins']})
    v['join_births'] = sorted(j['birth'] for j in v['joins'])
    out[k] = v

theirs = json.loads((M / 'cells.json').read_text())
agree = {}
for k, v in out.items():
    t = theirs[k]
    agree[k] = {'tapes': v['tapes'] == t['tapes'], 'complete': v['complete'] == t['complete'],
                'nominal_two': v['nominal_two_rows'] == t['nominal_two'] == v['nominal_two_census'],
                'first_failing': v['first_failing'] == t['first_failing'],
                'frozen_first_failing': v['frozen_first_failing'] == t['frozen_first_failing'],
                'tapes_with_paid': v['tapes_with_join'] == t['tapes_with_paid'],
                'joins': v['n_joins'] == len(t['paid']),
                'births_range': v['births_range'] == t['births_range'], 'names_range': v['names_range'] == t['names_range'],
                'credits_by_depth': {str(a): b for a, b in v['reader_credits_by_depth'].items()} == t['credits_by_depth']}

stats = {}
for a, b in (('l94_closed', 'l94_open'), ('l139_closed', 'l139_open'), ('l94_span', 'l94_open'), ('l94_closed', 'l94_span')):
    ka, na = out[a]['tapes_with_join'], out[a]['tapes']
    kb, nb = out[b]['tapes_with_join'], out[b]['tapes']
    stats[f'{a} vs {b}'] = {'counts': [ka, na, kb, nb],
                            'fisher_one_sided_greater': fisher_exact([[ka, na - ka], [kb, nb - kb]], alternative='greater')[1],
                            'fisher_two_sided': fisher_exact([[ka, na - ka], [kb, nb - kb]])[1],
                            'cp95_a': cp(ka, na), 'cp95_b': cp(kb, nb)}
res = {'cells': out, 'agree_with_cells_json': agree, 'stats': stats}
(R / 'compare_cells.json').write_text(json.dumps(res, indent=1, default=list) + '\n')
for k, v in out.items():
    print(k, {kk: v[kk] for kk in ('tapes', 'complete', 'births_range', 'names_range', 'nominal_two_rows', 'tapes_with_join',
                                   'n_joins', 'join_births', 'first_failing', 'reader_credits_by_depth')})
    print('   mismatch', v['mismatch'], 'frozen beyond table', v['frozen_mismatch_beyond_table'])
print(json.dumps(agree, indent=0))
print(json.dumps(stats, indent=1))
