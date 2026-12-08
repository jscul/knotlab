"""Part-by-part guard for every reported depth-two item: the reader's depth-two credits and the ladder-paid joins.

Each item is a write (x, y, z) read on a panel of originals plus z, with a lost word and four lower causes. Its two
parts are the earlier closings whose output is x or y and whose omission alone brings the word back (the parents).
For each parent closing (a, b, out) at birth p the guard requires, deriving everything from the item itself:
  direct    neither a nor b is a measured name of the panel (an operand read directly has no lower cause);
  forced    with the panel's originals at the word's values, a and b are forced on the stage before the write;
  causes    each of a and b has at least one of the item's lower causes whose omission alone unforces it, and the
            two parents' cause sets are disjoint, two a side;
  at birth  the least set O of panel originals forcing a and b on the stage before birth p exists, and the word on
            O and out is a full panel before p and loses exactly the word and its complement at p.
Uses its own encoding and Glucose (pysat). Run from the repository root:
  .venv/bin/python -B research/READER-GUARD-20261208-001/guard.py
"""
from itertools import product
from pathlib import Path
import glob
import json
import sys

from pysat.solvers import Glucose4

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def clauses(knots):
    out = []
    for k in knots:
        out.append([v + 1 for v in k])
        out.append([-(v + 1) for v in k])
    return out


class Stage:
    def __init__(self, knots):
        self.s = Glucose4(bootstrap_with=clauses(knots))

    def sat(self, fixed):
        return self.s.solve(assumptions=[(v + 1) if b else -(v + 1) for v, b in fixed.items()])

    def forced(self, fixed, v):
        """The value v is forced to under fixed, or None when both values are allowed (or neither)."""
        z, o = self.sat({**fixed, v: 0}), self.sat({**fixed, v: 1})
        return None if z == o else (1 if o else 0)

    def close(self):
        self.s.delete()


def load(tape_path):
    t = json.loads(Path(tape_path).read_text())
    if t.get('base'):
        base = [tuple(k) for k in t['base']]
    else:
        sys.path.insert(0, str(ROOT / 'research/SUBSTITUTE-UPPER-THIRDS-20261206-001/dilution'))
        from sim import lower
        base = [tuple(k) for k in lower(t['lower'])]
    return t['lower'], base, [tuple(k) for k, _ in t['accepted']]


def guard(V, base, upper, closings, b, axes, word, causes, operands, free, parents=None):
    vals = dict(zip(axes, map(int, word)))
    panel = [o for o in axes if o < V]
    fixed = {o: vals[o] for o in panel}
    before = base + upper[:b - 1]
    after = base + upper[:b]
    res = {'birth': b, 'operands': list(operands), 'free': free, 'axes': axes, 'word': word, 'causes': causes}
    if parents is None:   # the necessary earlier closings with an operand as output
        parents = []
        for r in closings:
            if r['free'] in operands and r['birth'] < b:
                st = Stage([k for i, k in enumerate(after) if i != len(base) + r['birth'] - 1])
                if st.sat(vals):
                    parents.append(r['birth'])
                st.close()
    res['parents'] = parents
    per = {x: [p for p in parents if x in upper[p - 1]] for x in operands}
    if any(len(v) != 1 for v in per.values()):
        res.update(valid=False, reason='necessary closings per operand: ' + ', '.join(f'{x}: {len(v)}' for x, v in per.items()))
        return res
    pre = Stage(before)
    sides = []
    for p in parents:
        knot = upper[p - 1]
        out = next(v for v in knot if v in operands)
        a, c = [v for v in knot if v != out]
        side = {'parent_birth': p, 'knot': list(knot), 'output': out, 'operands': [a, c]}
        if a in vals or c in vals:
            side.update(valid=False, reason='an operand of the parent is read directly on the panel')
            sides.append(side); continue
        fa, fc = pre.forced(fixed, a), pre.forced(fixed, c)
        if fa is None or fc is None or fa != fc:
            side.update(valid=False, reason='the parent operands are not forced equal by the panel')
            sides.append(side); continue
        ca, cc = [], []
        for k in causes:
            st = Stage([kn for i, kn in enumerate(before) if i != k])
            if st.forced(fixed, a) is None:
                ca.append(k)
            if st.forced(fixed, c) is None:
                cc.append(k)
            st.close()
        side.update(causes_a=ca, causes_c=cc)
        if not ca or not cc:
            side.update(valid=False, reason='an operand of the parent has no lower cause of its own')
            sides.append(side); continue
        # least set of panel originals forcing a and c before the parent's birth
        sp = Stage(base + upper[:p - 1])
        O = list(panel)
        if sp.forced({o: vals[o] for o in O}, a) != fa or sp.forced({o: vals[o] for o in O}, c) != fc:
            side.update(valid=False, reason='the panel does not force the parent operands before its birth')
            sp.close(); sides.append(side); continue
        for o in list(O):
            trial = [x for x in O if x != o]
            fx = {x: vals[x] for x in trial}
            if sp.forced(fx, a) == fa and sp.forced(fx, c) == fc:
                O = trial
        sp.close()
        w = {o: vals[o] for o in O}
        w[out] = fa   # the lost word: out equal to both operands
        names = sorted(w)
        bp, ap = Stage(base + upper[:p - 1]), Stage(base + upper[:p])
        full = all(bp.sat(dict(zip(names, bits))) for bits in product((0, 1), repeat=len(names)))
        lost = sorted(''.join(map(str, bits)) for bits in product((0, 1), repeat=len(names)) if not ap.sat(dict(zip(names, bits))))
        bp.close(); ap.close()
        target = ''.join(str(w[n]) for n in names)
        compw = target.translate(str.maketrans('01', '10'))
        side.update(part_panel=O, part_word=target, part_full_before=full, part_lost=lost,
                    valid=full and lost == sorted([target, compw]),
                    reason=None if full and lost == sorted([target, compw]) else 'the part is not an exact lost word at its birth')
        sides.append(side)
    pre.close()
    res['sides'] = sides
    ok = len(sides) == 2 and all(s.get('valid') for s in sides)
    if ok:
        c1 = set(sides[0]['causes_a']) | set(sides[0]['causes_c'])
        c2 = set(sides[1]['causes_a']) | set(sides[1]['causes_c'])
        if c1 & c2 or len(c1) < 2 or len(c2) < 2:
            ok = False
            res['reason'] = 'the sides share a cause or have fewer than two each'
    res['valid'] = ok
    if not ok and 'reason' not in res:
        res['reason'] = next((s['reason'] for s in sides if not s.get('valid')), 'unknown')
    return res


