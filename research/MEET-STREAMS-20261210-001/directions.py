"""Direction controls: D along (1,2) and (2,1) (middle blocks chosen for balance), the H-direct control; pure closure on
W = 40 and SAT on W = 30 for the same seeds."""
import json
from itertools import combinations
from medium import Medium, forbidden
CASES = (('D(1,1) bounce', {'H': (1, 0), 'V': (0, 1), 'D': (1, 1), 'R': (1, -1)}, ('H',), 1),
         ('D(1,1) H direct, D and R middle', {'H': (1, 0), 'V': (0, 1), 'D': (1, 1), 'R': (1, -1)}, ('D', 'R'), 1),
         ('D(1,2)', {'H': (1, 0), 'V': (0, 1), 'D': (1, 2), 'R': (1, -1)}, ('V',), 1),
         ('D(2,1)', {'H': (1, 0), 'V': (0, 1), 'D': (2, 1), 'R': (1, -1)}, ('H',), 8))
out = []
for name, dirs, dbl, i0 in CASES:
    seeds = [('H', 0, 0), ('D', 0, 0), ('V', i0, 0)]
    Mc = Medium(40, dirs=dirs, double=dbl); F = Mc.closure(seeds)
    cols_c = sorted({k[1] for k in F if isinstance(k[0], str) and k[0] == 'V'})
    Ms = Medium(30, dirs=dirs, double=dbl)
    keys = [k for k in Ms.blocks if isinstance(k[0], str) and len(k) == 3]
    S = forbidden(Ms, seeds, keys)
    Fs = {k for k in Ms.closure(seeds) if k in set(keys)}
    rec = {'case': name, 'balanced': Mc.balanced(), 'V_steps_closure_W40': cols_c,
           'V_steps_sat_W30': sorted({k[1] for k in S if k[0] == 'V'}), 'sat_equals_closure_W30': S == Fs}
    out.append(rec); print(json.dumps(rec))
json.dump(out, open('runs/directions.json', 'w'), indent=1)
