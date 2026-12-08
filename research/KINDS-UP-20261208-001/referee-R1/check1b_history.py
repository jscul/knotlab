"""Item 1, continued: knots needed by every missed pair, and the fact's kind at each prefix where it changes.
Run from the repository root:
  prlimit --as=8589934592 -- .venv/bin/python -B research/KINDS-UP-20261208-001/referee-R1/check1b_history.py
"""
from pathlib import Path
import json, sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import reflib as R

d = json.loads((HERE / 'check1_parity.json').read_text())
lists = [set(v['every_single_knot_whose_removal_restores_it']) for v in d['per_missed_pair'].values()]
common = set.intersection(*lists)
anyk = set.union(*lists)
S = d['set']
V, base, stage, upper = R.load_tape(d['tape'], 300)
rows = {'knots_needed_by_every_pair': sorted(common), 'knots_needed_by_some_pair': len(anyk),
        'per_pair_counts': {w: len(l) for w, l in zip(d['per_missed_pair'], lists)}}
prev = None
hist = []
for p in range(260, 301):
    B = R.Board(base + upper[:p])
    miss = B.missing(S)
    B.close()
    if miss != prev:
        r = {'prefix': p, 'missed': miss, 'implied_knot': R.is_implied_knot(miss)}
        if miss and r['implied_knot']:
            r.update(R.classify(miss, len(S)))
        hist.append(r)
        prev = miss
rows['kind_by_prefix'] = hist
# removing each of the three births that first lose a word: what fact remains
rem = {}
for b in (269, 275, 287):
    i = len(base) + b - 1
    B = R.Board(stage[:i] + stage[i + 1:])
    miss = B.missing(S)
    B.close()
    rem[b] = {'missed': miss, 'implied_knot': R.is_implied_knot(miss), **(R.classify(miss, 6) if miss and R.is_implied_knot(miss) else {})}
rows['without_birth'] = rem
(HERE / 'check1b_history.json').write_text(json.dumps(rows, indent=1) + '\n')
print(json.dumps(rows, indent=1))
