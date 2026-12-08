"""Referee R1, item 4 support: join rates per old write at matched spare bits, closed 9/10 arm against the knob arms.

Uses recount.py (the referee's own module). For each lower, a window of spare bits that both arms visit: old writes
(all, and those with at most one original) and joins whose spare bits before the write fall in the window.
Run from the repository root:
  prlimit --as=8589934592 -- .venv/bin/python -B research/SPARE-BITS-20261208-001/referee-R1/matched.py
"""
from collections import defaultdict, Counter
from math import exp, factorial
from pathlib import Path
import glob
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import recount as R   # noqa: E402

WINDOWS = [(25, 40), (40, 60), (25, 60)]


def main():
    w = defaultdict(Counter)
    spare_range = defaultdict(lambda: [1e9, -1e9])
    for d in R.DIRS:
        for f in sorted(glob.glob(str(d / '*.json'))):
            rows = json.loads(Path(f).read_text())
            tape = json.loads((R.ROOT / rows['tape']).read_text())
            cen = json.loads((R.ROOT / rows['census']).read_text())
            a = R.arm(f, tape)
            if a.split()[0] not in ('94', '139') or 'span' in a or ' open 0.9' in a:
                continue
            per = R.spare_and_old(tape, R.base_of(tape))
            for i in range(1, cen['births'] + 1):
                sb, old, no = per[i - 1]
                if not old:
                    continue
                spare_range[a][0] = min(spare_range[a][0], sb)
                spare_range[a][1] = max(spare_range[a][1], sb)
                for lo, hi in WINDOWS:
                    if lo <= sb < hi:
                        w[(a, lo, hi)]['old'] += 1
                        w[(a, lo, hi)]['upper'] += no <= 1
            for r in rows['rows']:
                if r['first_failing'] is None:
                    sb = per[r['birth'] - 1][0]
                    for lo, hi in WINDOWS:
                        if lo <= sb < hi:
                            w[(a, lo, hi)]['joins'] += 1
    out = {'old_write_spare_bit_range': {k: [round(v[0], 1), round(v[1], 1)] for k, v in spare_range.items()}, 'windows': []}
    for L in ('94', '139'):
        c = f'{L} closed 0.9'
        for knob in (f'{L} openc05 0.5', f'{L} openc07 0.7'):
            for lo, hi in WINDOWS:
                cc, kk = w[(c, lo, hi)], w[(knob, lo, hi)]
                rec = {'lower': L, 'knob': knob, 'window': [lo, hi], 'closed': dict(cc), 'knob_counts': dict(kk)}
                if cc['upper']:
                    e = kk['upper'] * cc['joins'] / cc['upper']
                    rec['knob_expected_at_closed_rate_per_upper_write'] = round(e, 2)
                    rec['p_knob_joins_or_fewer'] = float(f"{sum(exp(-e) * e ** i / factorial(i) for i in range(kk['joins'] + 1)):.2e}")
                out['windows'].append(rec)
    (R.HERE / 'matched.json').write_text(json.dumps(out, indent=1) + '\n')
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
