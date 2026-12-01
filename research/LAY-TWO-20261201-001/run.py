"""run.py: every target under both modes, both floors, census starts and any start with two holders at most."""
import json, itertools, time
import stages, roles
targets = ['L16-' + ''.join(map(str, o)) for o in itertools.product((0, 1), repeat=4)] + ['C24', 'C27', 'C36']
out = []
for name in targets:
    L = stages.get(name)
    for mode, floor, census in itertools.product(('out', 'whole'), ('FLOOR0', 'FLOOR1'), (True, False)):
        res = roles.solve(L, mode, floor, rounds=None, census=census)
        row = {'stage': name, 'mode': mode, 'floor': floor, 'census starts': census, 'result': res['result'],
               'min_outside_roles': res.get('min_outside_roles'), 'start_knots': res.get('start_knots'), 'seconds': res['seconds']}
        if res['result'] == 'sat':
            row['rounds_of'] = res['rounds_of']; row['roles'] = res['roles']; row['outside'] = res['outside']
        print(json.dumps({k: v for k, v in row.items() if k not in ('roles', 'outside', 'rounds_of')}), flush=True)
        out.append(row)
json.dump(out, open('out/targets.json', 'w'), indent=1)
