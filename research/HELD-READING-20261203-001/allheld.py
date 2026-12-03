"""allheld.py: knots on three held readings when all six A and B readings of layer 1 are held.  HELD-READING-20261203-001.
At P6^2, hold every A and B reading of layer 1 (18 gadget knots), then lay one knot on three held distinctions, for each
of the 20 triples; compare with the census of outside knots beside P6 (TOWER-AMONG, h = 1) on the same triple.  The gate
reads only held distinctions, so a relation among readings is visible to it only when the readings it involves are held.
Usage: allheld.py OUT.json"""
import sys, json, itertools
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import held as hd
import among as am
import above

laws, n = am.stage(2)
pred = above.h1_census()
ab = [i for i in range(9) if hd.group_of(i, 9) < 2]
H = hd.Holder(n, n); births = []
for i in ab:
    births += H.hold(1, i)
base = list(laws) + births
rows = []
ok_base = am.faithful(base)
for trip in itertools.combinations(ab, 3):
    knot = tuple(sorted(H.held[(1, i)][0] for i in trip))
    kept = am.faithful(base + [knot])
    rows.append({'readings': list(trip), 'kept with all six held': kept,
                 'why': None if kept else am.why_refused(base + [knot]),
                 'h = 1 census': pred.get(tuple(sorted(trip)), '?')})
from collections import Counter
c = Counter((r['h = 1 census'], r['kept with all six held'], r['why']) for r in rows)
out = {'all six held, through the gate': ok_base, 'tally': {str(k): v for k, v in c.items()}, 'rows': rows}
json.dump(out, open(HERE / sys.argv[1], 'w'), indent=1)
print(ok_base, dict(c))
