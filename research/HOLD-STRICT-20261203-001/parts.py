"""parts.py: which part of the held crossing costs which tower laws.  HOLD-STRICT-20261203-001.
The referee's 184-birth stage at P6^3 split into its pieces: the private part of each output (reading only its own
group's nine distinctions), the anchors (A[p], B[p], o_C) the gate requires once o_C is held, and the knot on the three
outputs.  For each sub-collection: the gate, the tower laws needed at the top (spare ones by the layer-2 crossing they lie
beneath), and whether the crossing (0, 3, 6) and the crossing (2, 5, 6) are bound by the outside knots alone.
Usage: parts.py OUT.json"""
import sys, json
from pathlib import Path
from collections import Counter
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/TOWER-AMONG-20261203-001'))
sys.path.insert(0, str(ROOT / 'research/HELD-READING-20261203-001/referee-R1'))
import among as am
from crossing_check import disjoint_parts

H = 3
base, outside, outputs, private = disjoint_parts(H, False)
laws, n = am.stage(H)
base = [tuple(t) for t in base]
priv = [[tuple(sorted(t)) for t in p] for p in private]
knot = tuple(sorted(outputs))
anchors = [tuple(sorted(t)) for t in outside if tuple(sorted(t)) != knot and outputs[2] in t
           and sum(x < n for x in t) == 2]
pieces = {'A part': priv[0], 'B part': priv[1], 'C part': priv[2], 'anchors': anchors, 'knot': [knot]}
combos = [('A part',), ('B part',), ('C part',), ('C part', 'anchors'), ('A part', 'B part'),
          ('A part', 'B part', 'C part', 'anchors'), ('A part', 'B part', 'C part', 'anchors', 'knot')]
res = {}
for combo in combos:
    K = [t for c in combo for t in pieces[c]]
    S = base + K
    d = {'outside knots': len(K), 'gate': am.faithful(S)}
    if not d['gate']:
        d['why'] = am.why_refused(S)
    R = am.Readings(n, S); idx = list(range(len(S))); ti = list(range(len(base)))
    need = set(R.needed(idx, ti))
    d['tower laws needed'] = len(need)
    d['spare by crossing (first letter)'] = dict(Counter(i // 36 for i in ti if i not in need))
    L2 = R.layers[2]
    oi = list(range(len(base), len(S)))
    d['crossing (0,3,6) bound by outside knots alone'] = R.bound(oi, [L2[0], L2[3], L2[6]])
    d['crossing (2,5,6) bound by outside knots alone'] = R.bound(oi, [L2[2], L2[5], L2[6]])
    res[' + '.join(combo)] = d
    print(' + '.join(combo), d, flush=True)
json.dump(res, open(HERE / sys.argv[1], 'w'), indent=1)
