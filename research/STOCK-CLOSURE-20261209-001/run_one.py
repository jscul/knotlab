"""Deviation harness (recorded in deviation.md): the frozen closure.py crashed with a solver out-of-memory error at set 58
of 219, losing every row since it writes only at the end. This runs the same steps for one set in its own process and writes
its row at once; closure.py's functions are imported unchanged.
Run from the repository root:
  .venv/bin/python -B research/STOCK-CLOSURE-20261209-001/run_one.py IDX OUTDIR [--attach-sample 30] [--seed 1]
"""
from itertools import combinations
from pathlib import Path
import json
import random
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import closure as CS   # noqa: E402

idx, outdir = int(sys.argv[1]), Path(sys.argv[2])
sample, seed = 30, 1
sets = json.loads((CS.ROOT / 'research/PINNED-PARITY-20261209-001/referee-R1/check1_sets_all.json').read_text())
pick = set(random.Random(seed).sample(range(len(sets)), min(sample, len(sets))))
r = sets[idx]; h, S, miss = r['history'], r['set'], r['missing']
P = CS.stage_at(h)
rec = {'index': idx, 'history': h, 'set': S, 'pin': r['pin']}
for name, order in (('forward', list(range(len(P)))), ('reverse', list(range(len(P)))[::-1])):
    C = [P[i] for i in CS.core(P, S, miss, order)]
    CL = CS.closure(P, C)
    assert sorted(CS.words(CL, S)) == sorted(miss), 'closed stage lost the fact'
    assert all(not CS.words(CL, [v for v in S if v != u]) for u in S), 'a part constrained on the closed stage'
    rec[name] = {'core_knots': len(C), 'core_names': len({v for t in C for v in t}), 'closed_knots': len(CL),
                 'closed_names': len({v for t in CL for v in t}), 'closed_faithful': CS.growth.faithful(CL), 'closed': [list(t) for t in CL]}
best = min(('forward', 'reverse'), key=lambda n: (rec[n]['closed_names'], rec[n]['closed_knots']))
rec['least'] = best
outdir.mkdir(parents=True, exist_ok=True)
(outdir / f'{idx}.json').write_text(json.dumps(rec) + '\n')   # written before the attachability tries
if idx in pick:
    CL = [tuple(t) for t in rec[best]['closed']]
    names = sorted({v for t in CL for v in t})
    held = [(y, z) for y, z in combinations(names, 2) if any(y in t and z in t for t in CL)]
    tries = random.Random(seed + idx).sample(held, min(10, len(held)))
    att, tried = [], []
    for y, z in tries:
        tried.append([y, z])
        (outdir / f'{idx}.trying').write_text(json.dumps(tried) + '\n')
        if CS.AT.orders(CL, y, z):
            att.append([y, z]); break
    rec['attachable_pairs'] = att; rec['tried_pairs'] = tried; rec['held_pairs'] = len(held)
    (outdir / f'{idx}.json').write_text(json.dumps(rec) + '\n')
print(idx, h, S, rec[best]['closed_names'], rec[best]['closed_knots'], rec.get('attachable_pairs'))
