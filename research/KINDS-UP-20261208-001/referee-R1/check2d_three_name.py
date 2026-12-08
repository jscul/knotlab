"""Item 2: are the three-name implied knots the probe finds exactly written knots (the instrument's reason to drop them)?
Run from the repository root:
  prlimit --as=8589934592 -- .venv/bin/python -B research/KINDS-UP-20261208-001/referee-R1/check2d_three_name.py
"""
from pathlib import Path
import json, sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import reflib as R
from check2b_sampler import probe_sets
specs = R.stage_specs()
out = {}
for idx in (12, 15, 20, 24, 33):
    arm, name, spec = specs[idx]
    V, base, stage, _ = R.load_spec(spec)
    found, hits = probe_sets(stage, 20000, 1000 + idx)
    three = [tuple(sorted(S)) for S, k in found.items() if k and k['size'] == 3]
    written = {tuple(sorted(k)) for k in stage}
    out[name] = {'three_name_found': len(three), 'not_written': [S for S in three if S not in written],
                 'two_name_or_less_cores': sum(1 for S in found if len(S) < 3)}
    print(name, out[name], flush=True)
(HERE / 'check2d_three_name.json').write_text(json.dumps(out, indent=1) + '\n')
