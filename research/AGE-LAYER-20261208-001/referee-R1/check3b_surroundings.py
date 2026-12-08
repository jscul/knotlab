"""Item 3, further: what else the first names carry. For every stored set (one law 9/10 and closed 94) compute from the
rebuilt stage (referee's own code):
  nbr_mean  - mean knots per name of the names sharing a knot with the set, outside the set (the set's surroundings);
  knot_age  - mean position, as a fraction of the stage, of the knots meeting the set (0 = laid first, 1 = laid last);
  touching  - knots meeting the set in one or more names.
Then rerun the frozen statistic with each added to the strata (bands by tertiles of the pooled values of the arm).
Run from the repository root:
  prlimit --as=8589934592 -- .venv/bin/python -B research/AGE-LAYER-20261208-001/referee-R1/check3b_surroundings.py
"""
from collections import defaultdict
from pathlib import Path
import json
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rlib as R  # noqa: E402
import rstat as S  # noqa: E402

rows = [r for r in R.load_rows() if r['arm'] in ('one law 9/10', 'closed 94')]
cache = {}
for r in rows:
    key = (r['stage'], r['read'])
    if key not in cache:
        p = R.path_of(r['arm'], r['stage'])
        knots = R.history_stage(R.history_knots(p), r['read']) if r['stage'].startswith('A_') else R.tape_stage(p)[1]
        deg = R.degrees(knots)
        inc = defaultdict(list)
        for i, k in enumerate(knots):
            for v in k:
                inc[v].append(i)
        cache[key] = (knots, deg, inc)
    knots, deg, inc = cache[key]
    S_ = set(r['set'])
    ks = sorted({i for v in S_ for i in inc[v]})
    nb = {u for i in ks for u in knots[i]} - S_
    r['nbr_mean'] = float(np.mean([deg[u] for u in nb])) if nb else 0.0
    r['knot_age'] = float(np.mean(ks)) / max(1, len(knots) - 1)
    r['touching'] = len(ks)

out = {}
for arm in ('one law 9/10', 'closed 94'):
    rs = [r for r in rows if r['arm'] == arm]
    res = {}
    for f in ('nbr_mean', 'knot_age', 'touching'):
        cuts = np.quantile([r[f] for r in rs], [1 / 3, 2 / 3])
        tb = lambda x, c=cuts: int(np.searchsorted(c, x, side='right'))  # noqa: E731
        lo = [r[f] for r in rs if S.lower(r)]
        up = [r[f] for r in rs if not S.lower(r)]
        res[f + ' quantiles lower/upper (10,50,90)'] = [list(np.round(np.quantile(lo, [.1, .5, .9]), 3)), list(np.round(np.quantile(up, [.1, .5, .9]), 3))]
        t = S.test(rs, lambda r: (r['stage'], r['read'], r['size'], S.band(r['mean_kpn']), tb(r[f])))
        t['verdict'] = S.verdict(t)
        res[f'frozen + tertile of {f}'] = t
        t = S.test(rs, lambda r: (r['stage'], r['read'], r['size'], tb(r[f])))
        t['verdict'] = S.verdict(t)
        res[f'stage, read, size + tertile of {f} only'] = t
        print(arm, f, res[f + ' quantiles lower/upper (10,50,90)'], res[f'frozen + tertile of {f}'], res[f'stage, read, size + tertile of {f} only'], flush=True)
    # balance inside the frozen strata
    st = defaultdict(list)
    for r in rs:
        st[(r['stage'], r['read'], r['size'], S.band(r['mean_kpn']))].append(r)
    bal = {}
    for f in ('nbr_mean', 'knot_age', 'touching', 'mean_kpn'):
        num_l = num_u = den = 0.0
        for k, v in st.items():
            a = [x[f] for x in v if S.lower(x)]
            b = [x[f] for x in v if not S.lower(x)]
            if a and b:
                n = min(len(a), len(b))
                num_l += n * np.mean(a); num_u += n * np.mean(b); den += n
        bal[f] = [round(num_l / den, 3), round(num_u / den, 3)]
    res['balance inside frozen strata (lower, upper)'] = bal
    print(arm, 'balance', bal, flush=True)
    out[arm] = res
(HERE / 'check3b_surroundings.json').write_text(json.dumps(out, indent=1, default=float) + '\n')
