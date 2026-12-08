"""Item 2: are the controls found by the registered probe (the referee's exact reimplementation)? Founder fixture and the
J lower, 20,000 probes, seeds 0 to 4.
Run from the repository root:
  prlimit --as=8589934592 -- .venv/bin/python -B research/KINDS-UP-20261208-001/referee-R1/check2c_controls_sampler.py
"""
from pathlib import Path
import json, sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import reflib as R
from check2b_sampler import probe_sets
out = {}
founder = [(0, 2, 4), (0, 3, 4), (1, 2, 4), (1, 3, 4)]
j = json.loads((R.ROOT / 'artifacts/GROWN-RECURSION-20261205-001J/GROWN-RECURSION-20261205-001J-E001_unselected/donors/group-0.json').read_text())
jk = [tuple(k) for k in j['attempts'][0]['record']['knots list']]
for seed in range(5):
    f, h = probe_sets(founder, 20000, seed)
    fs = frozenset([0, 1, 2, 3])
    g, hj = probe_sets(jk, 20000, seed)
    js = frozenset([0, 2, 6, 12, 13, 15, 20, 22])
    out[seed] = {'founder_abcd_found': fs in f and f[fs] is not None, 'founder_hits': h.get(fs, 0),
                 'J_set_found': js in g, 'J_hits': hj.get(js, 0),
                 'J_eight_name_implied_knots_found': sum(1 for k in g.values() if k and k['size'] == 8)}
    print(seed, out[seed], flush=True)
(HERE / 'check2c_controls_sampler.json').write_text(json.dumps(out, indent=1) + '\n')
