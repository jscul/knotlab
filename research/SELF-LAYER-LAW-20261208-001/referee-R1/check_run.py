"""Claim 6: the run (cells.json, census/, rows/), with my own code.

1. Every stored history: rebuilt from its seed by the study's grower (black box) for a few seeds, compared knot for knot.
2. Every tape rebuilt from its history by my own reading (base: the knots written before name 100 is born; upper: the
   later knots up to the birth that would bring name 500, fresh when it brings a new name) and compared with tapes/.
3. From census/ and rows/, rows_frozen/ by my own count: credits by depth, rows at nominal depth two or more, first
   failing rungs, paid rows, births and names reached, stalls among the seeds; against cells.json and the finding.
4. The full-panel rung by my own SAT code: for every row, every pairing of earlier readings of two names of the write
   (the frozen ladder's construction from the census readings), compatibility and then whether every word on the axes
   has a state before the write. A row whose first failing rung is no_pairing, compatible or full must have no pairing
   with a full panel; a row failing later must have one.
5. The four predictions of contract.md.
Run from the repository root:
  prlimit --as=8589934592 -- .venv/bin/python -B research/SELF-LAYER-LAW-20261208-001/referee-R1/check_run.py
"""
from collections import Counter
from pathlib import Path
import gzip
import json
import sys
import time

from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
ROOT = STUDY.parents[1]


def load_hist(chance, seed):
    births = 1600 if chance == 0.9 else 900
    f = STUDY / 'histories' / f'W0.5_c{chance}_s{seed}_b{births}.json.gz'
    return json.loads(gzip.decompress(f.read_bytes())), births


def my_tape(h, W=100, N=500):
    knots = [tuple(k) for k in h['start']] + [tuple(k) for k in h['accepted']]
    width = max(max(k) for k in h['start']) + 1
    base, upper = [], []
    phase = 'base'
    for k in knots:
        new = max(k) >= width
        if new:
            width = max(k) + 1
        if phase == 'base' and new and max(k) == W:
            phase = 'upper'
        if phase == 'upper' and new and max(k) == N:
            break
        (base if phase == 'base' else upper).append((list(k), 'fresh' if new else 'old'))
    return [k for k, _ in base], upper


def nae_solver(knots):
    s = Solver(name='m22')
    for a, b, c in knots:
        s.add_clause([a + 1, b + 1, c + 1])
        s.add_clause([-(a + 1), -(b + 1), -(c + 1)])
    return s


def full_panel(before, axes):
    s = nae_solver(before)
    try:
        for m in range(1 << len(axes)):
            if not s.solve(assumptions=[(v + 1) if (m >> i) & 1 else -(v + 1) for i, v in enumerate(axes)]):
                return False
        return True
    finally:
        s.delete()


def readings(closings, name, before_birth):
    out = []
    for r in closings:
        if r['free'] == name and r['birth'] < before_birth:
            vals = {o: int(c) for o, c in zip(r['axes'][:-1], r['word'][:-1])}
            out.append({'birth': r['birth'], 'values': vals, 'forced': 1 - int(r['word'][-1]), 'causes': set(r['causes'])})
    return out


def row_panels(cen, tape, r):
    base = [tuple(k) for k in tape['base']]
    upper = [tuple(k) for k, _ in tape['accepted']]
    b = r['birth']
    write = upper[b - 1]
    before = base + upper[:b - 1]
    closings = cen['closings']
    pairings, compatible, full = 0, 0, 0
    for x, y in ((write[0], write[1]), (write[0], write[2]), (write[1], write[2])):
        z = next(v for v in write if v not in (x, y))
        for rx in readings(closings, x, b):
            for ry in readings(closings, y, b):
                pairings += 1
                if ry['forced'] != rx['forced']:
                    ry = {**ry, 'values': {o: 1 - v for o, v in ry['values'].items()}, 'forced': 1 - ry['forced']}
                shared = set(rx['values']) & set(ry['values'])
                if rx['causes'] & ry['causes'] or any(rx['values'][o] != ry['values'][o] for o in shared):
                    continue
                compatible += 1
                axes = sorted({**rx['values'], **ry['values']}) + [z]
                if full_panel(before, axes):
                    full += 1
    return pairings, compatible, full


