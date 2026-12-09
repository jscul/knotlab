"""Tally of check 2 (least closed stages: exact least names, random orders) against the study's deletion-minimal sizes.
Run from the repository root:
  .venv/bin/python -B research/STOCK-CLOSURE-20261209-001/referee-R1/check2_tally.py
"""
from pathlib import Path
import glob
import json

HERE = Path(__file__).resolve().parent
rows = json.loads((HERE / 'check2_even.json').read_text()) + json.loads((HERE / 'check2_odd.json').read_text())
rows.sort(key=lambda r: r['index'])
assert [r['index'] for r in rows] == list(range(219))
opt = [r for r in rows if r['least_names_exact']['status'] == 'optimal']
assert all(r['least_names_exact']['restricted_keeps_eight'] and r['least_names_exact']['restricted_parts_free'] and
           r['least_names_exact']['restricted_faithful'] for r in opt)


def med(xs):
    xs = sorted(xs); return xs[len(xs) // 2]


ex = [r['least_names_exact']['names'] for r in opt]
st = [r['study_least_names'] for r in opt]
gap = [s - e for s, e in zip(st, ex)]
res = {'sets': len(rows), 'exact_optimal': len(opt),
       'least_names_exact': {'min': min(ex), 'median': med(ex), 'max': max(ex)},
       'study_deletion_minimal_names': {'min': min(st), 'median': med(st), 'max': max(st)},
       'gap_names': {'zero': sum(g == 0 for g in gap), 'min': min(gap), 'median': med(gap), 'max': max(gap),
                     'mean': round(sum(gap) / len(gap), 2), 'relative_median': round(med([g / s for g, s in zip(gap, st)]), 3)},
       'exact_on_14_or_fewer': sum(e <= 14 for e in ex), 'exact_on_16_or_fewer': sum(e <= 16 for e in ex),
       'exact_on_30_or_fewer': sum(e <= 30 for e in ex),
       'exact_by_law': {L: {'sets': sum(r['history'].startswith(L) for r in opt),
                            'median': med([r['least_names_exact']['names'] for r in opt if r['history'].startswith(L)])} for L in ('A_', 'W_')},
       'exact_restricted_knots': {'min': min(r['least_names_exact']['restricted_knots'] for r in opt),
                                  'median': med([r['least_names_exact']['restricted_knots'] for r in opt]),
                                  'max': max(r['least_names_exact']['restricted_knots'] for r in opt)},
       'random_knot_orders_20_min_below_study': sum(r['random_knot_orders']['min_names'] < r['study_least_names'] for r in rows),
       'random_name_orders_20_min_equals_exact': sum(r['random_name_orders']['min_names'] == r['least_names_exact']['names'] for r in opt),
       'smallest_exact': [{'index': r['index'], 'history': r['history'], 'set': r['set'], 'exact_names': r['least_names_exact']['names'],
                           'restricted_knots': r['least_names_exact']['restricted_knots'], 'study_names': r['study_least_names']}
                          for r in sorted(opt, key=lambda r: (r['least_names_exact']['names'], r['index']))[:12]],
       'largest_gaps': [{'index': r['index'], 'history': r['history'], 'study': r['study_least_names'], 'exact': r['least_names_exact']['names']}
                        for r in sorted(opt, key=lambda r: r['least_names_exact']['names'] - r['study_least_names'])[:5]]}
kn = []
for f in sorted(glob.glob(str(HERE / 'check2_knots_*.json'))):
    try:
        for r in json.loads(Path(f).read_text()):
            if 'least_knots_exact' in r:
                k = r['least_knots_exact']
                kn.append({'index': r['index'], 'history': r['history'], 'status': k['status'], 'knots': k.get('knots'), 'names': k.get('names'),
                           'lower_bound': k.get('lower_bound_knots'), 'study_knots': r['study_least_knots'], 'study_names': r['study_least_names'],
                           'exact_names': r['least_names_exact']['names']})
    except json.JSONDecodeError:
        pass
res['least_knots_exact_smallest_sets'] = sorted(kn, key=lambda r: r['index'])
(HERE / 'check2_tally.json').write_text(json.dumps(res, indent=1) + '\n')
print(json.dumps(res, indent=1))
