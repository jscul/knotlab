"""The reader's own depth-two credit on the one-law histories (chance 1/2, seed 5, birth 545), which the pairing ladder
classes lower because its parts' readings are not the stored ones: rechecked with the separate code of the pairing study
(its own encoding and solver) and the complete-original sibling. The parents are the closings whose omission returns
the word (births 172 and 205). Run from the repository root:
  .venv/bin/python -B research/ONE-LAW-CHANCE-20261208-001/check_reader_join.py
"""
from itertools import product
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/UNPAID-READINGS-20261208-001'))
sys.path.insert(0, str(ROOT / 'research/TWO-CONSTITUENTS-20261208-001'))
import recheck as RC   # noqa: E402
from deep_checks import R   # noqa: E402


def main():
    cen = json.loads((HERE / 'census/A_c0.5_s5.json').read_text())
    tape = json.loads((HERE / 'tapes/A_c0.5_s5.json').read_text())
    base = [tuple(k) for k in tape['base']]
    upper = [tuple(k) for k, _ in tape['accepted']]
    V = tape['lower']
    r = next(x for x in cen['closings'] if x['birth'] == 545)
    b, axes, word, causes, parents = r['birth'], r['axes'], r['word'], r['causes'], [172, 205]
    before, after = base + upper[:b - 1], base + upper[:b]
    comp = word.translate(str.maketrans('01', '10'))
    full = all(RC.sat(before, dict(zip(axes, bits))) for bits in product((0, 1), repeat=len(axes)))
    missing = sorted(''.join(map(str, bits)) for bits in product((0, 1), repeat=len(axes)) if not RC.sat(after, dict(zip(axes, bits))))
    wd = {v: int(c) for v, c in zip(axes, word)}
    cause_returns = {k: RC.sat([kn for i, kn in enumerate(after) if i != k], wd) for k in causes}
    parent_returns = {p: RC.sat([kn for i, kn in enumerate(after) if i != len(base) + p - 1], wd) for p in parents}
    x, y = r['operands']
    ftt = [RC.four_to_three(V, before, after, x, y, r['free'], int(w[-1])) for w in (word, comp)]
    sib = all(R.transfer_fixed_original(V, before, after, tuple(axes), w, r['free'])['passes'] for w in (word, comp))
    held = [list(k) for k in before if x in k and y in k]
    out = {'tape': 'A_c0.5_s5', 'birth': b, 'write': list(upper[b - 1]), 'operands': [x, y], 'free': r['free'], 'axes': axes,
           'word': word, 'causes': causes, 'parents': parents, 'full_before': full, 'missing_after': missing,
           'exactly_word_and_complement': missing == sorted([word, comp]), 'cause_returns': cause_returns,
           'parent_returns': parent_returns, 'four_to_three': [t['passes'] for t in ftt], 'sibling': sib, 'pair_held_before': held,
           'passes': full and missing == sorted([word, comp]) and all(cause_returns.values()) and all(parent_returns.values())
           and all(t['passes'] for t in ftt)}
    (HERE / 'reader_join.json').write_text(json.dumps(out, indent=1) + '\n')
    print(json.dumps(out))


if __name__ == '__main__':
    main()
