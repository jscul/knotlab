"""Referee R1: global_parity.py's reading on every knot of each stored history (all births, nothing cut)."""
import json, random, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import mysat, global_parity  # the referee's own modules
H = [f'research/ONE-HISTORY-DEPTH-20261207-001/histories/A_s{s}_b3000.json.gz' for s in (0, 2, 6, 8, 9, 10, 15, 16)]
H += [f'research/SELF-LAYER-LAW-20261208-001/histories/W0.5_c0.9_s{s}_b1600.json.gz' for s in (1, 3, 4, 6, 7, 8, 9, 10, 11, 14, 16, 17, 21, 24, 31, 33)]
res = []
for p in H:
    allk = mysat.load_knots(p)
    global_parity.stage = lambda hist, read, check_birth_order=True, allk=allk: allk   # read every knot
    r = global_parity.read_stage(p, -1, random.Random(5))
    res.append({k: r[k] for k in ('history', 'knots', 'names', 'final_rank', 'forced_xor_dimension', 'refusals', 'forced_xors_of_weight_4_or_less')})
    print(res[-1], flush=True)
(HERE / 'global' / 'forced_xors_all_knots.json').write_text(json.dumps(res, indent=1) + '\n')
