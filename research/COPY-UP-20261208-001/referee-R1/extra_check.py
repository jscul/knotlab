"""Referee R1: extra checks on the 16 rows that pass the second test.

For each passing row and its passing Q = (a, b, x, y) with carrier (x, y, t):
  1. when the six-name relation "a = b = al and c = d = v force x = y = 1 - al" (all al, v) first holds on a prefix of the
     stage, against the births of the carrier and the write, and whether it holds on the stage just before the carrier;
  2. the matched fresh substitution: replace the write (a, b, t) by (a, b, t') and, separately, the carrier by (x, y, t''),
     t', t'' fresh names; are all four target words restored, and do the three upper writes stay legal (own bad-fan test,
     archived whole-stage reader)?
  3. the deletion table (each knot of the final stage removed alone) on the first legal copy, against the study's counts;
  4. a matched closing census: for every old name y, does the closing (y, h, k) in place of (d, h, k) also take the target
     from 16 to 12 (and is it legal by the bad-fan rule)?
Run from the repository root:
  prlimit --as=8589934592 .venv/bin/python -B research/COPY-UP-20261208-001/referee-R1/extra_check.py
"""
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rcheck as R  # noqa: E402

ROWS = [('A_c0.9_s0', [5, 51, 63, 353]), ('A_c0.9_s0', [5, 63, 76, 230]), ('A_c0.9_s0', [63, 76, 100, 230]),
        ('A_c0.9_s10', [2, 75, 217, 429]), ('A_c0.9_s10', [6, 129, 136, 192]), ('A_c0.9_s10', [12, 129, 136, 192]),
        ('A_c0.9_s10', [18, 129, 136, 192]), ('A_c0.9_s10', [71, 94, 136, 192]), ('A_c0.9_s10', [84, 100, 136, 192]),
        ('A_c0.9_s10', [91, 129, 136, 192]), ('A_c0.9_s16', [46, 63, 181, 198]), ('A_c0.9_s6', [2, 27, 162, 291]),
        ('A_c0.9_s6', [2, 48, 74, 75]), ('A_c0.9_s6', [12, 57, 79, 221]), ('A_c0.9_s6', [44, 58, 178, 198]),
        ('l94_open_s14', [11, 38, 66, 77])]
PASSQ = {'A_c0.9_s0': {(51, 217, 353): (33, 92), (76, 187, 230): (22, 39)},
         'A_c0.9_s10': {(181, 217, 429): (36, 70), (136, 192, 513): (33, 488)},
         'A_c0.9_s16': {(46, 145, 181): (7, 148)},
         'A_c0.9_s6': {(162, 291, 379): (39, 204), (48, 75, 225): (95, 170), (79, 221, 276): (15, 151), (44, 105, 198): (8, 37)},
         'l94_open_s14': {(11, 18, 66): (7, 30)}}


def relation_holds(knots, a, b, c, d, x, y):
    names = {v for k in knots for v in k}
    if not all(v in names for v in (a, b, c, d, x, y)):
        return False
    r = R.six_name(knots, a, b, c, d, x, y)
    return all(v[0] and v[1] for v in r.values())


