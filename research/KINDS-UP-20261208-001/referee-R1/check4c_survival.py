"""Item 4: do the bare 94-original lower's own implied knots survive on the stages? Sample the bare lower (the referee's
sampler, 20,000 probes, seed 2), then read each found set of four names or more on every 94 stage: same missed words
(a D2-lower fact), more missed words but still an implied knot (the kind changed going up), or no longer an implied knot.
Run from the repository root:
  prlimit --as=8589934592 -- .venv/bin/python -B research/KINDS-UP-20261208-001/referee-R1/check4c_survival.py
"""
from collections import Counter
from pathlib import Path
import json, sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import reflib as R
from check2b_sampler import probe_sets

V, base, _, _ = R.load_tape('research/MISSING-CELLS-20261208-001/tapes/l94_closed_s9.json', 0)
found, hits = probe_sets(base, 20000, 2)
lower_sets = {tuple(sorted(S)): k for S, k in found.items() if k and k['size'] >= 4}
out = {'bare_lower_sets_4_plus': len(lower_sets),
       'bare_lower_multi_pair': sum(1 for k in lower_sets.values() if k['pairs'] >= 2)}
for arm, name, spec in R.stage_specs():
    if spec[0] != 'tape':
        continue
    _, _, stage, _ = R.load_spec(spec)
    B = R.Board(stage)
    c = Counter()
    for S, k in lower_sets.items():
        m = B.missing(list(S))
        if m == k['missing']:
            c['same'] += 1
        elif R.is_implied_knot(m):
            c[f"changed: {k['pairs']} -> {len(m)//2} pairs"] += 1
        else:
            c['no longer an implied knot'] += 1
    B.close()
    out[name] = dict(c)
    print(name, dict(c), flush=True)
(HERE / 'check4c_survival.json').write_text(json.dumps(out, indent=1) + '\n')
print(out['bare_lower_sets_4_plus'], out['bare_lower_multi_pair'])
