"""Ten names in groups {1,2},{3,4},{5,6},{7,8,9,10} (the authors' second
choice of group sizes), ticket F (entry B543), independent code.
L0: every group even. L1: every group even or every group odd.
Seed and one payment at four fresh names for the first pairs (1,2), (1,3),
(1,7), (7,8). Usage: foundation_ten.py <out.json>
"""
import sys, json
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from foundation_law import *

G = [(0, 1), (2, 3), (4, 5), (6, 7, 8, 9)]


def gp(x):
    return [sum((x >> i) & 1 for i in g) % 2 for g in G]


def T0(x):
    return bin(x).count('1') % 2 == 0 and any(gp(x))


def T1(x):
    return bin(x).count('1') % 2 == 0 and any(gp(x)) and not all(gp(x))


R = {}
for nm, f in (('L0', T0), ('L1', T1)):
    st = seed_state(10, f)
    out, _ = decoder(st, 2)
    R[nm + ' seed'] = dict(missing=count_missing(st), minw=min_weight(st), offers=len(legal_pairs(st)),
                           decoder_out=int(out.sum()), exact=bool(np.array_equal(out, st.T)))
    for first in ((1, 2), (1, 3), (1, 7), (7, 8)):
        s1 = pay(st, *first, 4)
        out, parts = decoder(s1, 3)
        R[f'{nm} {first}'] = dict(missing=count_missing(s1), decoder_out=int(out.sum()),
                                  exact=bool(np.array_equal(out, s1.T)), offers=len(legal_pairs(s1)),
                                  retained=len(parts), minw=min_weight(s1))
for k, v in R.items():
    print(k, v)
json.dump(R, open(sys.argv[1], 'w'), indent=1)
