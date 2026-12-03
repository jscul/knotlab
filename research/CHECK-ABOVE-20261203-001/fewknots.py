"""fewknots.py: how few knots lose a state of P6.  CHECK-ABOVE-20261203-001.

The advisor (3 December 2026, by hand): no three knots lose a state; the four knots (x.0,y.0,z.0), (x.0,y.1,z.1),
(x.1,y.0,z.1), (x.1,y.1,z.0) on an off-crossing block triple (x, y, z) lose exactly the states in which x, y, z read
alike.  Checked here exactly (`above.Bounded` with every lift listed): the four-knot example on blocks (0, 4, 6), and
a seeded sample of triples of knots off the crossings' blocks: 150 on each of the 21 off-crossing block triples (all
three knots on the same three blocks) and 2,000 with no condition.
Usage: fewknots.py"""
import sys, json, itertools, random
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
_argv = sys.argv[:]
import above as A, grow as G
sys.argv = _argv

if __name__ == '__main__':
    out = {}
    b = A.Bounded(A.P6, 2, G.ALL, 9)
    four = [(0, 12, 18), (0, 13, 19), (1, 12, 19), (1, 13, 18)]
    lost = b.missing(four)
    alike = [i for i, s in enumerate(b.S) if s[0] == s[4] == s[6]]
    out['four knots on blocks (0,4,6): states lost'] = len(lost)
    out['equal to the states reading alike on (0,4,6)'] = sorted(lost) == alike
    out["any three of them lose a state"] = bool(any(b.missing(list(c)) for c in itertools.combinations(four, 3)))
    print(out, flush=True)
    # triples: per knot, the kill mask over all lifts; a triple loses a state when the union of kills covers a state
    codes, owner = b.codes, b.owner
    kill = {}
    for t in G.ALL:
        x, y, z = ((codes >> np.uint32(v)) & np.uint32(1) for v in t)
        kill[t] = np.packbits((x == y) & (y == z))
    total = np.bincount(owner, minlength=len(b.S))
    starts = np.concatenate([[0], np.cumsum(total)])
    def loses(ts):
        k = np.bitwise_or.reduce([kill[t] for t in ts])
        alive = ~np.unpackbits(k)[:len(codes)].astype(bool)
        return (np.add.reduceat(alive, starts[:-1]) == 0).any()
    CB = {tuple(sorted(u)) for u in A.P6}
    off = [t for t in G.ALL if A.blocks_of(t) not in CB]
    rng = random.Random(7); n = bad = 0
    byb = {}
    for t in off:
        byb.setdefault(A.blocks_of(t), []).append(t)
    for bl, ts in sorted(byb.items()):
        for _ in range(150):
            n += 1; bad += int(loses(rng.sample(ts, 3)))
    out['same-block triples sampled'] = n; out['of them losing a state'] = bad; n = bad = 0
    for _ in range(2000):
        n += 1; bad += int(loses(rng.sample(off, 3)))
    out['off-crossing triples sampled'] = n; out['of them losing a state (any)'] = bad
    print(out, flush=True)
    (HERE / 'out' / 'fewknots.json').write_text(json.dumps(out, indent=1))
