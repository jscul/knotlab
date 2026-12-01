"""ctl.py: positive controls for roles.py: stages grown by the engine must be found (both modes, both floors)."""
import sys, json, time
import stages, roles
out = []
for form in ('FLOOR0', 'FLOOR1'):
    for start, rounds, seed in [(5, 3, 1), (5, 4, 2), (40, 3, 3), (200, 3, 4), (700, 2, 5)]:
        L, R = stages.grown(form, start, rounds, seed)
        if len(L) > 60:
            continue
        for mode in ('whole', 'out'):
            t = time.time(); res = roles.solve(L, mode, form, rounds=12, minimize=(mode == 'out'))
            row = {'form': form, 'start': start, 'rounds': rounds, 'seed': seed, 'laws': len(L), 'mode': mode,
                   'result': res['result'], 'min_outside_roles': res.get('min_outside_roles'), 'seconds': round(time.time() - t, 1)}
            print(json.dumps(row), flush=True); out.append(row)
json.dump(out, open('out/controls_grown.json', 'w'), indent=1)
