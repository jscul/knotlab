"""Referee R1: independent recheck of layer_up.json (no import of the authors' modules).

(a) Depth three: for every pair of ladder joins on one tape (distinct outputs), merge the two joins' stored
    readings (second aligned to force the first's value), and test on my own stage: is the merged originals panel
    full at the later join and at the tape's end; is the merged word itself alive; and, as a probe beyond the
    record, do greedy minimal subsets of the merged originals that force both outputs give a full panel.
(b) Used as a part: for every later old write holding a join's output with another upper-born name y, pair the
    join's reading with every stored census reading of y before the write and climb the first two rungs
    (compatible: no shared cause, agreement on shared originals; full: merged panel + third name full before the
    write). Report the furthest rung, to compare with layer_up.json.
Usage (repository root):
  prlimit --as=8589934592 -- .venv/bin/python -B research/READER-GUARD-20261208-001/referee-R1/layercheck.py OUT.json
"""
from itertools import product
from pathlib import Path
import glob
import json
import random
import sys

from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


class Tape:
    def __init__(self, rel):
        t = json.loads((ROOT / rel).read_text())
        self.V = t['lower']
        self.base = [tuple(k) for k in t['base']]
        self.upper = [tuple(k) for k, _ in t['accepted']]
        self.kind = [kd for _, kd in t['accepted']]
        self.NB = len(self.base)
        knots = self.base + self.upper
        self.sel0 = max(max(k) for k in knots) + 2
        self.s = Solver(name='minisat22')
        for i, (a, b, c) in enumerate(knots):
            g = self.sel0 + i
            self.s.add_clause([a + 1, b + 1, c + 1, -g])
            self.s.add_clause([-(a + 1), -(b + 1), -(c + 1), -g])

    def sat(self, n_upper, fixed):
        assume = [self.sel0 + i for i in range(self.NB + n_upper)]
        assume += [(v + 1) if bit else -(v + 1) for v, bit in fixed.items()]
        return self.s.solve(assumptions=assume)

    def first_dead(self, n_upper, names):
        for bits in product((0, 1), repeat=len(names)):
            f = dict(zip(names, bits))
            if not self.sat(n_upper, f):
                return ''.join(map(str, bits))
        return None

    def forced(self, n_upper, fixed, v):
        z, o = self.sat(n_upper, {**fixed, v: 0}), self.sat(n_upper, {**fixed, v: 1})
        return None if z == o else (1 if o else 0)


def reading_from_best(birth, best):
    return {'birth': birth, 'free': best['free'], 'causes': list(best['causes']),
            'values': {o: int(c) for o, c in zip(best['axes'][:-1], best['word'][:-1])}, 'forced': 1 - int(best['word'][-1])}


def reading_from_census(r):
    return {'birth': r['birth'], 'free': r['free'], 'causes': list(r['causes']),
            'values': {o: int(c) for o, c in zip(r['axes'][:-1], r['word'][:-1])}, 'forced': 1 - int(r['word'][-1])}


def aligned(rx, ry):
    if ry['forced'] == rx['forced']:
        return ry
    return {**ry, 'values': {o: 1 - v for o, v in ry['values'].items()}, 'forced': 1 - ry['forced']}


def joins_by_tape():
    out = {}
    for d in ('research/SPARE-BITS-20261208-001/rows', 'research/MISSING-CELLS-20261208-001/rows',
              'research/UNPAID-READINGS-20261208-001/rows_v2'):
        for f in sorted(glob.glob(str(ROOT / d / '*.json'))):
            rows = json.loads(Path(f).read_text())
            js = [r for r in rows['rows'] if r['first_failing'] is None and not ('after' in rows['tape'] and r['birth'] == 10)]
            if js:
                assert rows['tape'] not in out
                out[rows['tape']] = {'census': rows['census'], 'joins': [reading_from_best(r['birth'], r['best']) for r in js]}
    return out


