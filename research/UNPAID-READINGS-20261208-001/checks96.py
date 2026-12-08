"""Further archived checks of the depth-two join at closed seed 1, birth 96, proposed by the advisor at the close.

1. Four-to-three with the shared original 4 pinned at the word's value (the archive pins the shared original).
2. Each parent cut at a complete original shared with the stage before the write: one complete original at which
   the word has a state before the write and also after it with the parent closing omitted.
3. The panel widened by separator 47: full before, and exactly the four words with the word's or its complement's
   values on the old panel lost after.
4. Parent B's complete-original sibling at its own birth (49), as the census's strict sample would give it.
5. The six births alone: the bare lower plus births 10, 28, 31, 41, 49 and 96, with the same reading: full panel,
   table, each cause and each parent returning the word, four-to-three.
Run from the repository root:
  .venv/bin/python -B research/UNPAID-READINGS-20261208-001/checks96.py
"""
from itertools import product
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/TWO-CONSTITUENTS-20261208-001'))
from deep_checks import R, allowed, independent   # noqa: E402

V = 94
AXES = [3, 4, 5, 51, 72, 110]
WORD = '111111'
CAUSES = [2, 4, 58, 100]
PARENTS = {101: 31, 108: 49}


def main():
    tape = json.loads((ROOT / 'research/TWO-CONSTITUENTS-20261208-001/tapes/closed_s1.json').read_text())
    cen = json.loads((ROOT / 'research/TWO-CONSTITUENTS-20261208-001/census/closed_s1.json').read_text())
    base = [tuple(k) for k in tape['base']]
    upper = [tuple(k) for k, _ in tape['accepted']]
    b = 96
    before, after = base + upper[:b - 1], base + upper[:b]
    comp = WORD.translate(str.maketrans('01', '10'))
    out = {}
    out['four_to_three_pinned_4'] = {w: R.four_to_three(V, before, after, (101, 108), 110, int(w[-1]), {4: int(w[1])})['passes']
                                     for w in (WORD, comp)}
    cut = {}
    for name, pb in PARENTS.items():
        omitted = [k for i, k in enumerate(after) if i != len(base) + pb - 1]
        cut[pb] = {w: R.same_original(V, ((before, R.units(AXES, w)), (omitted, R.units(AXES, w)))) is not None for w in (WORD, comp)}
    out['parent_cut_at_shared_original'] = cut
    wide = AXES[:-1] + [47] + AXES[-1:]
    full = all(allowed(before, wide, ''.join(map(str, bits))) for bits in product((0, 1), repeat=len(wide)))
    lost = sorted(''.join(map(str, bits)) for bits in product((0, 1), repeat=len(wide))
                  if not allowed(after, wide, ''.join(map(str, bits))))
    expect = sorted(w[:5] + x + w[5] for w in (WORD, comp) for x in '01')
    out['separator_47'] = {'full_before': full, 'lost_after': lost, 'exactly_four': lost == expect}
    r49 = next(r for r in cen['closings'] if r['birth'] == 49)
    b49, a49 = base + upper[:48], base + upper[:49]
    out['parent_b_sibling'] = all(R.transfer_fixed_original(V, b49, a49, tuple(r49['axes']), w, r49['free'])['passes']
                                  for w in (r49['word'], r49['word'].translate(str.maketrans('01', '10'))))
    six = [10, 28, 31, 41, 49, 96]
    sub = base + [upper[i - 1] for i in six]
    sb, sa = sub[:-1], sub
    ind = independent(sb, sub[-1], AXES, WORD, CAUSES)
    par = {pb: allowed([k for i, k in enumerate(sa) if i != len(base) + six.index(pb)], AXES, WORD) for pb in PARENTS.values()}
    ftt = {w: R.four_to_three(V, sb, sa, (101, 108), 110, int(w[-1]), {})['passes'] for w in (WORD, comp)}
    out['six_births_alone'] = {'births': six, 'knots': [list(upper[i - 1]) for i in six], 'independent': ind,
                               'parents_return': par, 'four_to_three': ftt}
    (HERE / 'checks96.json').write_text(json.dumps(out, indent=1) + '\n')
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
