"""Further checks of each depth-two credit that joins the constituents, beyond the frozen independent check.

For each credit (from analysis.json): rebuild the literal stage from the tape; omit each immediate parent's
closing (the depth-one credited old write that paid each operand with half of the causes) and ask whether
the word and its complement come back; and run the archived paid standard's two tests that need no prescribed
parents (the complete-original sibling and four-to-three), as the census's strict sample does.
Run from the repository root:
  .venv/bin/python -B research/TWO-CONSTITUENTS-20261208-001/deep_checks.py
"""
from pathlib import Path
import json
import sys

from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/OWN-OUTPUT-JOINS-20261208-001'))
sys.path.insert(0, str(ROOT / 'research/RANDOM-UPPER-JOIN-20261206-001/alternatives'))
from regrade import nae, lit, independent   # noqa: E402
import same_payer_replay  # noqa: E402,F401  (loads the archived readout module)
R = sys.modules['readout']
V = 94


def allowed(knots, axes, word):
    with Solver(name='m22', bootstrap_with=nae(knots)) as s:
        return s.solve(assumptions=[lit(v, c == '1') for v, c in zip(axes, word)])


def main():
    an = json.loads((HERE / 'analysis.json').read_text())
    out = []
    for t in an['tapes']:
        for d in t['deep_joining_credits']:
            tape = json.loads((HERE / f"tapes/{t['arm']}_s{t['seed']}.json").read_text())
            cen = json.loads((HERE / f"census/{t['arm']}_s{t['seed']}.json").read_text())
            base = [tuple(k) for k in tape['base']]
            upper = [tuple(k) for k, _ in tape['accepted']]
            b = d['birth']
            before, after = base + upper[:b - 1], base + upper[:b]
            word, comp = d['word'], d['word'].translate(str.maketrans('01', '10'))
            causes = set(d['causes'])
            parents = []
            for op in d['operands']:
                cands = [r for r in cen['closings'] if r['free'] == op and r['birth'] < b and set(r['causes']) <= causes]
                for r in cands:
                    idx = len(base) + r['birth'] - 1
                    omitted = [k for i, k in enumerate(after) if i != idx]
                    parents.append({'operand': op, 'parent_birth': r['birth'], 'parent_operands': r['operands'],
                                    'parent_axes': r['axes'], 'parent_causes': r['causes'],
                                    'word_returns': allowed(omitted, d['axes'], word),
                                    'complement_returns': allowed(omitted, d['axes'], comp)})
            sib = all(R.transfer_fixed_original(V, before, after, tuple(d['axes']), w, d['free'])['passes'] for w in (word, comp))
            p, q = d['operands']
            ftt = all(R.four_to_three(V, before, after, (p, q), d['free'], int(w[-1]), {})['passes'] for w in (word, comp))
            rec = {'arm': t['arm'], 'seed': t['seed'], 'birth': b, 'write': list(upper[b - 1]), 'axes': d['axes'], 'word': word,
                   'causes': d['causes'], 'cause_knots': [list(base[i]) for i in d['causes']],
                   'independent': independent(before, upper[b - 1], d['axes'], word, d['causes']),
                   'parents': parents, 'sibling': bool(sib), 'four_to_three': bool(ftt)}
            out.append(rec)
            print(json.dumps(rec), flush=True)
    (HERE / 'deep_checks.json').write_text(json.dumps(out, indent=1) + '\n')


if __name__ == '__main__':
    main()
