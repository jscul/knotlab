"""Does the native kind last? The 219 native five-name sets (read at name 200) re-read at names 400 and 600.

For each set, on its stored history at read 400 and read 600 (the stage just before that name is born), its allowed words
are read by SAT: still exactly its 24 (the kind, every part free), or fewer (more missed words; a wider fact). Missing words
only grow along a history, so a set that keeps 24 words at 600 kept them throughout.
Run from the repository root:
  .venv/bin/python -B research/KIND-RATE-20261209-001/native_last.py OUT.json
"""
from itertools import product
from pathlib import Path
import gzip
import json
import sys

from pysat.solvers import Cadical195

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'research/FIVE-LEAST-20261209-001'))
import native as N   # noqa: E402


def words(knots, S):
    s = Cadical195()
    for k in knots:
        s.add_clause([v + 1 for v in k]); s.add_clause([-(v + 1) for v in k])
    out = sorted(''.join(map(str, w)) for w in product((0, 1), repeat=len(S))
                 if s.solve(assumptions=[(v + 1) if b else -(v + 1) for v, b in zip(S, w)]))
    s.delete()
    return out


def main():
    nat = json.loads((ROOT / 'research/FIVE-LEAST-20261209-001/out/native.json').read_text())
    cache = {}
    out = []
    for r in nat:
        h = r['history']
        if h not in cache:
            st, acc = N.history(h)
            kn = st + acc
            cuts = {R: next((i for i, k in enumerate(kn) if max(k) >= R), None) for R in (200, 400, 600)}
            cache[h] = (kn, cuts)
        kn, cuts = cache[h]
        rec = {'index': r['index'], 'history': h, 'law': r['law'], 'set': r['set'], 'class': r['classes'][0][0]}
        base = words(kn[:cuts[200]], r['set'])
        for R in (400, 600):
            if cuts[R] is None:
                rec[f'read_{R}'] = 'history too short'; continue
            w = words(kn[:cuts[R]], r['set'])
            rec[f'read_{R}'] = {'allowed': len(w), 'same_as_200': w == base}
        out.append(rec)
    Path(sys.argv[1]).write_text(json.dumps(out, indent=1) + '\n')
    from collections import Counter
    for R in (400, 600):
        print(R, Counter((x['law'], str(x[f'read_{R}'].get('allowed') if isinstance(x[f'read_{R}'], dict) else x[f'read_{R}'])) for x in out))


if __name__ == '__main__':
    main()
