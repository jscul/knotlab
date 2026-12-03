"""above.py: knots laid on held readings, one layer up.  HELD-READING-20261203-001.

At P6^2 the nine readings of layer 1 take exactly the states of P6 on nine distinctions (the constant lift), so a knot
on three held layer-1 readings should behave as an outside knot on three of P6's distinctions behaves beside P6
(TOWER-AMONG's census at h = 1).  Only A and B readings can be held (which.py), so the knots one layer up are the
triples of the six held A and B readings.  For each of the 20 triples:
  - the minimal stage: the three readings held (9 gadget knots) and the knot on their held distinctions (10 outside
    knots in all), every birth through the gate in that order and with the knot laid first (as soon as two readings are
    held, on a new third distinction that the third gadget then takes as its output: the other order of births);
  - the readings: words of the triple, of the nine readings of layer 1 and of the top; tower laws needed at the top;
  - every knot needed (the strict kind for the new layer): each of the 10 outside knots removed in turn, does the
    triple still miss its two equal words?
  - the next layer: P6^3 with the 10 knots on the copy under (0, 3, 6) through the gate;
  - the prediction from TOWER-AMONG's census at h = 1 for the same triple of P6's distinctions.
The same with all six A and B readings held at once (18 gadget knots) and the knot.
Usage: above.py OUT.json"""
import sys, json, itertools
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import held as hd
import among as am

CENSUS = ROOT / 'research/TOWER-AMONG-20261203-001/out/census_h1.jsonl'


def h1_census():
    out = {}
    for l in list(open(CENSUS))[1:]:
        d = json.loads(l)
        t = tuple(d['chord'])
        if not d['kept by the gate beside P6^h']:
            out[t] = 'refused'
        elif not d['grown stage faithful']:
            out[t] = 'cannot be held with the next layer'
        elif d['start']['tower laws needed at the top'] < 6:
            out[t] = 'takes a law\'s place'
        else:
            out[t] = 'harmless'
    return out


def main(outname):
    laws, n = am.stage(2)
    laws_up, n_up, cps = am.copies(2); emb = am.embed(2)
    pred = h1_census()
    ab = [i for i in range(9) if hd.group_of(i, 9) < 2]          # layer-1 readings of groups A and B
    R0 = am.Readings(n, laws); i0 = list(range(len(laws)))
    base_words = len(R0.words(i0, R0.layers[1]))
    rows = []
    for trip in itertools.combinations(ab, 3):
        H = hd.Holder(n, n)
        births = []
        for i in trip:
            births += H.hold(1, i)
        os_ = [H.held[(1, i)][0] for i in trip]
        knot = tuple(sorted(os_))
        order1 = births + [knot]
        # other order: hold two readings, lay the knot with the third output new, then the third gadget
        g3 = births[6:]
        order2 = births[:6] + [knot] + g3
        d = {'readings (layer 1)': list(trip), 'groups': ''.join('AB'[hd.group_of(i, 9)] for i in trip),
             'prediction from the h = 1 census': pred.get(tuple(sorted(trip)), 'a law of P6' if tuple(sorted(trip)) in set(am.stage(1)[0]) else '?')}
        d['first refused birth, gadgets first'] = hd.prefixes_pass(list(laws), order1)
        d['first refused birth, knot before the third gadget'] = hd.prefixes_pass(list(laws), order2)
        S = list(laws) + order1; idx = list(range(len(S))); R = am.Readings(n, S)
        L1 = R.layers[1]
        tw = R.words(idx, [L1[i] for i in trip])
        d['words of the triple'] = len(tw)
        d['words of the nine readings'] = len(R.words(idx, L1)); d['tower alone'] = base_words
        d['top words'] = len(R.words(idx, R.top))
        d['tower laws needed at the top'] = len(R.needed(idx, i0))
        if d['first refused birth, gadgets first'] is None:
            outs = list(range(len(laws), len(S)))
            need = [j for j in outs if R.bound([k for k in idx if k != j], [L1[i] for i in trip])]
            d['outside knots whose removal leaves the triple bound'] = len(need)
            d['every outside knot needed for the binding'] = (len(need) == 0)
            m = lambda x: emb[x] if x < n else x - n + n_up
            d['next layer grown'] = am.faithful(list(laws_up) + [tuple(sorted(m(x) for x in t)) for t in order1])
        rows.append(d)
    json.dump(rows, open(HERE / outname, 'w'), indent=1)
    from collections import Counter
    c = Counter((d['groups'], d['prediction from the h = 1 census'], d['first refused birth, gadgets first'] is None,
                 d['first refused birth, knot before the third gadget'] is None, d['words of the triple'],
                 d.get('every outside knot needed for the binding'), d.get('next layer grown'), d['tower laws needed at the top'],
                 d['top words']) for d in rows)
    for k, v in sorted(c.items(), key=str):
        print(v, k)


if __name__ == '__main__':
    main(sys.argv[1])
