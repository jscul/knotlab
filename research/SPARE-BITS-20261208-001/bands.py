"""Spare bits on the stored arms: old writes, rows read at nominal depth two, how far they reach, and joins, by band.

Spare bits before a write at birth b: the names present minus log2(4/3) times the knots present (the lower's
and the first b-1 upper births). A not-all-equal knot keeps 6 of 8 words, so log2(4/3) is what it would remove if
knots were independent: the first-moment count. Rows and joins come from the pairing ladder's rerun files
(full panel checked first). Arms pool the stored tapes of one lower, one rule and one old-third chance.
Run from the repository root:
  .venv/bin/python -B research/SPARE-BITS-20261208-001/bands.py [extra rows dirs ...]
"""
from collections import Counter, defaultdict
from pathlib import Path
import glob
import json
import math
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
K = math.log2(4 / 3)
BANDS = [(-1e9, 8, 'under 8'), (8, 16, '8-16'), (16, 25, '16-25'), (25, 1e9, '25 or more')]
REACHED = {'table', 'causes', 'parents', 'four_three', None}   # rows with a full panel before the write


def band(x):
    return next(lbl for lo, hi, lbl in BANDS if lo <= x < hi)


def arm_of(rows_file, tape):
    name = Path(rows_file).stem
    chance = tape.get('chance', 0.9)
    if name.startswith('TWO_'):
        return f"94 {name.split('_')[1]} 0.9"
    if name.startswith('RUNNING_') or name.startswith('NEIGHBOUR_'):
        return f"47 open 0.9 ({'uniform' if name.startswith('RUNNING') else 'neighbour'} third)"
    lower, arm = name.split('_')[0][1:], name.split('_')[1]
    return f"{lower} {arm} {chance}"


def spare(tape, base_len):
    """Spare bits before each birth (index b-1 for birth b)."""
    V = tape['lower']
    n, out = V, []
    for i, (k, kind) in enumerate(tape['accepted']):
        out.append(n - K * (base_len + i))
        n = max(n, max(k) + 1)
    return out


def main():
    dirs = [ROOT / 'research/UNPAID-READINGS-20261208-001/rows_v2', ROOT / 'research/MISSING-CELLS-20261208-001/rows'] + [Path(d) for d in sys.argv[1:]]
    arms = defaultdict(lambda: {'tapes': 0, 'old_writes': Counter(), 'rows': Counter(), 'full_panel': Counter(), 'joins': Counter(),
                                'join_spare': []})
    for d in dirs:
        for f in sorted(glob.glob(str(d / '*.json'))):
            rows = json.loads(Path(f).read_text())
            cen = json.loads((ROOT / rows['census']).read_text())
            tape = json.loads((ROOT / rows['tape']).read_text())
            if tape.get('base'):
                base_len = len(tape['base'])
            else:
                sys.path.insert(0, str(ROOT / 'research/SUBSTITUTE-UPPER-THIRDS-20261206-001/dilution'))
                from sim import lower
                base_len = len(lower(tape['lower']))
            sb = spare(tape, base_len)
            a = arms[arm_of(f, tape)]
            a['tapes'] += 1
            built = 'after_ten' in rows['tape'] or 'after10' in rows['tape']
            for w in cen['old_writes']:
                a['old_writes'][band(sb[w[0] - 1])] += 1
            for r in rows['rows']:
                if built and r['birth'] == 10:
                    continue   # the built join of the after-ten start
                bd = band(sb[r['birth'] - 1])
                a['rows'][bd] += 1
                a['full_panel'][bd] += r['first_failing'] in REACHED
                if r['first_failing'] is None:
                    a['joins'][bd] += 1
                    a['join_spare'].append(round(sb[r['birth'] - 1], 1))
    out = {}
    for k, v in sorted(arms.items()):
        out[k] = {'tapes': v['tapes'], 'by_band': {lbl: {'old_writes': v['old_writes'][lbl], 'rows': v['rows'][lbl],
                                                         'rows_with_full_panel': v['full_panel'][lbl], 'joins': v['joins'][lbl]}
                                                   for _, _, lbl in BANDS},
                  'join_spare_bits': sorted(v['join_spare'])}
    # the open arm's joins expected at the closed arm's rate per old write in each band
    exp = {}
    for lower in ('94', '139'):
        c, o = out.get(f'{lower} closed 0.9'), out.get(f'{lower} open 0.9')
        if c and o:
            e = sum(o['by_band'][l]['old_writes'] * c['by_band'][l]['joins'] / c['by_band'][l]['old_writes']
                    for _, _, l in BANDS if c['by_band'][l]['old_writes'])
            exp[lower] = {'expected_open_joins_at_closed_band_rates': round(e, 2), 'observed': sum(o['by_band'][l]['joins'] for _, _, l in BANDS),
                          'poisson_chance_of_zero': round(math.exp(-e), 4)}
    out['_expected'] = exp
    (HERE / 'bands.json').write_text(json.dumps(out, indent=1) + '\n')
    for k, v in out.items():
        print(k, json.dumps(v))


if __name__ == '__main__':
    main()
