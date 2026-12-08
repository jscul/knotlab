"""Not frozen, added after step 1's result: the same band count with the exposure restricted to old writes holding at
most one original (at least two upper-born names), since a depth-two join closes two upper-born outputs; old writes on
three originals or two originals cannot carry one. Reuses bands.py's arms and bands.
Run from the repository root:
  .venv/bin/python -B research/SPARE-BITS-20261208-001/bands_upper.py
"""
from collections import Counter, defaultdict
from pathlib import Path
import glob
import json
import math
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bands as B   # noqa: E402


def main():
    dirs = [B.ROOT / 'research/UNPAID-READINGS-20261208-001/rows_v2', B.ROOT / 'research/MISSING-CELLS-20261208-001/rows'] + [Path(d) for d in sys.argv[1:]]
    ex = defaultdict(Counter)
    origs = defaultdict(Counter)
    for d in dirs:
        for f in sorted(glob.glob(str(d / '*.json'))):
            rows = json.loads(Path(f).read_text())
            cen = json.loads((B.ROOT / rows['census']).read_text())
            tape = json.loads((B.ROOT / rows['tape']).read_text())
            if tape.get('base'):
                base_len = len(tape['base'])
            else:
                sys.path.insert(0, str(B.ROOT / 'research/SUBSTITUTE-UPPER-THIRDS-20261206-001/dilution'))
                from sim import lower
                base_len = len(lower(tape['lower']))
            sb = B.spare(tape, base_len)
            arm = B.arm_of(f, tape)
            for w in cen['old_writes']:
                origs[arm][w[2]] += 1
                if w[2] <= 1:
                    ex[arm][B.band(sb[w[0] - 1])] += 1
    full = json.loads((HERE / 'bands.json').read_text())
    out = {'old_writes_by_originals_in_knot': {k: dict(sorted(v.items())) for k, v in origs.items()},
           'old_writes_on_at_least_two_upper_born_names': {k: dict(v) for k, v in ex.items()}, 'expected': {}}
    for lower in ('94', '139'):
        c, o = f'{lower} closed 0.9', f'{lower} open 0.9'
        e = sum(ex[o][l] * full[c]['by_band'][l]['joins'] / ex[c][l] for _, _, l in B.BANDS if ex[c][l])
        out['expected'][lower] = {'expected_open_joins': round(e, 2), 'poisson_chance_of_zero': round(math.exp(-e), 4)}
    (HERE / 'bands_upper.json').write_text(json.dumps(out, indent=1) + '\n')
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