def main():
    res = {'depth_three': [], 'used_as_part': []}
    rnd = random.Random(20261208)
    for tape, info in joins_by_tape().items():
        T = Tape(tape)
        cen = json.loads((ROOT / info['census']).read_text())
        J = info['joins']
        last = len(T.upper)
        for i in range(len(J)):
            for j in range(i + 1, len(J)):
                A, B = J[i], J[j]
                if A['free'] == B['free']:
                    continue
                B2 = aligned(A, B)
                rec = {'tape': tape, 'joins': [A['birth'], B['birth']], 'outputs': [A['free'], B['free']]}
                shared = set(A['values']) & set(B2['values'])
                clash = [o for o in shared if A['values'][o] != B2['values'][o]]
                common_causes = sorted(set(A['causes']) & set(B2['causes']))
                rec.update(clash=clash, common_causes=common_causes)
                if clash or common_causes:
                    rec['result'] = 'incompatible'
                    res['depth_three'].append(rec)
                    print(json.dumps(rec), flush=True)
                    continue
                vals = {**A['values'], **B2['values']}
                names = sorted(vals)
                rec['panel_originals'] = len(names)
                for cp in (max(A['birth'], B['birth']), last):
                    d = {'first_dead_word': T.first_dead(cp, names), 'merged_word_alive': T.sat(cp, vals)}
                    if d['merged_word_alive']:
                        d['outputs_forced'] = [T.forced(cp, vals, A['free']), T.forced(cp, vals, B['free'])]
                    rec[f'checkpoint_{cp}'] = d
                # probe: greedy minimal sub-panels forcing both outputs at the later join (only if the word is alive)
                cp = max(A['birth'], B['birth'])
                if rec[f'checkpoint_{cp}']['merged_word_alive']:
                    want = (A['forced'], B2['forced'])
                    probes = []
                    for trial in range(6):
                        order = names[:]
                        rnd.shuffle(order)
                        O = list(order)
                        if (T.forced(cp, vals, A['free']), T.forced(cp, vals, B['free'])) != want:
                            break
                        for o in order:
                            t2 = [x for x in O if x != o]
                            fx = {x: vals[x] for x in t2}
                            if (T.forced(cp, fx, A['free']), T.forced(cp, fx, B['free'])) == want:
                                O = t2
                        probes.append({'O': sorted(O), 'full': T.first_dead(cp, sorted(O)) is None})
                    rec['subpanel_probe'] = probes
                res['depth_three'].append(rec)
                print(json.dumps(rec), flush=True)
        # (b) used as a part
        rows = cen['closings']
        for A in J:
            for b in range(A['birth'] + 1, last + 1):
                k = T.upper[b - 1]
                if A['free'] not in k or T.kind[b - 1] != 'old' or sum(v >= T.V for v in k) < 2:
                    continue
                others = [v for v in k if v != A['free']]
                best, n_pair, why = None, 0, []
                for y in others:
                    if y < T.V:
                        continue
                    z = next(v for v in others if v != y)
                    for r in rows:
                        if r['free'] != y or r['birth'] >= b:
                            continue
                        ry = aligned(A, reading_from_census(r))
                        n_pair += 1
                        shared = set(A['values']) & set(ry['values'])
                        if set(A['causes']) & set(ry['causes']) or any(A['values'][o] != ry['values'][o] for o in shared):
                            rung = None
                        else:
                            vals = {**A['values'], **ry['values']}
                            axes = sorted(vals) + [z]
                            full = T.first_dead(b - 1, axes) is None
                            rung = 'full' if full else 'compatible'
                            if full:
                                why.append({'y': y, 'reading': r['birth'], 'axes': axes})
                        order = [None, 'compatible', 'full']
                        if best is None or order.index(rung) > order.index(best):
                            best = rung
                rec = {'tape': tape, 'join': A['birth'], 'output': A['free'], 'write_birth': b, 'write': list(k),
                       'pairings': n_pair, 'furthest': 'no reading of another name' if n_pair == 0 else best,
                       'full_pairings': why[:3]}
                res['used_as_part'].append(rec)
                print(json.dumps(rec), flush=True)
        T.s.delete()
    Path(sys.argv[1]).write_text(json.dumps(res, indent=1) + '\n')


if __name__ == '__main__':
    main()
