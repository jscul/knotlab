"""order_weight.py: the weight of one legal birth order under the written free rule as implemented in rates.py.
PAIR-TOWER-20261202-001.

At each step the process proposes knots until one is kept or 400 are refused in a row.  If p is the one-proposal chance
of t and q the chance of any acceptance from this stage, t is kept next with chance (p/q)[1 - (1 - q)^400] >= p
(the referee's form).  So the product of P(propose t_i) over the order is a lower bound on the probability that the
process lays exactly this order.  P(propose t) sums, over the pairs of t that some
knot already holds, (1 / number of held pairs) times the chance of t's third distinction: (1 - b) if it is new (or 1
while only three distinctions exist), b / V if it is old.
Usage: order_weight.py H   (uses the order in out/tower_hH.json)"""
import sys, json, math, itertools
from pathlib import Path
HERE = Path(__file__).resolve().parent

if __name__ == '__main__':
    h = int(sys.argv[1])
    seq = [tuple(x) for x in json.load(open(HERE / ('out/tower_h%d.json' % h)))['birth order (relabelled)']]
    out = {}
    for b in (0.3, 0.6, 0.9):
        pairs = set(itertools.combinations(seq[0], 2)); V = 3; logp = 0.0
        for t in seq[1:]:
            p = 0.0
            for e in itertools.combinations(t, 2):
                if e in pairs:
                    z = [x for x in t if x not in e][0]
                    if z >= V:
                        pz = 1.0 if V == 3 else (1 - b)
                    else:
                        pz = (b / V) if V > 3 else 0.0
                    p += pz / len(pairs)
            logp += math.log10(p)
            V = max(V, max(t) + 1); pairs |= set(itertools.combinations(t, 2))
        out[str(b)] = round(logp, 2)
    print(json.dumps({'height': h, 'log10 lower bound on the chance of this order, by closing bias': out}))
    json.dump(out, open(HERE / ('out/order_weight_h%d.json' % h), 'w'))
