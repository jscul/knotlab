"""explore/patterns_by_length.py: four-clause patterns (FOUR-CLAUSE's fourclause.py) on bare chains of L knots, with
their layer-two readings, for L = 8, 9, 10 (exploration before the freeze)."""
import sys, json, time
sys.path.insert(0, '../FOUR-CLAUSE-20261127-001'); sys.path.insert(0, '../UPPER-GROWN-20261127-001')
import fourclause as FC, boxes as BX
RB = BX.RB
out = {}
for L in map(int, sys.argv[2:]):
    t0 = time.time(); S = tuple((2 * i, 2 * i + 1, 2 * i + 2) for i in range(L))
    st = RB.Stage(S, 'nae'); b = RB.bonds(st, 'agree')['bonds']; P = FC.find_patterns(b)
    out[L] = {'bonds': len(b), 'patterns': [[[list(r[0][0]), r[1]] for pair in p for r in pair] for p in P], 'seconds': round(time.time() - t0, 1)}
    print(L, len(b), len(P), out[L]['seconds'], flush=True)
    json.dump(out, open(sys.argv[1], 'w'), indent=1)
