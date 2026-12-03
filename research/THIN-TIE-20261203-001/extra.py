"""extra.py: what the seven-knot cover adds at the layer above.  THIN-TIE-20261203-001.

For each rotation class's representative as the special knot under rule A (height 3): the one-per-group triples of
layer-2 readings that are bound (729), against the 48 knots of the tied layer; and the readings' allowed states on the
special knot's three readings (how many of the 6 not-all-equal words remain).
Usage: extra.py"""
import sys, json, itertools
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import thin as TH
TE, tied = TH.TE, TH.tied
S2 = TH.S2; s2set = {tuple(sorted(k)) for k in S2}
rows = []
for cls in TH.classes():
    sp = cls[0]
    K3, pm = TE.lay(S2, 2, {sp})
    tw = tied.Tower(K3, 3, TH.CR)
    trip = [(a, b, c) for a in range(9) for b in range(9, 18) for c in range(18, 27)]
    bound = [t for t in trip if tw.bound(tw.lits(2, t), tw.sel)]
    extra = [list(t) for t in bound if t not in s2set]
    words = sum(1 for w in itertools.product((0, 1), repeat=3)
                if tw.s.solve(assumptions=tw.sel + [l if b else -l for l, b in zip(tw.lits(2, tuple(sorted(sp))), w)]))
    rows.append({'special': list(sp), 'bound layer-2 triples': len(bound), 'extra': extra, 'words on the special crossing': words})
    print(rows[-1], flush=True)
json.dump(rows, open(HERE / 'out/extra.json', 'w'), indent=1)
