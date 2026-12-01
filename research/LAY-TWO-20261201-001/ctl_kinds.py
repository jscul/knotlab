"""ctl_kinds.py: every carrier kind the meeting rule grew (OUTSIDE-TAKE-20261201-001/out/carrier_kinds.json, one example
per kind and form) must be found in 'out' mode under its own form's fresh count."""
import json
import stages, roles
K = json.load(open(stages.ROOT / 'research/OUTSIDE-TAKE-20261201-001/out/carrier_kinds.json'))
FLOOR = {'MN': 'FLOOR0', 'MO': 'FLOOR0', 'MC': 'FLOOR0', 'N1': 'FLOOR1', 'M1': 'FLOOR1'}
out = []; named = set()
for form, d in K.items():
    for row in d['rows']:
        L = [tuple(l) for l in row['example']['laws']]
        res = roles.solve(L, 'out', FLOOR[form], rounds=40, minimize=False)
        out.append({'form': form, 'laws': len(L), 'named': row['named'], 'occurrences': row['occurrences'], 'result': res['result']})
        if row['named']: named.add(row['named'])
bad = [r for r in out if r['result'] != 'sat']
print(len(out), 'grown carrier kinds;', len(bad), 'not found', bad[:5], 'named kinds seen:', sorted(named))
json.dump(out, open('out/controls_kinds.json', 'w'), indent=1)
