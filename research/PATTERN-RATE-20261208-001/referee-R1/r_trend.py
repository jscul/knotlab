"""Referee R1, own code: does the launch's per-draw chance change with the stage? (the launch decline by thirds)

For every launch of the first histories of each walk arm, the gate-free lower bound lo = m_T / m_hi of the launch's
per-draw chance (r_ratio.masses) at the stage the first draw after y's birth sees, averaged by sixths of the birth index,
beside the observed share of launches resolved within 1.5 times the birth index (r_decline).
Run: OPENBLAS_NUM_THREADS=2 prlimit --as=8589934592 -- .venv/bin/python -B \
        research/PATTERN-RATE-20261208-001/referee-R1/r_trend.py
"""
from collections import defaultdict
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r_census as rc  # own code
import r_ratio as rr  # own code

out = {}
for arm, b in (('walk_c0.9', 0.9), ('walk_c0.5', 0.5)):
    sums = defaultdict(list)
    for p in rc.ARMS[arm][:6]:
        ks = rc.load(p)
        if ks is None:
            continue
        born = rc.births(ks)
        nk = len(ks)
        for y in range(4, max(born) + 1):
            j0 = born[y]
            if j0 < 30:
                continue
            races, rec = rr.races_of(ks, born, y)
            race, D, target, degs, js, je = races[0]
            st = rr.Stage(ks[:js])
            mT, m_hi, m_lo, _ = rr.masses(st, b, D, target)
            sums[min(5, int(6 * j0 / nk))].append(mT / m_hi)
        print(arm, p.name, flush=True)
    out[arm] = {f'{k}/6': [len(v), round(sum(v) / len(v), 4)] for k, v in sorted(sums.items())}
    print(arm, out[arm], flush=True)
(Path(__file__).resolve().parent / 'r_trend.json').write_text(json.dumps(out, indent=1) + '\n')
