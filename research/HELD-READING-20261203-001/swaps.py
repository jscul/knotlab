"""swaps.py: two scaffold swaps for held readings.  HELD-READING-20261203-001.
(1) The other strict tower S6 at height 2: for every triple of its six A and B readings of layer 1, hold the three
    (gadgets) and lay the knot on their held distinctions; the first refused birth under the registered gate.
(2) The other gate (`held.signed_gate`, relations of either shape laid): at P6^2 hold the three readings of a whole
    crossing (blocks A_p, B_p, C_q of one of the six crossings) and lay the knot on them; does it pass, does it change
    the readings, and is it needed (the tower already binds every crossing)?
Usage: swaps.py OUT.json"""
import sys, json, itertools
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import held as hd
import among as am

out = {}
laws, n = am.stage(2, hd.S6)
ab = [i for i in range(9) if hd.group_of(i, 9) < 2]
rows = {}
for trip in itertools.combinations(ab, 3):
    H = hd.Holder(n, n); births = []
    for i in trip:
        births += H.hold(1, i)
    knot = tuple(sorted(H.held[(1, i)][0] for i in trip))
    r = hd.prefixes_pass(list(laws), births + [knot])
    rows[str(trip)] = r
out['S6 h=2: first refused birth per triple of A/B readings (None = all pass)'] = rows
out['S6 h=2: triples that pass'] = sum(v is None for v in rows.values())
# (2) signed gate, whole crossing at P6^2: crossings of layer 1 are P6's laws on the nine readings
laws, n = am.stage(2)
res = []
for law in am.P6:
    H = hd.Holder(n, n); births = []
    for i in law:
        births += H.hold(1, i)
    knot = tuple(sorted(H.held[(1, i)][0] for i in law))
    d = {'crossing (layer-1 readings)': list(law)}
    d['registered gate: first refused birth'] = hd.prefixes_pass(list(laws), births + [knot])
    d['signed gate: first refused birth'] = hd.prefixes_pass(list(laws), births + [knot], hd.signed_gate)
    S = list(laws) + births + [knot]; idx = list(range(len(S))); R = am.Readings(n, S)
    L1 = R.layers[1]
    d['words of the crossing readings with the knot'] = len(R.words(idx, [L1[i] for i in law]))
    d['knot needed for that binding'] = not R.bound(idx[:-1], [L1[i] for i in law])
    res.append(d)
out['signed gate, whole crossings at P6^2'] = res
json.dump(out, open(HERE / sys.argv[1], 'w'), indent=1)
print(out['S6 h=2: triples that pass'], json.dumps(res))
