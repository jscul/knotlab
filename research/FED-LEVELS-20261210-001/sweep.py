"""The fed-back pair over the two doubling counters, for every ordered pair of directions (dA, dB) from the census's 16,
read by the census screen (windows [-N/2, N/2)^2, N = 512, 2048, 8192), against the order part of the hand rule of proof.md
('rule': both directions advance i and j and B advances more than twice as much j per i as A; the congruence part, that
the courses meet the counters' streams at blocks, is not in the field). Usage: sweep.py OUT"""
import json, sys

import census
from media import fed
out = open(sys.argv[1], 'w')
for dA in census.DIRS:
    for dB in census.DIRS:
        if dA == dB: continue
        d, m, s = fed(dA=dA, dB=dB)
        flag, info = census.read(dict(dirs=d, meets=m, seeds=s), [512, 2048, 8192])
        rule = dA[0] > 0 and dA[1] > 0 and dB[0] > 0 and dB[1] > 0 and dB[1] * dA[0] > 2 * dA[1] * dB[0]
        out.write(json.dumps(dict(dA=dA, dB=dB, flag=flag, rule=rule, info=info)) + '\n'); out.flush()
