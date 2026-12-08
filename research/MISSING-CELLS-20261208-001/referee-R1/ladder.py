"""Referee R1: the pairing ladder rebuilt with referee code, for every row of nominal depth two in one census.

Reads only stored data (the census's credited rows and the tape). Population: credited rows with nominal_depth >= 2.
Readings of a name: earlier credited rows whose free name it is (values on axes[:-1], forcing 1 - word[-1]); the
second reading of a pairing is complemented when it forces the other value. Rungs, in the order of the rerun ladder
(full panel over every word first): compatible, full, table, causes, parents, four_three. Records per pairing the
last rung passed, per row the first rung failed by its furthest pairing, and diagnostics the authors' rows lack.
Run from the repository root:
  prlimit --as=8589934592 -- .venv/bin/python -B research/MISSING-CELLS-20261208-001/referee-R1/ladder.py CENSUS.json OUT.json
"""
from itertools import product
from pathlib import Path
import json
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
from refcore import ROOT, Stage, load_tape, word_lits, flip, omit, one_shot, four_to_three   # noqa: E402

RUNGS = ['compatible', 'full', 'table', 'causes', 'parents', 'four_three']


def readings(closings, name, b):
    out = []
    for r in closings:
        if r['free'] == name and r['birth'] < b:
            assert r['axes'][-1] == r['free']
            out.append({'birth': r['birth'], 'values': {o: int(c) for o, c in zip(r['axes'][:-1], r['word'][:-1])},
                        'forced': 1 - int(r['word'][-1]), 'causes': list(r['causes'])})
    return out


def climb(ctx, x, y, z, rx, ry):
    V, base, before, after, pre, post = ctx
    if ry['forced'] != rx['forced']:
        ry = {**ry, 'values': {o: 1 - v for o, v in ry['values'].items()}, 'forced': 1 - ry['forced']}
    rec = {'operands': [x, y], 'free': z, 'parents': [rx['birth'], ry['birth']]}
    shared = set(rx['values']) & set(ry['values'])
    if set(rx['causes']) & set(ry['causes']) or any(rx['values'][o] != ry['values'][o] for o in shared):
        return None, rec
    vals = {**rx['values'], **ry['values']}
    axes = sorted(vals) + [z]
    word = ''.join(str(vals[o]) for o in sorted(vals)) + str(rx['forced'])
    causes = sorted(set(rx['causes']) | set(ry['causes']))
    rec.update(axes=axes, word=word, causes=causes, z_in_panel=z in vals, operand_in_panel=[x in vals, y in vals])
    words = [''.join(b) for b in product('01', repeat=len(axes))]
    for w in words:
        if not pre.sat(word_lits(axes, w)):
            return 'compatible', rec
    comp = flip(word)
    lost = [w for w in words if not post.sat(word_lits(axes, w))]
    rec['lost'] = lost if len(lost) <= 8 else len(lost)
    if sorted(lost) != sorted({word, comp}):
        return 'full', rec
    wl = word_lits(axes, word)
    ret = {k: one_shot(omit(after, k), wl) for k in causes}
    rec['cause_returns'] = ret
    rec['causes_lower'] = all(k < len(base) for k in causes)
    if not all(ret.values()):
        return 'table', rec
    par = {p: one_shot(omit(after, len(base) + p - 1), wl) for p in rec['parents']}
    rec['parent_returns'] = par
    if not all(par.values()):
        return 'causes', rec
    ftt = [four_to_three(V, before, after, x, y, z, int(w[-1])) for w in (word, comp)]
    rec['ftt'] = [t['passes'] for t in ftt]
    if not all(rec['ftt']):
        return 'parents', rec
    return 'four_three', rec


def run(census_path, tape_path=None):
    c = json.loads((ROOT / census_path).read_text())
    V, base, upper, _ = load_tape(tape_path or c['tape'])
    closings = c['closings']
    out = []
    for r in closings:
        if r['nominal_depth'] < 2:
            continue
        b = r['birth']
        write = list(upper[b - 1])
        assert sorted(write) == sorted(r['operands'] + [r['free']])
        before, after = base + upper[:b - 1], base + upper[:b]
        pre, post = Stage(before), Stage(after)
        ctx = (V, base, before, after, pre, post)
        by = {k: 0 for k in RUNGS + ['none']}
        best, best_rec, n, paid, near, zdup = -1, None, 0, [], [], 0
        for x, y in ((write[0], write[1]), (write[0], write[2]), (write[1], write[2])):
            z = next(v for v in write if v not in (x, y))
            for rx in readings(closings, x, b):
                for ry in readings(closings, y, b):
                    n += 1
                    last, rec = climb(ctx, x, y, z, rx, ry)
                    by[last or 'none'] += 1
                    k = -1 if last is None else RUNGS.index(last)
                    if k > best:
                        best, best_rec = k, {**rec, 'last': last}
                    if last == 'four_three':
                        paid.append(rec)
                    if last == 'parents':
                        near.append(rec)
                    zdup += bool(rec.get('z_in_panel') or any(rec.get('operand_in_panel', [])))
        pre.close(); post.close()
        if n == 0:
            ff = 'no_pairing'
        elif best == len(RUNGS) - 1:
            ff = None
        else:
            ff = RUNGS[best + 1]
        p_, q_ = r['operands']
        out.append({'birth': b, 'write': write, 'reader_depth': r['depth'], 'reader_operands': r['operands'],
                    'pairings': n, 'by_pairing': by, 'first_failing': ff, 'best': best_rec, 'paid': paid, 'near': near,
                    'pairings_with_write_name_in_panel': zdup})
    return {'census': census_path, 'tape': tape_path or c['tape'], 'lower': V, 'rows': out}


if __name__ == '__main__':
    t0 = time.time()
    res = run(sys.argv[1])
    res['seconds'] = round(time.time() - t0, 1)
    Path(sys.argv[2]).write_text(json.dumps(res, indent=1) + '\n')
    print(sys.argv[1], len(res['rows']), res['seconds'])
