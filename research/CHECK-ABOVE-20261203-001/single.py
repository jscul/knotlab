"""single.py: which single knots, held alone or beside P6^2, already lose the layer above.  CHECK-ABOVE-20261203-001.

For each of the 729 triples t (one distinction in each group), exact:
- the states of P6 a stage of t alone fails to realise (none, by constant blocks, when t lies on a crossing's blocks);
- whether {t} is dead from above by `dead.certificate`;
- whether P6^2 + t (the plain stage with t added) still realises all 126 states, and whether it passes the gate.
Usage: single.py"""
import sys, json, collections
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
_argv = sys.argv[:]
import above as A, grow as G, dead as D
import heldtie as H
sys.argv = _argv

if __name__ == '__main__':
    rows = []; tally = collections.Counter()
    plain = list(H.LAWS)
    for t in G.ALL:
        kind = 'on a crossing' if A.blocks_of(t) in D.CB else ('joining' if H.joins(t) else 'other off')
        ab = A.Above(A.P6, 2, G.ALL)
        miss = len(ab.missing([t]))
        dead = D.certificate([t])
        ab2 = A.Above(A.P6, 2, G.ALL)
        pm = len(ab2.missing(plain + [t])) if t not in set(plain) else 0
        row = {'knot': t, 'kind': kind, 'alone: states lost': miss, 'alone: dead by the certificate': dead[0] if dead else None,
               'beside P6^2: states lost': pm, 'beside P6^2: gate': G.gate_fast(plain + [t]) if t not in set(plain) else True}
        rows.append(row)
        tally[(kind, miss > 0, bool(dead and dead[0]), pm > 0)] += 1
    for k, v in sorted(tally.items()):
        print(k, v)
    (HERE / 'out' / 'single.json').write_text(json.dumps({'tally': {str(k): v for k, v in tally.items()}, 'rows': rows}, indent=1))
