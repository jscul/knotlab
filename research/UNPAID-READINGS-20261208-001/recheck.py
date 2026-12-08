"""Independent recheck of each paid candidate, with code that shares nothing with pairings.py or its helpers.

Its own not-all-equal encoding and Glucose solver (pysat). For the candidate (write, axes, word, causes, parents):
the panel has every word before the write; after it exactly the word and its complement are missing; omitting each
lower cause alone, or either parent's closing alone, brings the word back; and four-to-three, encoded as four copies
of the stage before the write that share every original and differ in all other names, with the operand pair taking
its four values and the free name fixed, followed by the after-stage check at the shared original found.
Run from the repository root:
  .venv/bin/python -B research/UNPAID-READINGS-20261208-001/recheck.py
"""
from itertools import product
from pathlib import Path
import json
import glob

from pysat.solvers import Glucose4

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def clauses(knots, shift=None):
    s = shift or (lambda v: v + 1)
    out = []
    for k in knots:
        out.append([s(v) for v in k])
        out.append([-s(v) for v in k])
    return out


def sat(knots, fixed):
    with Glucose4(bootstrap_with=clauses(knots)) as g:
        return g.solve(assumptions=[(v + 1) if b else -(v + 1) for v, b in fixed.items()])


def four_to_three(V, before, after, x, y, z, sign):
    top = max(max(k) for k in before) + 1
    cls, models = [], []
    for c, (a, b) in enumerate(product((0, 1), repeat=2)):
        sh = (lambda v, c=c: v + 1 if v < V else v + 1 + c * top)
        cls += clauses(before, sh)
        for v, val in ((x, a), (y, b), (z, sign)):
            cls.append([sh(v) if val else -sh(v)])
    with Glucose4(bootstrap_with=cls) as g:
        if not g.solve():
            return {'passes': False, 'reason': 'no shared original gives all four values before'}
        m = set(g.get_model())
    orig = {v: (v + 1) in m for v in range(V)}
    pre = {f'{a}{b}': sat(before, {**orig, x: a, y: b, z: sign}) for a, b in product((0, 1), repeat=2)}
    post = {f'{a}{b}': sat(after, {**orig, x: a, y: b, z: sign}) for a, b in product((0, 1), repeat=2)}
    return {'passes': all(pre.values()) and {w for w, s in post.items() if s} == set(pre) - {f'{sign}{sign}'},
            'before': pre, 'after': post}


def main():
    out = []
    for f in sorted(glob.glob(str(HERE / 'rows/*.json'))):
        d = json.loads(Path(f).read_text())
        tape = json.loads((ROOT / d['tape']).read_text())
        V = d['lower']
        if tape.get('base'):
            base = [tuple(k) for k in tape['base']]
        else:
            import sys
            sys.path.insert(0, str(ROOT / 'research/SUBSTITUTE-UPPER-THIRDS-20261206-001/dilution'))
            from sim import lower   # the stopped lower, as the census read it
            base = [tuple(k) for k in lower(V)]
        upper = [tuple(t) for t, _ in tape['accepted']]
        for r in d['rows']:
            if r['first_failing'] is not None or r['birth'] == 10:
                continue   # paid candidates only; the built joins at birth 10 are the controls
            c = r['best']
            b = r['birth']
            before, after = base + upper[:b - 1], base + upper[:b]
            axes, word = c['axes'], c['word']
            full = all(sat(before, dict(zip(axes, bits))) for bits in product((0, 1), repeat=len(axes)))
            missing = sorted(''.join(map(str, bits)) for bits in product((0, 1), repeat=len(axes))
                             if not sat(after, dict(zip(axes, bits))))
            comp = word.translate(str.maketrans('01', '10'))
            wd = {v: int(ch) for v, ch in zip(axes, word)}
            cause_returns = {k: sat([kn for i, kn in enumerate(after) if i != k], wd) for k in c['causes']}
            parent_returns = {pb: sat([kn for i, kn in enumerate(after) if i != len(base) + pb - 1], wd) for pb in c['parents']}
            x, y = c['operands']
            ftt = [four_to_three(V, before, after, x, y, c['free'], int(w[-1])) for w in (word, comp)]
            rec = {'file': Path(f).name, 'birth': b, 'write': r['write'], 'axes': axes, 'word': word, 'causes': c['causes'],
                   'parents': c['parents'], 'full_before': full, 'missing_after': missing,
                   'exactly_word_and_complement': missing == sorted([word, comp]), 'cause_returns': cause_returns,
                   'parent_returns': parent_returns, 'four_to_three': ftt,
                   'passes': full and missing == sorted([word, comp]) and all(cause_returns.values())
                   and all(parent_returns.values()) and all(t['passes'] for t in ftt)}
            out.append(rec)
            print(json.dumps(rec), flush=True)
    (HERE / 'recheck.json').write_text(json.dumps(out, indent=1) + '\n')


if __name__ == '__main__':
    main()
