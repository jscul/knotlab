"""Referee check of the planted second closing with own SAT code (imports nothing of the author's).

For each (seed, cut) of reader/planted.json: stage = lower + after-ten tape births before the cut + a fresh
g on (49, 53); write (49, 52, g). On the archived depth-two reading (panel 3, 4, 7, 13, 19, 21, g, word
1101000 and its complement, as the archived join at birth 10 reads it), report: is the word allowed before,
lost after, the table (full before; words lost after), and whether each archived cause (lower knots 2, 5,
14, 15) returns the word. Also checks the archived join itself at birth 10 on the same tapes.
Run from the repository root:
  prlimit --as=8589934592 -- .venv/bin/python -B research/RUNNING-CLOSINGS-20261207-001/referee-R1/planted_check.py
"""
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from stage import Stage, load_base47, load_tape, L  # noqa: E402

AX = [3, 4, 7, 13, 19, 21]
WORD = '1101000'
CAUSES = [2, 5, 14, 15]


def grade(st, axes):
    lits = [L(v, int(b)) for v, b in zip(axes, WORD)]
    comp = ''.join('1' if c == '0' else '0' for c in WORD)
    full, lost = st.table(axes, WORD)
    return {'allowed_before': bool(st.sat(lits, after=False)), 'lost_after': not st.sat(lits, after=True),
            'full_before': full, 'n_lost_after': len(lost), 'exact': full and sorted(lost) == sorted([WORD, comp]),
            'causes_return': {k: bool(st.sat(lits, after=True, drop=k)) for k in CAUSES}}


def main():
    base = load_base47()
    rows = []
    for seed, cuts in [(7, (11, 104, 511)), (8, (11, 57)), (4, (11, 94))]:
        acc = load_tape(f'after10_s{seed}')
        assert acc[9][0] == (49, 52, 53) and not acc[9][1]
        st = Stage(base, acc, 10)
        rows.append({'seed': seed, 'case': 'archived join at birth 10', **grade(st, AX + [53])})
        st.close()
        for cut in cuts:
            g = 47 + sum(1 for _, fr in acc[:cut - 1] if fr)
            st = Stage(base, acc, cut, extra_before=[(49, 53, g)], write=(49, 52, g))
            rows.append({'seed': seed, 'case': f'planted before birth {cut}', 'g': g, **grade(st, AX + [g])})
            st.close()
        for r in rows[-len(cuts) - 1:]:
            print(json.dumps(r), flush=True)
    (HERE / 'planted_check.json').write_text(json.dumps(rows, indent=1) + '\n')


if __name__ == '__main__':
    main()
