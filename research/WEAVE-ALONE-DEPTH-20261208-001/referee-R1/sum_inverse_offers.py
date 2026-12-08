"""Referee R1, claim 5: the sum over the read births of 1/M (M = A454 offers on the stage before the birth), which turns a
count of ready closes present into expected draws; the advisor's by-hand value is about 3.4."""
from pathlib import Path
import json, sys, time
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from a454 import Stage
from census_check import load_sample, frozen, CASES
out = {}
for seed, W in CASES:
    t0 = time.time()
    _, lower, upper = frozen(load_sample(seed), W, 1150 / W)
    st = Stage(lower)
    fresh = len(st.fresh_pairs())
    s = 0.0
    for k in upper:
        M = len(st.fresh_pairs()) + len(st.closes())
        s += 1.0 / M
        st.add(k)
    out[f's{seed}_W{W}'] = s
    print(seed, W, 'births', len(upper), 'sum 1/M', round(s, 3), round(time.time() - t0, 1), 's', flush=True)
(HERE / 'results/sum_inverse_offers.json').write_text(json.dumps(out, indent=1) + '\n')
