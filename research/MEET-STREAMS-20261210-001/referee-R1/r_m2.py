"""Referee R1, point 4: forbidden blocks by SAT on windows vs the closure and vs the doubling pattern written by hand.
Usage: r_m2.py W I0 MARGIN OUT.json [variant]   window sites -MARGIN..W-1 in both counts."""
import sys, json, time
from r_medium import Med

VAR = {'bounce': dict(), 'Hdirect_DRmiddle': dict(middle=('D', 'R')), 'unbalanced': dict(middle=())}

def by_hand(W, i0, m):
    """the doubling pattern F inside the window, ray blocks only"""
    F = set()
    for i in range(0, W): F.add(('H', i, 0)); F.add(('D', i, i))
    a = i0
    while a <= W - 1:
        for j in range(0, W): F.add(('V', a, j))
        t = 0
        while a + t <= W - 1 and a - t >= -m: F.add(('R', a + t, a - t)); t += 1
        a *= 2
    return F

if __name__ == '__main__':
    W, i0, m, outp = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    var = sys.argv[5] if len(sys.argv) > 5 else 'bounce'
    t0 = time.time(); M = Med(range(-m, W), range(-m, W), **VAR[var])
    res = {'W': W, 'i0': i0, 'margin': m, 'variant': var, 'names': len(M.var), 'knots': len(M.K), 'balanced': M.sign() is not None, 'runs': {}}
    h, d, v = ('H', 0, 0), ('D', 0, 0), ('V', i0, 0)
    rays4 = [k for k in M.blk if len(k) == 3 and k[0] in 'HVDR']
    for lab, seeds in (('none', []), ('H', [h]), ('D', [d]), ('V', [v]), ('H+D', [h, d]), ('H+V', [h, v]), ('D+V', [d, v]), ('H+D+V', [h, d, v])):
        full = lab == 'H+D+V' and var != 'unbalanced'
        keys = list(M.blk) if full else rays4          # the full seed set: read every block (rays, middles, inner)
        S = M.forbidden(seeds, keys); C = M.closure(seeds) & set(keys)
        rec = {T: sum(1 for k in S if k[0] == T and len(k) == 3) for T in 'HVDR'}
        rec['sat_eq_closure'] = S == C
        if S != C: rec['sat_not_closure'] = sorted(map(str, S - C))[:20]; rec['closure_not_sat'] = sorted(map(str, C - S))[:20]
        if full:
            rec['middles_forbidden'] = sum(1 for k in S if k[0].startswith('m')); rec['inner_forbidden'] = sum(1 for k in S if len(k) == 4)
        if lab == 'H+D+V':
            F = by_hand(W, i0, m); S4 = {k for k in S if len(k) == 3 and k[0] in 'HVDR'}
            rec['eq_by_hand'] = S4 == F; rec['extra_vs_hand'] = sorted(map(str, S4 - F))[:40]; rec['n_extra'] = len(S4 - F); rec['missing_vs_hand'] = sorted(map(str, F - S4))[:40]
            rec['V_counts'] = sorted({k[1] for k in S4 if k[0] == 'V'})
        res['runs'][lab] = rec
        print(lab, json.dumps(rec)[:400], round(time.time() - t0, 1), flush=True)
    res['secs'] = round(time.time() - t0, 1)
    json.dump(res, open(outp, 'w'), indent=1)
