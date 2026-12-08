"""Referee R1, item 2 controls: are the referee's own tests discriminating on these joins?

Uses sat_check.py (the referee's code only). For each join: (a) every lower knot that is not one of the four causes is
omitted alone, and the number that also return the word is counted (the causes test means something only if most do
not); (b) the four-copy search for a complete original is run on the stage *after* the write, where it must fail
(the write forbids the operand pair equal to the fixed free name); (c) the panel is checked not full after the write;
(d) the table is recomputed with a second solver (MiniSat 2.2 instead of CaDiCaL).
Run from the repository root:
  prlimit --as=8589934592 -- .venv/bin/python -B research/SPARE-BITS-20261208-001/referee-R1/controls.py
"""
from pathlib import Path
import json
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sat_check as S   # noqa: E402  (the referee's own module)


def main():
    d = json.loads((S.HERE / 'sat_check.json').read_text())
    out = []
    t0 = time.time()
    for j in d['joins']:
        tape, cen, _ = S.load(j['tape'])
        base = [tuple(k) for k in tape['base']]
        upper = [tuple(k) for k, _ in tape['accepted']]
        V, L, b = tape['lower'], len(base), j['birth']
        x, y = j['operands']
        z = j['free']
        rows = json.loads((S.STUDY / 'rows' / f"{j['tape']}.json").read_text())['rows']
        best = next(r['best'] for r in rows if r['birth'] == b)
        axes, word, causes = best['axes'], best['word'], best['causes']
        wd = {v: int(c) for v, c in zip(axes, word)}
        st = S.Stage(base + upper[:b], set(range(L)))
        others = [k for k in range(L) if k not in causes and st.sat(wd, drop={k})]
        st.close()
        after_knots = base + upper[:b]
        four_copy_after = [S.four_copy_original(V, after_knots, x, y, z, int(w[-1])) is None for w in (word, S.comp(word))]
        S.SOLVER = 'minisat22'
        st2 = S.Stage(base + upper[:b], {L + b - 1})
        missing2 = sorted(w for w, fx in S.words(axes) if not st2.sat(fx))
        full2 = all(st2.sat(fx, drop={L + b - 1}) for w, fx in S.words(axes))
        st2.close()
        S.SOLVER = 'cadical153'
        out.append({'tape': j['tape'], 'birth': b, 'lower_knots': L,
                    'non_cause_lower_knots_returning_word': others,
                    'four_copy_fails_after_write': four_copy_after,
                    'panel_not_full_after': len(missing2) > 0,
                    'minisat_table_matches': missing2 == j['missing_after'] and full2 == j['full_before']})
        print(json.dumps(out[-1]), flush=True)
    (S.HERE / 'controls.json').write_text(json.dumps({'seconds': round(time.time() - t0, 1), 'joins': out}, indent=1) + '\n')


if __name__ == '__main__':
    main()
