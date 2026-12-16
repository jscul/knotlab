"""Claim 1 on supplied (not grown) states, to cover cases the whole openings do not reach:
a lone six with only odd words, and sixes tied to a supplied exterior in ways growth did not
produce in the exhaustive census (only constant exterior words, a parity tie).  All
supplied states have full one-letter erasures.  The six X is the group labelled 1."""
import sys, json
import numpy as np
sys.path.insert(0, __file__.rsplit('/', 1)[0] or '.')
import rlawnp
from rlawnp import NState

X = tuple(range(9, 15))


def st(rows, groups, labels):
    return NState(groups, labels, np.array(rows, dtype=np.int64), 15)


cases = {}
cases['alone even'] = st([[w] for w in (2, 4)], (X,), (1,))
cases['alone odd'] = st([[w] for w in (1, 3, 5)], (X,), (1,))
# exterior group Y of two names (labelled 0 so it is not an issue): parity tie pi(X) = pi(Y)
Y2 = (1, 2)
cases['tie with a pair'] = st([[y, w] for y in (0, 1, 2) for w in range(1, 6) if w % 2 == y % 2], (Y2, X), (0, 1))
# exterior of three names, only constant words: Y=000 with X even, Y=111 with X odd
Y3 = (1, 2, 3)
cases['constant exterior'] = st([[0, w] for w in (2, 4)] + [[3, w] for w in (1, 3, 5)], (Y3, X), (0, 1))
# the same with the odd sector removed (X even at the only supported exterior)
cases['constant exterior, even only'] = st([[0, w] for w in (2, 4)], (Y3, X), (0, 1))
out = {}
for name, s in cases.items():
    assert rlawnp.k2(s), name
    g = s.labels.index(1)
    direct = bool((s.W[:, g] % 2).any())
    x = sorted(s.groups[g])
    A, B = s.nxt, s.nxt + 6
    s1 = rlawnp.pay(s, x[0], x[1]); s2 = rlawnp.pay(s1, x[2], x[3]); s3 = rlawnp.pay(s2, x[4], A)
    s4 = rlawnp.pay(s3, x[5], B)
    res = dict(direct=direct, prefix_legal=not (s1.empty or s2.empty or s3.empty), trial_legal=not s4.empty)
    if not s4.empty and len(s.groups) > 1:
        res['exterior_after'] = sorted({int(r[s4.labels.index(0)]) for r in s4.W})
        res['exterior_with_odd_before'] = sorted({int(r[0]) for r in s.W if r[g] % 2})
    for variant in ('cross', 'within'):
        c1 = rlawnp.pay(s, x[0], x[1]); c2 = rlawnp.pay(c1, x[2], x[3])
        c3 = rlawnp.pay(c2, A, B) if variant == 'cross' else rlawnp.pay(c2, A, A + 1)
        c4 = rlawnp.pay(c3, x[4], x[5])
        dg = c4.labels.index(5)
        res[variant] = dict(legal=not (c1.empty or c2.empty or c3.empty or c4.empty),
                            D_odd=bool((c4.W[:, dg] % 2).any()),
                            C_odd=bool((c4.W[:, c4.labels.index(4)] % 2).any()))
    out[name] = res
print(json.dumps(out, indent=1))
