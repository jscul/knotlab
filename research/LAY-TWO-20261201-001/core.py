"""core.py: which engine facts each 'none' needs: a minimal set of constraint families with no solution."""
import sys, json, itertools
import stages, roles
out = []
for name in ['L16-0000', 'L16-0001', 'L16-0011', 'L16-0111', 'L16-1111', 'C24', 'C27', 'C36']:
    L = stages.get(name)
    for mode, floor in itertools.product(('out', 'whole') if name not in ('C27', 'C36') else ('out',), ('FLOOR0', 'FLOOR1')):
        for census in (True, False):
            s, *_ = roles.model(L, mode, floor, None, census=census, track=True)
            res, core = s.core()
            # shrink the core to a minimal one, family by family
            if core:
                keep = list(core)
                for f in list(core):
                    trial = [s.lits[g] for g in keep if g != f]
                    if str(s.s.check(*trial)) == 'unsat':
                        keep.remove(f)
                core = keep
            row = {'stage': name, 'mode': mode, 'floor': floor, 'census': census, 'result': res, 'minimal core': core}
            print(json.dumps(row), flush=True); out.append(row)
            json.dump(out, open('out/cores.json', 'w'), indent=1)
json.dump(out, open('out/cores.json', 'w'), indent=1)
