import json, sys
sys.path.insert(0, 'research/KIND-RATE-20261209-001/referee-R1')
from ref_native import load, before
from ref_rate import clauses
from pysat.solvers import Minisat22
nat = json.load(open('research/FIVE-LEAST-20261209-001/out/native.json'))
for r in nat:
    if r['history'] == 'W_s1': print(r['set'], r['classes'], r['pin'])
kn = load('W_s1')
for R in (200, 600):
    s = Minisat22(bootstrap_with=clauses(before(kn, R)))
    # pin (5, 11)? test tie of 7 and 42 under each relation of each candidate pin
    for (a, b) in ((1, 5), (1, 10), (1, 11), (5, 10), (5, 11), (10, 11)):
        for rel in (0, 1):
            res = []
            for va in (0, 1):
                for v7 in (0, 1):
                    for v42 in (0, 1):
                        ass = [(a+1) if va else -(a+1), (b+1) if (va ^ rel) else -(b+1), 8 if v7 else -8, 43 if v42 else -43]
                        if s.solve(assumptions=ass): res.append(v7 ^ v42)
            if len(set(res)) == 1: print(R, 'pin', (a, b), 'rel', rel, '7^42 forced to', res[0])
