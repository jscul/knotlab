"""The advisor's step-to-four control, through the census's own pinning: knots (a,b,h), (a,c,h), (a,d,h), (b,c,h), (b,d,h),
(c,d,h), (c,d,q), (a,c,x), (p,q,x), then (a,b,p), with a..p = 0..7. Expected: {0,1,2,3} misses all eight even words and is
tied both ways under the pin of (0, 1). A reader control only: the stage is not faithful.
Run from the repository root:
  .venv/bin/python -B research/FOLLOW-FOUR-20261208-001/control.py
"""
from collections import Counter
from pathlib import Path
import json
import random
import sys

from pysat.solvers import Cadical195

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import stock as T   # noqa: E402

a, b, c, d, h, q, x, p = range(8)
kn = [(a, b, h), (a, c, h), (a, d, h), (b, c, h), (b, d, h), (c, d, h), (c, d, q), (a, c, x), (p, q, x), (a, b, p)]
s = Cadical195()
for k in kn:
    s.add_clause([v + 1 for v in k]); s.add_clause([-(v + 1) for v in k])
st = Counter(); rng = random.Random(1)
eq, _ = T.ties(s, {0: 0, 1: 0}, list(range(8)), 64, rng, st)
ne, _ = T.ties(s, {0: 0, 1: 1}, list(range(8)), 64, rng, st)
res = {'eq_ties': eq, 'ne_ties': ne, 'missing_0123': T.missing(s, [0, 1, 2, 3]),
       'tied_both_ways': any((c_, d_) == (2, 3) for c_, d_, _ in eq) and any((c_, d_) == (2, 3) for c_, d_, _ in ne)}
(HERE / 'control.json').write_text(json.dumps(res, indent=1) + '\n')
print(res)
