"""outer_checks.py: what the outer layer's binding rests on.  HELD-READING-20261203-001 (the advisor's checks).
At P6^3 with the outer P6 on nine held A/B readings (outer.py, groups as tower blocks):
  - tower laws needed for the outer binding: remove each tower law in turn; is the outer top, read from the tower's
    readings, still bound? (predicted: no tower law needed);
  - the outer laws are knots (a[p], b[p], a[p']) of the readings, which the census refuses beside the tower one height
    down; hold the missing reading b[p'] for one outer law after the outer layer (predicted refused);
  - an outer P6 laid inside group A alone (X, Y, Z all A readings) with every A and B reading of layer 1 held (predicted
    kept).
Usage: outer_checks.py OUT.json"""
import sys, json, itertools
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import held as hd
import among as am
import outer as ou

H = 3
laws, n = am.stage(H)
out = {}
X, Y, Z = ou.groups(H, 1, 'blocks')
Hd = hd.Holder(n, n); births = []
for i in X + Y + Z:
    births += Hd.hold(1, i)
o = {i: Hd.held[(1, i)][0] for i in X + Y + Z}
pat, _ = am.stage(1)
slot = {g * 3 + s: o[i] for g, grp in enumerate((X, Y, Z)) for s, i in enumerate(grp)}
outer = [tuple(sorted(slot[x] for x in l)) for l in pat]
S = list(laws) + births + outer; idx = list(range(len(S)))
R = am.Readings(n, S)
import itertools as it
nxt = [max(R.sel) + 1]
def maj(a, b, c):
    v = nxt[0]; nxt[0] += 1
    for x, y in it.combinations((a, b, c), 2):
        R.s.add_clause([-x, -y, v]); R.s.add_clause([x, y, -v])
    return v
L1 = R.layers[1]
rtop = [maj(*[L1[i] for i in grp]) for grp in (X, Y, Z)]
need_t = [j for j in range(len(laws)) if not R.bound([k for k in idx if k != j], rtop)]
out['tower laws needed for the outer binding (of 216)'] = len(need_t)
out['outer top bound with every tower law removed'] = R.bound(list(range(len(laws), len(S))), rtop)
# hold the reading b[p'] that each outer law (a[p], b[p], a[p']) leaves unheld: B reading at the A slot index of Z
res = []
for l in pat:
    xi, yi, zi = X[l[0]], Y[l[1] - 3], Z[l[2] - 6]
    missing = zi + (Y[0] - X[0])           # the B reading at the same word as the A reading zi
    H2 = hd.Holder(n, 10 ** 6); H2.held.update(Hd.held); H2.nxt = max(x for t in S for x in t) + 1
    add = H2.hold(1, missing)
    r = hd.prefixes_pass(S, add)
    res.append({'outer law (readings)': [xi, yi, zi], 'missing B reading': missing, 'first refused birth holding it': r,
                'why': am.why_refused(S + add[:r]) if r else None})
out['holding the missing reading after the outer layer'] = res
# an outer P6 inside group A with all A and B readings held
nA = 3 ** H // 3
Hd3 = hd.Holder(n, n); b3 = []
for i in range(2 * nA):
    b3 += Hd3.hold(1, i)
XA, YA, ZA = list(range(0, 3)), list(range(3, 6)), list(range(6, 9))
slotA = {g * 3 + s: Hd3.held[(1, i)][0] for g, grp in enumerate((XA, YA, ZA)) for s, i in enumerate(grp)}
outerA = [tuple(sorted(slotA[x] for x in l)) for l in pat]
out['outer P6 inside group A, all A and B readings held: first refused birth'] = hd.prefixes_pass(list(laws), b3 + outerA)
json.dump(out, open(HERE / sys.argv[1], 'w'), indent=1)
print(json.dumps(out)[:1500])
