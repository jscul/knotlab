"""Mechanism check at one count vector of the 28-name example: c = (0,1,2,1,1,2)."""
import sys, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from eng import SEED, wmask
def st_of(p):
    s = SEED
    for a, b in p:
        s = s.pay(a, b)
    return s
A = st_of([(0, 0), (0, 0), (0, 0), (0, 1), (0, 2)]); B = st_of([(0, 0), (0, 0), (0, 0), (0, 2), (0, 1)])
c = (0, 1, 2, 1, 1, 2)
for name, ws in (('W0', [0, 1, 3, 5, 7, 8]), ('{0,1,3,5,7}', [0, 1, 3, 5, 7]), ('{1,3,5,7,8}', [1, 3, 5, 7, 8]), ('odd', [1, 3, 5, 7])):
    W = wmask(ws)
    for lab, s in (('A', A), ('B', B)):
        ok = [tuple(int(x) for x in d) for d in s.D if all(W >> (c[v] + int(d[v])) & 1 for v in range(s.R))]
        print(name, lab, 'allowed' if ok else 'missing', '| seed on-links in the witnesses:', sorted({d[0] for d in ok}))
