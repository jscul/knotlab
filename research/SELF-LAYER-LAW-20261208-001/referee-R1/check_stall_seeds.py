"""The study's grower (black box) to six births on seeds 0 to 9,999 at b = 9/10, s = 1/2: stalls per thousand seeds
against 486/1175. Run from the repository root:
  prlimit --as=8589934592 -- .venv/bin/python -B research/SELF-LAYER-LAW-20261208-001/referee-R1/check_stall_seeds.py
"""
from pathlib import Path
import json
import math
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import grow_walk  # noqa: E402  (black box)

p = 486 / 1175
per = []
for start in range(0, 10000, 1000):
    k = sum(grow_walk.grow(s, 6, 0.9, 0.5)['stalled_after_births'] is not None for s in range(start, start + 1000))
    per.append(k)
    print(start, k, flush=True)
tot = sum(per)
out = {'seeds': 10000, 'stalled': tot, 'expected': round(10000 * p, 1), 'sd': round(math.sqrt(10000 * p * (1 - p)), 1),
       'per_thousand': per, 'expected_per_thousand': round(1000 * p, 1), 'sd_per_thousand': round(math.sqrt(1000 * p * (1 - p)), 1)}
print(out)
(HERE / 'check_stall_seeds.json').write_text(json.dumps(out, indent=1) + '\n')
