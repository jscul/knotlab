"""Referee R1, point 4: direction controls by SAT on one window each (W = 30), against the closure.
D along (1,2) (H direct, V through a middle block, D and R direct) from i0 = 1; D along (2,1) (bounce links) from i0 = 8."""
import json, time, sys
from r_medium import Med
CASES = {'D12': (dict(dirs={'H': (1, 0), 'V': (0, 1), 'D': (1, 2), 'R': (1, -1)}, middle=('V',)), 1),
         'D21': (dict(dirs={'H': (1, 0), 'V': (0, 1), 'D': (2, 1), 'R': (1, -1)}, middle=('H',)), 8),
         'D12_unbal': (dict(dirs={'H': (1, 0), 'V': (0, 1), 'D': (1, 2), 'R': (1, -1)}, middle=('H',)), 1)}
W = int(sys.argv[1]); out = []
for name in sys.argv[2:]:
    kw, i0 = CASES[name]; t0 = time.time()
    M = Med(range(W), range(W), **kw)
    seeds = [('H', 0, 0), ('D', 0, 0), ('V', i0, 0)]
    keys = [k for k in M.blk if len(k) == 3 and k[0] in 'HVDR']
    S = M.forbidden(seeds, keys); C = M.closure(seeds) & set(keys)
    rec = {'case': name, 'W': W, 'balanced': M.sign() is not None, 'sat_eq_closure': S == C,
           'V_sat': sorted({k[1] for k in S if k[0] == 'V'}), 'V_closure': sorted({k[1] for k in C if k[0] == 'V'}),
           'R_starts_sat': sorted({(k[1], k[2]) for k in S if k[0] == 'R' and ('R', k[1] - 1, k[2] + 1) not in S}),
           'n_sat_not_closure': len(S - C), 'n_closure_not_sat': len(C - S), 'secs': round(time.time() - t0, 1)}
    out.append(rec); print(json.dumps(rec), flush=True)
json.dump(out, open(f'out/dirs_{W}_{"_".join(sys.argv[2:])}.json', 'w'), indent=1)