def items():
    """Every reader credit at depth two or more in the stored censuses, and every ladder-paid join."""
    out = []
    studies = ['RUNNING-CLOSINGS-20261207-001', 'NEIGHBOUR-THIRD-20261208-001', 'TWO-CONSTITUENTS-20261208-001',
               'MISSING-CELLS-20261208-001', 'SPARE-BITS-20261208-001', 'ONE-LAW-CHANCE-20261208-001']
    for s in studies:
        for f in sorted(glob.glob(str(ROOT / 'research' / s / 'census/*.json'))):
            c = json.loads(Path(f).read_text())
            if 'closings' not in c:
                continue
            for r in c['closings']:
                if r['depth'] >= 2:
                    out.append({'kind': 'reader credit', 'study': s, 'census': str(Path(f).relative_to(ROOT)), 'tape': c['tape'],
                                'birth': r['birth'], 'row': r})
    for d in ['research/UNPAID-READINGS-20261208-001/rows_v2', 'research/MISSING-CELLS-20261208-001/rows',
              'research/SPARE-BITS-20261208-001/rows', 'research/ONE-LAW-CHANCE-20261208-001/rows']:
        for f in sorted(glob.glob(str(ROOT / d / '*.json'))):
            rows = json.loads(Path(f).read_text())
            for r in rows['rows']:
                if r['first_failing'] is None:
                    out.append({'kind': 'ladder join', 'study': d.split('/')[1], 'census': rows['census'], 'tape': rows['tape'],
                                'birth': r['birth'], 'best': r['best']})
    return out


def main():
    results = []
    for it in items():
        V, base, upper = load(ROOT / it['tape'])
        cen = json.loads((ROOT / it['census']).read_text())
        if it['kind'] == 'reader credit':
            r = it['row']
            g = guard(V, base, upper, cen['closings'], r['birth'], r['axes'], r['word'], r['causes'], r['operands'], r['free'])
        else:
            bst = it['best']
            g = guard(V, base, upper, cen['closings'], it['birth'], bst['axes'], bst['word'], bst['causes'], bst['operands'],
                      bst['free'], parents=bst['parents'])
        rec = {'kind': it['kind'], 'study': it['study'], 'tape': it['tape'], **g}
        results.append(rec)
        print(json.dumps({k: rec[k] for k in ('kind', 'study', 'tape', 'birth', 'valid')} | {'reason': rec.get('reason')}), flush=True)
    (HERE / 'guard.json').write_text(json.dumps(results, indent=1, default=list) + '\n')


if __name__ == '__main__':
    main()
