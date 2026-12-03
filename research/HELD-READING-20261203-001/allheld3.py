"""allheld3.py: allheld.py one height up (the advisor's check).  HELD-READING-20261203-001.
At P6^3 hold every A and B reading of layer 1 (18 readings, 54 gadget knots), then lay one knot on each of the 816
triples of held distinctions.  Prediction (the advisor, by hand): kept exactly when the triple holds no pair
(a[p], b[p]) of one word, 672 of 816, as outside knots on groups A and B beside P6^2 behave.
Usage: allheld3.py OUT.json"""
import sys, json, itertools
from pathlib import Path
from collections import Counter
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import held as hd
import among as am

laws, n = am.stage(3)
nA = 9
H = hd.Holder(n, n); births = []
for i in range(2 * nA):
    births += H.hold(1, i)
base = list(laws) + births
fg_ok = am.faithful(base)
c = Counter(); rows = []
for trip in itertools.combinations(range(2 * nA), 3):
    knot = tuple(sorted(H.held[(1, i)][0] for i in trip))
    kept = am.faithful(base + [knot])
    words = [i % nA for i in trip]; grp = [i // nA for i in trip]
    paired = any(grp[a] != grp[b] and words[a] == words[b] for a, b in itertools.combinations(range(3), 2))
    c[(paired, kept)] += 1
    rows.append([list(trip), kept, paired])
out = {'all 18 held, through the gate': fg_ok, 'tally (holds a pair of one word, kept)': {str(k): v for k, v in c.items()},
       'rows': rows}
json.dump(out, open(HERE / sys.argv[1], 'w'))
print(fg_ok, dict(c))
