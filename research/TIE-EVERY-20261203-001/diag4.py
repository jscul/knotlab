"""diag4.py: why the tied layer laid beneath every knot binds the top with every knot spare.  TIE-EVERY-20261203-001.

On S2 (x) S2 (height 4): is the top still bound when the whole copy beneath one height-2 knot is removed (for the first
six knots); and which one-per-group triples of layer-2 readings are bound (S2's 48 knots, and how many others among
all 19,683), against the same reading for P6^2 (x) P6 = P6^3 (control: exactly its 36 laws expected).
Usage: diag4.py"""
import sys, json, itertools, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rules as RU, tieevery as TE
import controls
H, R, tied = TE.H, TE.R, TE.tied

def layer2_bound(K, h, cr, S2):
    tw = tied.Tower(K, h, cr)
    trip = [(a, b, c) for a in range(9) for b in range(9, 18) for c in range(18, 27)]
    bound = [t for t in trip if tw.bound(tw.lits(2, t), tw.sel)]
    return tw, bound

if __name__ == '__main__':
    t0 = time.time(); res = {}
    S2 = R.advisor_stage(); cr2 = {1: tied.plain_crossings(H.T, 2)[1]}
    K, cr = RU.product(S2, 2, cr2, S2, 2, cr2)
    tw, bound = layer2_bound(K, 4, cr, S2)
    s2set = {tuple(sorted(k)) for k in S2}
    res['B4: bound layer-2 triples'] = len(bound); res['B4: of them knots of S2'] = sum(t in s2set for t in bound)
    print(res, round(time.time() - t0), flush=True)
    sa = sb = 9
    def comb(t, w):
        t = sorted(t); w = sorted(w)
        return tuple(g * sa * sb + (t[g] - g * sa) * sb + (w[g] - g * sb) for g in range(3))
    idx = {k: i for i, k in enumerate(tw.knots)}
    rows = []
    for t in S2[:6]:
        drop = {idx[tuple(sorted(comb(t, w)))] for w in S2}
        act = [s_ for i, s_ in enumerate(tw.sel) if i not in drop]
        rows.append({'knot': list(t), 'top bound without its copy': tw.bound(tw.top, act)})
    res['B4: top bound without the copy beneath a knot'] = rows
    print(rows, flush=True)
    K3, cr3 = controls.stage(H.T, 4)[0], tied.plain_crossings(H.T, 4)
    tw3, bound3 = layer2_bound(K3, 4, cr3, None)
    res['P6^4: bound layer-2 triples'] = len(bound3)
    print(res, round(time.time() - t0), flush=True)
    json.dump(res, open(HERE / 'out/diag4.json', 'w'), indent=1)
