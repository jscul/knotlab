"""Referee R1, item 1: recompute the stored reads with the referee's own reader.
Usage (repository root): .venv/bin/python -B research/FIX-RATE-20261210-001/referee-R1/check1.py A_7000005 [--reread]
Writes referee-R1/c1_<key>.json."""
from math import log2
from pathlib import Path
import json
import random
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import r1_reader as RR   # noqa: E402

ROOT = HERE.parents[2]
LK = ROOT / 'research/LATE-KINDS-20261209-001/histories'
key = sys.argv[1]
do_reread = '--reread' in sys.argv
t0 = time.time()
h, start, acc = RR.load(LK / f'{key}.json.gz')
law = RR.names_prefix(start + acc, 1200)
stored = json.loads((HERE.parent / 'out' / f'f_{key}.json').read_text())
F4, F4p = stored['F']['F4'], stored['F']["F4'"]
out = {'key': key, 'law_knots': len(law), 'stored_final_knots': stored['orders']['law']['grid']['1200']['knots']}

# final stage
fin = RR.read(law, F4)
out['final'] = fin
print('final', {k: fin[k] for k in ('knots', 'names', 'words', 'S_bits', 'H', 'i', 'E')}, round(time.time() - t0, 1), flush=True)

# exact single-name i of the stored top names (F4, F4', and the rest of the read candidates)
st = RR.Stage(law)
R = st.R()
cand = [d['name'] for d in stored['top']]
ex = {}
for v in cand:
    Bp, J = st.joint([v])
    nJ = sum(len(x) for x in J.values())
    ex[v] = log2(len(R)) + log2(len(J)) - log2(nJ)
st.close()
out['single_i'] = ex
out['single_i_stored'] = {d['name']: d['i'] for d in stored['top']}
mine = sorted(cand, key=lambda v: (-ex[v], v))
out['F4_mine'] = mine[:4]
out["F4'_mine"] = mine[4:8]
print('single i', {v: round(ex[v], 4) for v in mine}, 'F4 mine', mine[:4], 'stored', F4, round(time.time() - t0, 1), flush=True)

# law's order at t = 1/2 (stored length), and its neighbours for the bisection check
L = stored['orders']['law']['matched']['0.5']['length']
fb = fin['S_bits']
half = RR.read(law[:L], F4)
out['law_half'] = half
bL1 = RR.bits_of(law[:L - 1])
out['law_half_prev_bits'] = bL1
out['law_half_target'] = 0.5 * fb
print('law half', L, {k: half[k] for k in ('S_bits', 'H', 'i', 'E', 'union_Rb_is_R')}, 'prev bits', bL1, 'target', 0.5 * fb,
      round(time.time() - t0, 1), flush=True)

if do_reread:
    sys.path.insert(0, str(HERE.parent))
    import reorder as RO   # the copied frozen re-order code
    o = RO.random_order(law, random.Random(h['seed'] * 101 + 0 + 1))
    out['reread_regenerated'] = o is not None
    if o is not None:
        assert sorted(o) == sorted(law)
        Lr = stored['orders']['peeling 1']['matched']['0.5']['length']
        rh = RR.read(o[:Lr], F4)
        out['peel1_half'] = rh
        out['peel1_half_prev_bits'] = RR.bits_of(o[:Lr - 1])
        out['peel1_first_knots'] = o[:5]
        print('peel1 half', Lr, {k: rh[k] for k in ('S_bits', 'H', 'i', 'E', 'union_Rb_is_R')}, 'prev bits',
              out['peel1_half_prev_bits'], round(time.time() - t0, 1), flush=True)
out['seconds'] = round(time.time() - t0, 1)
(HERE / f'c1_{key}.json').write_text(json.dumps(out, default=lambda x: int(x) if hasattr(x, 'item') else str(x)) + '\n')
print('done', out['seconds'], flush=True)
