"""Post hoc (not preregistered): the parity code of the holder hypergraph against the menu, on the variant's histories.

M: knots x spent names over GF(2) (each spent name a column with ones at its holders).  c = knots - rank M.  The pure
odd rule's allowed words are those whose knot parities r_v = 1 + (ones at v's available letters) lie in the column space
of M; c is the number of independent parity checks, each a set of knots meeting every spent name's holders evenly.
Tested here, on every history through DEPTH births:  menu complete <=> c >= 2;  if c == 1, with lambda the one check:
x, y may meet <=> |lambda & holders(x)| = |lambda & holders(y)| (mod 2).
"""
import sys, os, json
from collections import defaultdict
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.setrecursionlimit(100000)
import variant as vt
from sep_hist_lib import classes, nullspace_rows

DEPTH = int(sys.argv[1]) if len(sys.argv) > 1 else 4


tab = defaultdict(int)
viol = []


def visit(s):
    R = s.births + 1
    adj, single = s.menu()
    live = sorted(s.live)
    L = len(live)
    deg = sum(bin(adj[v]).count('1') for v in live)
    complete = deg == L * (L - 1)
    cols = []
    for nm, hs in s.holders.items():
        if nm not in s.live:
            m = 0
            for v in hs:
                m |= 1 << v
            cols.append(m)
    lam = nullspace_rows(R, cols)
    c = len(lam)
    tab[(s.births, min(c, 3), complete)] += 1
    if c >= 2 and not complete:
        viol.append(dict(kind='c>=2 incomplete', pairs=s.pairs, c=c))
    if c == 1:
        l = lam[0]
        side = {v: bin(l & sum(1 << k for k in s.holders[v])).count('1') % 2 for v in live}
        bad = sum(1 for x in live for y in live if x < y and bool(adj[x] >> y & 1) != (side[x] == side[y]))
        tab[('c1 pairs checked', s.births)] += L * (L - 1) // 2
        tab[('c1 pairs disagree', s.births)] += bad
        if bad and len(viol) < 20:
            viol.append(dict(kind='c=1 side rule fails', pairs=s.pairs, disagree=bad))
    if s.births == DEPTH:
        return
    cl = classes(s)
    for i in range(len(cl)):
        for j in range(i, len(cl)):
            na, nb = cl[i][1], cl[j][1]
            if i == j:
                if len(na) < 2:
                    continue
                x, y = na[0], na[1]
            else:
                x, y = na[0], nb[0]
            if adj[x] >> y & 1:
                visit(s.copy().birth(x, y))


visit(vt.State(cap=3))
for k, v in sorted(tab.items(), key=str):
    print(json.dumps(dict(key=str(k), count=v)))
print(json.dumps(dict(violations=viol[:20], n_violations=len(viol))))
