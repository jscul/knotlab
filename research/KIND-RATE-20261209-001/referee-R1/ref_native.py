"""Referee R1: re-read the 219 native sets (FIVE-LEAST out/native.json, read as data) on their stored histories at names
200, 400 and 600 (the stage just before that name is born), with the referee's own SAT reader (Minisat22) and its own
class patterns; compare with out/native_last.json.
Usage (repository root): .venv/bin/python -B research/KIND-RATE-20261209-001/referee-R1/ref_native.py OUT.json [LIMIT]
"""
from itertools import product
from pathlib import Path
import gzip
import json
import sys

from pysat.solvers import Minisat22

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
from ref_rate import PATTERNS, clauses   # the referee's own module  # noqa: E402

PATHS = {f'A_s{s}': f'research/ONE-HISTORY-DEPTH-20261207-001/histories/A_s{s}_b3000.json.gz' for s in (0, 2, 6, 8, 9, 10, 15, 16)}
PATHS.update({f'W_s{s}': f'research/SELF-LAYER-LAW-20261208-001/histories/W0.5_c0.9_s{s}_b1600.json.gz' for s in (1, 3, 4, 6, 7, 8, 9, 10)})


def load(h):
    d = json.loads(gzip.decompress((ROOT / PATHS[h]).read_bytes()))
    return [tuple(sorted(k)) for k in d['start']] + [tuple(sorted(k)) for k in d['accepted']]


def before(kn, R):
    i = next(i for i, k in enumerate(kn) if max(k) >= R)
    assert max(max(k) for k in kn[:i]) == R - 1
    return kn[:i]


def main():
    nat = json.loads((ROOT / 'research/FIVE-LEAST-20261209-001/out/native.json').read_text())
    theirs = {(r['history'], tuple(r['set'])): r for r in json.loads((ROOT / 'research/KIND-RATE-20261209-001/out/native_last.json').read_text())}
    limit = int(sys.argv[2]) if len(sys.argv) > 2 else len(nat)
    solvers = {}
    out = []
    for r in nat[:limit]:
        h = r['history']
        if h not in solvers:
            kn = load(h)
            solvers[h] = {R: Minisat22(bootstrap_with=clauses(before(kn, R))) for R in (200, 400, 600)}
        S = r['set']
        rec = {'history': h, 'set': S}
        for R in (200, 400, 600):
            s = solvers[h][R]
            w = frozenset(w for w in product((0, 1), repeat=5)
                          if s.solve(assumptions=[(v + 1) if b else -(v + 1) for v, b in zip(S, w)]))
            lab = PATTERNS.get(w)
            rec[R] = {'words': len(w), 'class': lab[0] if lab else None,
                      'pair': [S[lab[1]], S[lab[2]]] if lab else None}
        t = theirs[(h, tuple(S))]
        rec['census_class'] = r['classes']
        rec['agree_class_200'] = (rec[200]['class'], rec[200]['pair']) == (r['classes'][0][0], r['classes'][0][1:]) and len(r['classes']) == 1
        rec['agree_400'] = rec[400]['words'] == t['read_400']['allowed']
        rec['agree_600'] = rec[600]['words'] == t['read_600']['allowed']
        out.append(rec)
    from collections import Counter
    summ = {'sets': len(out),
            'class_at_200_agrees': sum(x['agree_class_200'] for x in out),
            'words_200': dict(Counter(x[200]['words'] for x in out)),
            'by_law_400': dict(Counter(f"{x['history'][0]} {x[400]['words']}" for x in out)),
            'by_law_600': dict(Counter(f"{x['history'][0]} {x[600]['words']}" for x in out)),
            'agree_400': sum(x['agree_400'] for x in out), 'agree_600': sum(x['agree_600'] for x in out),
            'ended': [[x['history'], x['set'], x[200]['class'], x[400]['words'], x[600]['words']] for x in out
                      if x[600]['words'] != 24 or x[400]['words'] != 24]}
    Path(sys.argv[1]).write_text(json.dumps({'summary': summ, 'rows': out}) + '\n')
    print(json.dumps(summ, indent=1))


if __name__ == '__main__':
    main()
