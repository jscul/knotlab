"""The advisor's checks at the close of the planting study (2026-12-08).

1. On the four plantings where both intended parts are credited: does the joined reading J (each part's credited reading,
   set so both outputs are equal) already force the centre m before the last close (no state with m opposite to them)?
2. On the same four: the complete-original sibling of the intended word (J with m at the parts' value) at the last close.
3. On the two plantings the reader credits at depth two: each part's own closing omitted (the births whose free names are
   the credit's operands), the word returning at a complete original shared with the stage before.
Run from the repository root: .venv/bin/python -B research/PLANT-WEAVE-JOIN-20261208-001/checks_after_review.py
"""
from pathlib import Path
import json
import sys

from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / 'research/RANDOM-UPPER-JOIN-20261206-001/alternatives'))
import plant  # noqa: E402
import same_payer_replay  # noqa: E402,F401
R = sys.modules['readout']


def nae(knots):
    return [[sg * (v + 1) for v in k] for k in knots for sg in (1, -1)]


def lit(v, b):
    return (v + 1) if b else -(v + 1)


def reading(c, s):
    """A credit's measured originals set so its free name takes value s (the reading forces the opposite of the last letter)."""
    bit = 1 - int(c['word'][-1])
    return {o: (int(b) if bit == s else 1 - int(b)) for o, b in zip(c['axes'][:-1], c['word'][:-1])}


def main():
    out = {'both_parts': [], 'depth_two_cuts': []}
    for f in sorted(HERE.glob('plant_s*_n*.json')):
        d = json.loads(f.read_text())
        base = plant.prefix_at(plant.sample(d['seed']), d['names'])
        for r in d['results']:
            if r['illegal_birth'] is not None:
                continue
            seq = [tuple(t) for t in r['births']]
            cr = r['credits']
            before, after = list(base) + seq[:7], list(base) + seq[:8]
            m = seq[0][2] if seq[0][2] >= d['names'] else max(seq[0])
            if cr[5] and cr[5]['credited'] and cr[6] and cr[6]['credited']:
                s = 0
                J = dict(reading(cr[5], s))
                clash = any(J.get(o, b) != b for o, b in reading(cr[6], s).items())
                J.update(reading(cr[6], s))
                with Solver(name='m22', bootstrap_with=nae(before)) as sol:
                    allows_m_opposite = sol.solve(assumptions=[lit(o, b) for o, b in J.items()] + [lit(m, 1 - s)])
                    allows_m_same = sol.solve(assumptions=[lit(o, b) for o, b in J.items()] + [lit(m, s)])
                axes = sorted(J) + [m]
                word = ''.join(str(J[o]) for o in sorted(J)) + str(s)
                sib = R.transfer_fixed_original(d['names'], before, after, tuple(axes), word, m)['passes']
                out['both_parts'].append({'file': f.name, 'stretch': r['stretch'], 'clash': clash,
                                          'J_allows_m_opposite_before': allows_m_opposite, 'J_allows_m_equal_before': allows_m_same,
                                          'sibling_of_intended_word': sib})
            c8 = cr[7]
            if c8 and c8['credited'] and c8['depth'] == 2:
                word, comp = c8['word'], c8['word'].translate(str.maketrans('01', '10'))
                cuts = {}
                for op in c8['operands']:
                    births = [i for i, c in enumerate(cr[:7], 1) if c and c['credited'] and c['free'] == op]
                    for bi in births:
                        omitted = [k for i, k in enumerate(after) if i != len(base) + bi - 1]
                        cuts[bi] = {w: R.same_original(d['names'], ((before, R.units(c8['axes'], w)),
                                                                     (omitted, R.units(c8['axes'], w)))) is not None for w in (word, comp)}
                out['depth_two_cuts'].append({'file': f.name, 'stretch': r['stretch'], 'operands': c8['operands'], 'cuts': cuts})
    (HERE / 'checks_after_review.json').write_text(json.dumps(out, indent=1, default=list) + '\n')
    print(json.dumps(out, indent=1, default=list))


if __name__ == '__main__':
    main()