def main():
    cache = {}; out = []
    for name, sset in ROWS:
        if name not in cache:
            cache[name] = R.load(name)
        base, upper = cache[name]
        row = [r for r in R.rows_of(name) if r['set'] == sset and r['pairs_before'] == 0 and r['pairs_after'] == 2][0]
        i = row['birth']; write = tuple(sorted(row['write'])); a, b = row['pair']; t = row['third']
        c, d = [v for v in sset if v not in (a, b)]
        x, y = PASSQ[name][write]; carrier = tuple(sorted((x, y, t)))
        stage = base + upper
        ci = stage.index(carrier); wi = len(base) + i
        rep = {'stage': name, 'set': sset, 'write': write, 'carrier': carrier, 'carrier_pos': ci, 'write_pos': wi, 'lower_size': len(base)}
        # 1. least prefix on which the relation holds (binary search is not monotone in general; scan downward from the write)
        P = stage[:wi]
        rep['relation_on_P'] = relation_holds(P, a, b, c, d, x, y)
        rep['relation_before_carrier'] = relation_holds(stage[:ci], a, b, c, d, x, y)
        rep['relation_on_P_minus_carrier'] = relation_holds([k for k in P if k != carrier], a, b, c, d, x, y)
        lo = None
        for j in range(ci, wi + 1):   # first prefix (with the carrier removed) where the relation holds
            if relation_holds([k for k in stage[:j] if k != carrier], a, b, c, d, x, y):
                lo = j; break
        rep['relation_first_prefix_without_carrier'] = lo
        rep['births_of_set_names'] = {v: next(j for j, k in enumerate(stage) if v in k) for v in (a, b, c, d, x, y)}
        # 2. fresh substitution and 4. closing census on the first legal copy
        Pw = P + [write]
        n = 1 + max(max(k) for k in Pw); h, k_ = n, n + 1
        T = sorted((a, b, h, k_))
        us = sorted({u for kk in Pw if c in kk for u in kk if u != c})
        u = next(u for u in us if not R.my_bad_fan(Pw + [tuple(sorted((c, u, h)))], tuple(sorted((c, u, h)))))
        w1, w2, w3 = tuple(sorted((c, u, h))), tuple(sorted((c, h, k_))), tuple(sorted((d, h, k_)))
        F = Pw + [w1, w2, w3]
        target = R.miss(F, T)
        rep['copy'] = [c, u, d]; rep['target'] = target
        fresh = n + 2
        subs = {}
        for lab, old, new in (('write', write, tuple(sorted((a, b, fresh)))), ('carrier', carrier, tuple(sorted((x, y, fresh))))):
            G0 = [kk if kk != old else new for kk in Pw]
            G = G0 + [w1, w2, w3]
            legal = (not R.my_bad_fan(G0 + [w1], w1)) and (not R.my_bad_fan(G0 + [w1, w2], w2)) and (not R.my_bad_fan(G, w3))
            subs[lab] = {'restores_all': R.miss(G, T) == [], 'upper_writes_pass_bad_fan': legal,
                         'archived_faithful': R.growth.faithful(G)}
        rep['fresh_substitution'] = subs
        # 3. deletion table
        s = R.Sat([]); s.close()
        from pysat.solvers import Glucose4
        g = Glucose4(); sel0 = 2 * n + 20
        for j, kk in enumerate(F):
            g.add_clause([v + 1 for v in kk] + [-(sel0 + j)]); g.add_clause([-(v + 1) for v in kk] + [-(sel0 + j)])
        pairs = sorted({min(w, w.translate(str.maketrans('01', '10'))) for w in target})
        from collections import Counter
        from itertools import product
        tab = Counter(); restoring = []
        for j, kk in enumerate(F):
            acts = [sel0 + q for q in range(len(F)) if q != j]
            m = {''.join(map(str, w)) for w in product((0, 1), repeat=4)
                 if not g.solve(assumptions=acts + [(v + 1) if bit else -(v + 1) for v, bit in zip(T, w)])}
            back = [p for p in pairs if p not in m]
            tab[len(back)] += 1
            if back:
                restoring.append((kk, back))
        g.delete()
        rep['deletion_table'] = dict(tab)
        rep['restoring_knots_both'] = [list(kk) for kk, back in restoring if len(back) == 2]
        # 4. closing census
        names = sorted({v for kk in Pw for v in kk})
        same = []; same_legal = []
        sc = R.Sat(Pw + [w1, w2])
        for yy in names:
            if yy in (c, u):
                continue
            wy = tuple(sorted((yy, h, k_)))
            sc2 = R.Sat(Pw + [w1, w2, wy]); m = sc2.missing(T); sc2.close()
            if m == target:
                same.append(yy)
                if not R.my_bad_fan(Pw + [w1, w2, wy], wy):
                    same_legal.append(yy)
        sc.close()
        rep['closing_census'] = {'names': len(names), 'same_target': len(same), 'same_target_legal': len(same_legal),
                                 'same_target_names': same[:40]}
        print(json.dumps(rep, default=str), flush=True)
        out.append(rep)
    (HERE / 'extra_check.json').write_text(json.dumps(out, default=str, indent=1) + '\n')


if __name__ == '__main__':
    main()