def main():
    t0 = time.time()
    out = {}
    cells = json.loads((STUDY / 'cells.json').read_text())
    # 1. grower reproduces histories (black box), a few seeds
    sys.path.insert(0, str(STUDY))
    import grow_walk
    repro = []
    for chance, seed in ((0.5, 3), (0.5, 12), (0.9, 9), (0.9, 20)):
        h, births = load_hist(chance, seed)
        g = grow_walk.grow(seed, births, chance, 0.5)
        repro.append({'chance': chance, 'seed': seed, 'same_accepted': g['accepted'] == h['accepted'],
                      'same_payers': g['payers'] == h['payers'], 'same_stall': g['stalled_after_births'] == h['stalled_after_births'],
                      'accepted': len(h['accepted'])})
        print('repro', repro[-1], round(time.time() - t0), flush=True)
    out['grower_reproduces'] = repro
    # 2. tapes and 3. counts
    arms = {}
    tape_mismatch = []
    for chance, key in ((0.9, 'W_c0.9'), (0.5, 'W_c0.5')):
        stalled, grown = [], []
        for seed in range(0, 36 if chance == 0.9 else 20):
            try:
                h, _ = load_hist(chance, seed)
            except FileNotFoundError:
                continue
            (stalled if h['stalled_after_births'] is not None else grown).append(seed)
        rec = {'seeds_grown': grown, 'seeds_stalled': stalled, 'tapes': 0, 'complete': 0, 'credits_by_depth': Counter(),
               'nominal_two_closings': 0, 'rows': 0, 'first_failing': Counter(), 'frozen_first_failing': Counter(),
               'paid_rows': 0, 'births': [], 'names': [], 'panel_check': Counter(), 'panel_disagreements': []}
        for seed in grown[:16]:
            name = f'{key}_s{seed}'
            h, _ = load_hist(chance, seed)
            tape = json.loads((STUDY / 'tapes' / f'{name}.json').read_text())
            base, upper = my_tape(h)
            if base != tape['base'] or [[list(k), kd] for k, kd in upper] != [[list(k), kd] for k, kd in tape['accepted']]:
                tape_mismatch.append(name)
            cen = json.loads((STUDY / 'census' / f'{name}.json').read_text())
            rec['tapes'] += 1
            rec['complete'] += bool(cen['complete'])
            rec['births'].append(cen['births'])
            rec['names'].append(cen['windows'][-1]['names'])
            for r in cen['closings']:
                rec['credits_by_depth'][r['depth']] += 1
                rec['nominal_two_closings'] += r['nominal_depth'] >= 2
            rows = json.loads((STUDY / 'rows' / f'{name}.json').read_text())['rows']
            frozen = json.loads((STUDY / 'rows_frozen' / f'{name}.json').read_text())['rows']
            rec['rows'] += len(rows)
            for r in rows:
                ff = r['first_failing'] or 'all_six'
                rec['first_failing'][ff] += 1
                rec['paid_rows'] += r['first_failing'] is None
                pairings, compatible, full = row_panels(cen, tape, r)
                early = ff in ('no_pairing', 'compatible', 'full')
                rec['panel_check'][(ff, 'some full panel' if full else 'no full panel')] += 1
                if early == bool(full):
                    rec['panel_disagreements'].append({'tape': name, 'birth': r['birth'], 'first_failing': ff,
                                                       'pairings': pairings, 'compatible': compatible, 'full': full})
            for r in frozen:
                rec['frozen_first_failing'][r['first_failing'] or 'all_six'] += 1
        rec['births_range'] = [min(rec['births']), max(rec['births'])]
        rec['names_range'] = [min(rec['names']), max(rec['names'])]
        del rec['births'], rec['names']
        rec['credits_by_depth'] = dict(rec['credits_by_depth'])
        rec['first_failing'] = dict(rec['first_failing'])
        rec['frozen_first_failing'] = dict(rec['frozen_first_failing'])
        rec['panel_check'] = {f'{a} / {b}': v for (a, b), v in rec['panel_check'].items()}
        rec['cells_json'] = {k: cells[key][k] for k in ('tapes', 'complete', 'credits_by_depth', 'nominal_two', 'first_failing',
                                                        'frozen_first_failing', 'births_range', 'names_range', 'paid')}
        arms[key] = rec
        print(key, rec, round(time.time() - t0), flush=True)
    out['arms'] = arms
    out['tape_mismatch'] = tape_mismatch
    # 5. predictions
    a9, a5 = arms['W_c0.9'], arms['W_c0.5']
    early9 = sum(v for k, v in a9['first_failing'].items() if k in ('no_pairing', 'compatible', 'full'))
    early9f = sum(v for k, v in a9['frozen_first_failing'].items() if k in ('no_pairing', 'compatible', 'full'))
    first18 = [s for s in range(18) if s in a9['seeds_stalled']]
    out['predictions'] = {
        'W1 joins at 9/10 (rows passing all six)': a9['paid_rows'],
        'W2 joins at 1/2': a5['paid_rows'],
        'W3 share failing at full or earlier, rerun ladder': f'{early9}/{a9["rows"]}',
        'W3 same, frozen ladder': f'{early9f}/{a9["rows"]}',
        'W4 stalls among the first 18 seeds at 9/10': len(first18),
    }
    print(out['predictions'], flush=True)
    out['seconds'] = round(time.time() - t0, 1)
    (HERE / 'check_run.json').write_text(json.dumps(out, indent=1, default=list) + '\n')


if __name__ == '__main__':
    main()
