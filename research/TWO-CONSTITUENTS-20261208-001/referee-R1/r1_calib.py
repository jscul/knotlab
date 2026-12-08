"""Referee R1, item 4 (calibration): does the archived built join over this lower pass four-to-three and the sibling
at every credit, and are its operand pairs never held before their write?

The credited readings (operands, free name, panel, word) are taken from the frozen closing reader at cap 12, run as a
black box (research/RUNNING-CLOSINGS-20261207-001/reader/closings.py, Census.write), and compared with the authors'
calibration.json.  The tests themselves are the referee's own (r1_deep.py, no authors' code).
Run from the repository root:
  prlimit --as=8589934592 -- .venv/bin/python -B research/TWO-CONSTITUENTS-20261208-001/referee-R1/r1_calib.py
"""
from itertools import product
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
ROOT = STUDY.parents[1]
sys.path.insert(0, str(HERE))
from r1_deep import V, copies, lit, flip, four_to_three, word_lits, one_shot   # noqa: E402  (referee's own)

sys.path.insert(0, str(ROOT / 'research/RUNNING-CLOSINGS-20261207-001/reader'))
from closings import Census   # noqa: E402  (frozen reader, black box)

SRC = ROOT / 'artifacts/FIFTH-JOIN-TAIL-20261206-001C/FIFTH-JOIN-TAIL-20261206-001C-E001_native_modules/depth3.json'


def main():
    d = json.loads(SRC.read_text())
    base = [tuple(sorted(k)) for k in d['lower']]
    upper = [tuple(sorted((*pair, third))) for pair, third, fresh in d['upper']]
    C = Census(d['lower'], V, cap=12)
    rows = []
    for i, (pair, third, fresh) in enumerate(d['upper'], 1):
        r = C.write((*pair, third), fresh)
        if r is None or not r.get('credited'):
            continue
        p, q = r['operands']
        f = r['free']
        before = base + upper[:i - 1]
        after = before + [upper[i - 1]]
        s = int(r['word'][-1])
        ftt = {str(sg): four_to_three(before, after, p, q, f, sg)['passes'] for sg in (s, 1 - s)}
        joint = {str(sg): four_to_three(before, after, p, q, f, sg, joint=True)['passes'] for sg in (s, 1 - s)}
        sib = {}
        for w in (r['word'], flip(r['word'])):
            sw = w[:-1] + flip(w[-1])
            sib[w] = copies([(before, word_lits(r['axes'], w)), (after, word_lits(r['axes'], sw))]) is not None
        held = [list(k) for k in before if p in k and q in k]
        # how the write offers the closing: is the free name born fresh on one operand?
        fb = next((j + 1 for j, k in enumerate(upper[:i - 1]) if f in k and max(k) == f), None)
        rows.append({'write': i, 'knot': list(upper[i - 1]), 'depth': r['depth'], 'operands': [p, q], 'free': f,
                     'axes': r['axes'], 'word': r['word'], 'four_to_three': ftt, 'four_to_three_joint': joint,
                     'sibling': sib, 'pair_held_before': held,
                     'free_born_at': fb, 'free_birth_knot': list(upper[fb - 1]) if fb else None})
        print(json.dumps(rows[-1]), flush=True)
    theirs = json.loads((STUDY / 'calibration.json').read_text())
    same = [(a['write'], a['depth'], a['operands'], a['free'], a['axes'], a['word']) for a in rows] == \
           [(b['write'], b['depth'], b['operands'], b['free'], b['axes'], b['word']) for b in theirs]
    out = {'rows': rows, 'same_readings_as_calibration_json': same,
           'all_pass_four_to_three': all(all(r['four_to_three'].values()) for r in rows),
           'all_pass_sibling': all(all(r['sibling'].values()) for r in rows),
           'any_pair_held_before': any(r['pair_held_before'] for r in rows)}
    (HERE / 'calib.json').write_text(json.dumps(out, indent=1) + '\n')
    print(json.dumps({k: v for k, v in out.items() if k != 'rows'}))


if __name__ == '__main__':
    main()
