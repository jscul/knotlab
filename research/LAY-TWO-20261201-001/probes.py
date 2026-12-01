"""probes.py: which settings the none rests on (necessary conditions only, 'out' mode, any start with two holders at most).
For each target and setting: is there an assignment at all, and is there one with no outside role."""
import json, itertools
import stages, roles
targets = ['L16-' + ''.join(map(str, o)) for o in itertools.product((0, 1), repeat=4)] + ['C24', 'C27', 'C36']
out = []
for name in targets:
    L = stages.get(name)
    for floor, (e1, mt) in itertools.product(('FLOOR0', 'FLOOR1'), (('later', 1), ('exact', 2), ('later', 2))):
        res = roles.solve(L, 'out', floor, rounds=None, census=False, e1=e1, max_take=mt, minimize=False)
        row = {'stage': name, 'floor': floor, 'dealing': 'any later round' if e1 == 'later' else 'next round',
               'takes per birth': mt, 'result': res['result'], 'outside roles in the solution found': res.get('outside_roles')}
        if res['result'] == 'sat':
            r0 = roles.solve(L, 'out', floor, rounds=None, census=False, e1=e1, max_take=mt, max_out=0, minimize=False)
            row['with no outside role'] = r0['result']
            row['rounds_of'] = res['rounds_of']; row['roles'] = res['roles']; row['outside'] = res['outside']
        print(json.dumps({k: v for k, v in row.items() if k not in ('roles', 'outside', 'rounds_of')}), flush=True)
        out.append(row)
        json.dump(out, open('out/probes.json', 'w'), indent=1)
