"""Check 2b: the exact least-names search rerun with other seeds (other cuts) on the smallest sets; the optimum must agree.
Run from the repository root:
  prlimit --as=8589934592 .venv/bin/python -B research/STOCK-CLOSURE-20261209-001/referee-R1/check2b_reseed.py
"""
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rlib as R   # noqa: E402
from check2_minimum import least_names   # noqa: E402

sets = json.loads(R.SETS.read_text())
prev = {r['index']: r['least_names_exact']['names'] for f in ('check2_even.json', 'check2_odd.json') for r in json.loads((HERE / f).read_text())}
out = []
for idx in (7, 29, 31, 218, 30, 24, 57):
    r = sets[idx]; P = R.stage(r['history'])
    wl = [[R.L(v, int(b)) for v, b in zip(r['set'], w)] for w in sorted(r['missing'])]
    got = [least_names(P, r['set'], wl, seed=s)['names'] for s in (11, 12)]
    out.append({'index': idx, 'first_run': prev[idx], 'reseeded': got, 'agree': all(g == prev[idx] for g in got)})
    print(out[-1], flush=True)
(HERE / 'check2b_reseed.json').write_text(json.dumps(out, indent=1) + '\n')
