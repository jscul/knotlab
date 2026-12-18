"""Claim 1 with R2's engine: the referee's histories A and B under W0 and the six one-sided rules."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from allowed_bdd import Engine
A_ = [(1, 2), (3, 4), (5, 6), (7, 9), (8, 15)]
B_ = [(1, 2), (3, 4), (5, 6), (7, 15), (8, 9)]
for W in [(0,1,3,5,7,8), (0,1,3,5,7), (1,3,5,7,8), (0,2,4,6,7), (0,2,4,6,7,8), (1,2,4,6,8), (0,1,2,4,6,8)]:
    E = Engine(W)
    out = {}
    for nm, pays in (('A', A_), ('B', B_)):
        f = E.seed(list(range(1, 9))); nxt = 9; spent = set()
        for x, y in pays:
            f = E.pay(f, x, y, list(range(nxt, nxt + 6))); nxt += 6; spent |= {x, y}
        living = [z for z in range(1, nxt) if z not in spent]
        out[nm] = (f, 2 ** len(living) - E.count(f, living), len(living))
    print(json.dumps(dict(W=W, A_equals_B=out['A'][0] == out['B'][0], missing_A=out['A'][1], missing_B=out['B'][1],
                          living=out['A'][2])))
