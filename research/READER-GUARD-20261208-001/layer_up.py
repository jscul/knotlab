"""A join's output one layer up, on the stopped-lower tapes, starting from the joins at old-third chance 1/2.

(a) Depth three. For two joins J, K on one tape (distinct outputs), the joined reading merges their readings (the
    second aligned to force the same value as the first): its panel is the union of their originals, its causes their
    eight lower causes. At two checkpoints (just after the later join, and at the tape's end) the panel's words are
    tested for a state; only if every word has one are writes (zJ, zK, g) tested, for every upper-born g present and
    the next fresh name, with the pairing ladder's six tests (parents: the two joins' own writes). Actual writes
    holding both outputs are listed.
(b) Used as a part. Every later old write holding a join's output with an upper-born name: the join's reading as one
    part, each stored reading of another name of the write as the other, through the ladder's six tests (depth stays two
    under the reader's rule, one plus the shallower part).
Run from the repository root:
  .venv/bin/python -B research/READER-GUARD-20261208-001/layer_up.py
"""
from itertools import product
from pathlib import Path
import glob
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/UNPAID-READINGS-20261208-001'))
import pairings as L   # noqa: E402  (the frozen ladder's climb and readings)
import ladder_v2   # noqa: E402,F401  (full panel checked over every word first)
from guard import Stage, load   # noqa: E402

RUNGS = L.RUNGS


def join_reading(row):
    b = row['best']
    return {'birth': row['birth'], 'free': b['free'], 'values': {o: int(c) for o, c in zip(b['axes'][:-1], b['word'][:-1])},
            'forced': 1 - int(b['word'][-1]), 'causes': b['causes']}


def align(rx, ry):
    if ry['forced'] != rx['forced']:
        ry = {**ry, 'values': {o: 1 - v for o, v in ry['values'].items()}, 'forced': 1 - ry['forced']}
    return ry


def tapes_with_joins():
    out = {}
    for d in ('research/SPARE-BITS-20261208-001/rows', 'research/MISSING-CELLS-20261208-001/rows', 'research/UNPAID-READINGS-20261208-001/rows_v2'):
        for f in sorted(glob.glob(str(ROOT / d / '*.json'))):
            rows = json.loads(Path(f).read_text())
            js = [r for r in rows['rows'] if r['first_failing'] is None and not ('after' in rows['tape'] and r['birth'] == 10)]
            if js:
                out[rows['tape']] = {'census': rows['census'], 'joins': js}
    return out


def main():
    res = {'depth_three': [], 'used_as_part': []}
    for tape, info in tapes_with_joins().items():
        V, base, upper = load(ROOT / tape)
        cen = json.loads((ROOT / info['census']).read_text())
        rows = cen['closings']
        last = len(upper)
        joins = [join_reading(r) for r in info['joins']]
        # (a) depth three on pairs of joins
        for i in range(len(joins)):
            for j in range(i + 1, len(joins)):
                J, K = joins[i], joins[j]
                if J['free'] == K['free']:
                    continue
                K2 = align(J, K)
                rec = {'tape': tape, 'joins': [J['birth'], K['birth']], 'outputs': [J['free'], K['free']]}
                shared = set(J['values']) & set(K2['values'])
                if set(J['causes']) & set(K2['causes']) or any(J['values'][o] != K2['values'][o] for o in shared):
                    rec['result'] = 'incompatible'
                    res['depth_three'].append(rec); continue
                vals = {**J['values'], **K2['values']}
                rec['panel_originals'] = len(vals)
                rec['actual_writes_on_both'] = [i2 + 1 for i2, k in enumerate(upper) if J['free'] in k and K['free'] in k]
                for cp in (max(J['birth'], K['birth']), last):
                    st = Stage(base + upper[:cp])
                    names = sorted(vals)
                    full = all(st.sat(dict(zip(names, bits))) for bits in product((0, 1), repeat=len(names)))
                    word_alive = st.sat({**vals, J['free']: 1 - J['forced'] ^ 1, K['free']: 1 - K2['forced'] ^ 1})
                    st.close()
                    rec[f'checkpoint_{cp}'] = {'full_panel_on_originals': full, 'outputs_forced_alive': word_alive}
                    if not full:
                        continue
                    n = max(max(k) for k in base + upper[:cp]) + 1
                    best = None
                    for g in [*range(V, n), n]:
                        if g in (J['free'], K['free']):
                            continue
                        w = tuple(sorted((J['free'], K['free'], g)))
                        up2 = upper[:cp] + [w]
                        last_rung, r2 = L.climb(V, base, up2, cp + 1, J['free'], K['free'], g, J, K)
                        if best is None or (last_rung and (best[0] is None or RUNGS.index(last_rung) > RUNGS.index(best[0]))):
                            best = (last_rung, r2, g)
                    rec[f'checkpoint_{cp}']['best'] = {'last_rung': best[0], 'g': best[2], 'failed': best[1].get('failed')} if best else None
                res['depth_three'].append(rec)
                print(json.dumps(rec, default=list), flush=True)
        # (b) later old writes holding a join's output
        kinds = {i + 1: k for i, (_, k) in enumerate(json.loads((ROOT / tape).read_text())['accepted'])}
        for J in joins:
            for b in range(J['birth'] + 1, last + 1):
                k = upper[b - 1]
                if J['free'] not in k or kinds[b] != 'old' or sum(v >= V for v in k) < 2:
                    continue
                others = [v for v in k if v != J['free']]
                best = None
                for y in others:
                    if y < V:
                        continue
                    z = next(v for v in others if v != y)
                    for ry in L.readings(rows, y, b):
                        last_rung, r2 = L.climb(V, base, upper, b, J['free'], y, z, J, ry)
                        if best is None or (last_rung and (best[0] is None or RUNGS.index(last_rung) > RUNGS.index(best[0]))):
                            best = (last_rung, r2)
                rec = {'tape': tape, 'join': J['birth'], 'output': J['free'], 'write_birth': b, 'write': list(k),
                       'best_last_rung': best[0] if best else 'no reading of another name', 'failed': best[1].get('failed') if best else None}
                res['used_as_part'].append(rec)
                print(json.dumps(rec), flush=True)
    (HERE / 'layer_up.json').write_text(json.dumps(res, indent=1, default=list) + '\n')


if __name__ == '__main__':
    main()
