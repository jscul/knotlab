"""Referee R1, check 7: the negative control recomputed on every recorded positive pin with the referee's code. Forced
names come from the referee's own forced space; the stage is cut to the knots holding a forced name; the extra dimension
of the cut stage under the same pin must be 0. Also records how many knots the cut keeps.
Run from the repository root:
  prlimit --as=8589934592 .venv/bin/python -B research/PINNED-PARITY-20261209-001/referee-R1/check7_negctrl.py
"""
from collections import Counter
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rcore as R  # noqa: E402

OUTDIR = HERE.parent / 'out'


def main():
    res = Counter()
    nonzero = []
    kept = []
    for f in sorted(OUTDIR.glob('*_r200.json')):
        h = f.name.split('_r')[0]
        stage = R.prefix_at(R.knot_list(h), 200)
        st = R.Stage(stage)
        PS = R.PoolSolver(st, random.Random(f'pool:{h}'))
        for r in json.loads(f.read_text())['rows']:
            a, b = r['pin']
            pin = [(a, 0), (b, 0 if r['kind'] == 'eq' else 1)]
            V, _ = PS.forced_space(pin)
            forced = {st.names[i] for i in R.analyse(V, st.n)['forced']}
            keep = [k for k in stage if set(k) & forced]
            kept.append(len(keep))
            Q = R.Stage(keep)
            V2, _ = R.forced_space(Q, pin, random.Random(7))
            e = R.analyse(V2, Q.n)['extra']
            Q.close()
            res['pins'] += 1
            res['extra 0'] += e == 0
            if e:
                nonzero.append([h, a, b, r['kind'], e])
        PS.close(); st.close()
    out = {'counts': dict(res), 'nonzero': nonzero, 'knots kept: min, median, max': [min(kept), sorted(kept)[len(kept) // 2], max(kept)]}
    (HERE / 'check7_negctrl.json').write_text(json.dumps(out, indent=1) + '\n')
    print(json.dumps(out))


if __name__ == '__main__':
    main()
