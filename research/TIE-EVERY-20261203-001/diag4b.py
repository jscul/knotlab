"""diag4b.py: in S2 (x) S2, who binds a knot's crossing once one knot beneath it is gone.  TIE-EVERY-20261203-001.

For the first three height-2 knots t and every knot b of the copy beneath t: is t's crossing (layer 2) still bound in
the whole stage without b; and is it bound by the copy beneath t alone (with and without b)?
Usage: diag4b.py"""
import sys, json
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rules as RU, tieevery as TE
H, R, tied = TE.H, TE.R, TE.tied
S2 = R.advisor_stage(); cr2 = {1: tied.plain_crossings(H.T, 2)[1]}
K, cr = RU.product(S2, 2, cr2, S2, 2, cr2)
tw = tied.Tower(K, 4, cr); idx = {k: i for i, k in enumerate(tw.knots)}
def comb(t, w):
    t = sorted(t); w = sorted(w)
    return tuple(sorted(g * 81 + (t[g] - g * 9) * 9 + (w[g] - g * 9) for g in range(3)))
res = []
for t in S2[:3]:
    lits = tw.lits(2, tuple(sorted(t)))
    mine = [idx[comb(t, w)] for w in S2]
    whole_without = sum(tw.bound(lits, [s for i, s in enumerate(tw.sel) if i != j]) for j in mine)
    alone = tw.bound(lits, [tw.sel[i] for i in mine])
    alone_without = sum(tw.bound(lits, [tw.sel[i] for i in mine if i != j]) for j in mine)
    res.append({'knot': list(t), 'crossing bound in the whole without one knot beneath (of 48)': whole_without,
                'bound by its copy alone': alone, 'bound by its copy alone without one knot (of 48)': alone_without})
    print(res[-1], flush=True)
json.dump(res, open(HERE / 'out/diag4b.json', 'w'), indent=1)
