"""Check 2: how far is the deletion-minimal closed stage from the least one?

For a set S on its stage P (at name 200) the closed stage of a core C has exactly C's names (the closure only adds knots
inside them). So the least number of names of any closed stage equals the least |N| such that P restricted to N (every
knot of P inside N) still misses S's eight words; P restricted to N is itself closed, and faithful by the closure lemma.
  (a) random knot-deletion orders (the study's procedure, other orders);
  (b) random name-deletion orders (drop a name with all its knots when the eight words stay missing);
  (c) the exact least |N|, by implicit hitting sets: a candidate N that lets word w back is grown to a maximal name set M
      on which w is still allowed, and every good N must contain a name outside M; a minimum hitting set of these
      complements that misses all eight words is optimal;
  (d) the exact least number of knots of a core, the same way with knots (cut: a minimal correction set of knots).
Run from the repository root:
  prlimit --as=8589934592 .venv/bin/python -B research/STOCK-CLOSURE-20261209-001/referee-R1/check2_minimum.py OUT.json ORDERS EXACT_NAME_IDXS EXACT_KNOT_IDXS IDX...
(EXACT_*_IDXS are comma-separated; the exact least-knots search can stall inside one hitting-set call, so it is run only on
the smallest sets, each in its own process under a timeout.)
"""
from pathlib import Path
import json
import random
import sys
import time

from pysat.examples.hitman import Hitman

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rlib as R   # noqa: E402

sets = json.loads(R.SETS.read_text())


def restricted_keeps(sel, P, Nset, wl):
    on = [i for i, t in enumerate(P) if set(t) <= Nset]
    return not any(sel.sat(on, lits) for lits in wl), on


def name_deletion(P, S, wl, order, sel):
    N = {v for t in P for v in t}
    for u in order:
        if u in S:
            continue
        N.discard(u)
        if not restricted_keeps(sel, P, N, wl)[0]:
            N.add(u)
    return N


def grow_names(sel, P, N, lits, rng):
    """Maximal M >= N with P|M and the word satisfiable (N itself must be satisfiable with the word)."""
    M = set(N)
    on = [i for i, t in enumerate(P) if set(t) <= M]
    assert sel.sat(on, lits)
    model = sel.s.get_model()
    val = {v: model[v] > 0 for v in {x for t in P for x in t}}
    rest = sorted({v for t in P for v in t} - M); rng.shuffle(rest)
    for u in rest:
        new = [i for i, t in enumerate(P) if u in t and set(t) <= M | {u}]
        if all(not (val[P[i][0]] == val[P[i][1]] == val[P[i][2]]) for i in new):
            M.add(u); on += new; continue
        if sel.sat(on + new, lits):
            model = sel.s.get_model(); val = {v: model[v] > 0 for v in val}
            M.add(u); on += new
    return M


def least_names(P, S, wl, seed=0, limit=240):
    rng = random.Random(seed)
    sel = R.Sel(P)
    universe = sorted({v for t in P for v in t} - set(S))
    hm = Hitman(htype='sorted')
    it = 0; t0 = time.time(); cuts = 0
    best_upper = None
    while True:
        it += 1
        hs = hm.get()
        if hs is None:
            return {'status': 'infeasible'}
        N = set(S) | set(hs)
        bad = []
        on = [i for i, t in enumerate(P) if set(t) <= N]
        for lits in wl:
            if sel.sat(on, lits):
                bad.append(lits)
        if not bad:
            sel.close(); hm.delete()
            return {'status': 'optimal', 'names': len(N), 'set': sorted(N), 'iterations': it, 'cuts': cuts,
                    'seconds': round(time.time() - t0, 1)}
        for lits in bad:
            M = grow_names(sel, P, N, lits, rng)
            comp = [u for u in universe if u not in M]
            assert comp, 'the whole stage allows a missed word'
            hm.hit(comp); cuts += 1
        if time.time() - t0 > limit:
            sel.close(); hm.delete()
            return {'status': 'stopped', 'lower_bound_names': len(S) + len(hs), 'iterations': it, 'cuts': cuts}


def least_knots(P, S, wl, seed=0, limit=240):
    rng = random.Random(seed)
    sel = R.Sel(P)
    hm = Hitman(htype='sorted')
    it = 0; t0 = time.time(); cuts = 0
    while True:
        it += 1
        on = sorted(hm.get())
        bad = [lits for lits in wl if sel.sat(on, lits)]
        if not bad:
            sel.close(); hm.delete()
            C = [P[i] for i in on]
            return {'status': 'optimal', 'knots': len(C), 'names': len({v for t in C for v in t}), 'core': C,
                    'iterations': it, 'cuts': cuts, 'seconds': round(time.time() - t0, 1)}
        for lits in bad:
            # grow a maximal satisfiable set of knots containing `on`; the rest is a correction set to hit
            mss = set(on)
            assert sel.sat(sorted(mss), lits)
            model = sel.s.get_model()
            rest = [i for i in range(len(P)) if i not in mss]; rng.shuffle(rest)
            for i in rest:
                a, b, c = P[i]
                if not (model[a] > 0) == (model[b] > 0) == (model[c] > 0):
                    mss.add(i); continue
                if sel.sat(sorted(mss | {i}), lits):
                    mss.add(i); model = sel.s.get_model()
            mcs = [i for i in range(len(P)) if i not in mss]
            hm.hit(mcs); cuts += 1
        if time.time() - t0 > limit:
            sel.close(); hm.delete()
            return {'status': 'stopped', 'lower_bound_knots': len(on), 'iterations': it, 'cuts': cuts}


def main():
    out = Path(sys.argv[1]); orders = int(sys.argv[2]); exact = {int(x) for x in sys.argv[3].split(',') if x}
    knots_exact = {int(x) for x in sys.argv[4].split(',') if x}
    idxs = [int(x) for x in sys.argv[5:]]
    res = []
    for idx in idxs:
        r = sets[idx]; h, S, miss = r['history'], r['set'], sorted(r['missing'])
        P = R.stage(h)
        wl = [[R.L(v, int(b)) for v, b in zip(S, w)] for w in miss]
        theirs = json.loads((R.OUT / f'{idx}.json').read_text())
        rec = {'index': idx, 'history': h, 'set': S, 'study_least_names': theirs[theirs['least']]['closed_names'],
               'study_least_knots': theirs[theirs['least']]['closed_knots']}
        t0 = time.time()
        kn = []
        for k in range(orders):
            order = list(range(len(P))); random.Random(1000 + k).shuffle(order)
            C = [P[i] for i in R.deletion_core(P, S, miss, order)]
            CL = R.implied_closure(P, C)
            kn.append((len({v for t in CL for v in t}), len(CL)))
        rec['random_knot_orders'] = {'orders': orders, 'min_names': min(kn)[0], 'min': min(kn),
                                     'median_names': sorted(x[0] for x in kn)[len(kn) // 2], 'max_names': max(kn)[0]}
        sel = R.Sel(P)
        nn = []
        names = sorted({v for t in P for v in t})
        for k in range(orders):
            order = names[:]; random.Random(5000 + k).shuffle(order)
            nn.append(len(name_deletion(P, S, wl, order, sel)))
        for label, order in (('names_high_first', names[::-1]), ('names_low_first', names)):
            rec[label] = len(name_deletion(P, S, wl, order, sel))
        sel.close()
        rec['random_name_orders'] = {'orders': orders, 'min_names': min(nn), 'median_names': sorted(nn)[len(nn) // 2], 'max_names': max(nn)}
        rec['heuristic_seconds'] = round(time.time() - t0, 1)
        print(idx, h, S, rec, flush=True)
        if idx in exact:
            rec['least_names_exact'] = least_names(P, S, wl)
            print(' exact names', rec['least_names_exact'], flush=True)
            if rec['least_names_exact'].get('status') == 'optimal':
                N = set(rec['least_names_exact']['set'])
                PN = [t for t in P if set(t) <= N]
                rec['least_names_exact']['restricted_knots'] = len(PN)
                rec['least_names_exact']['restricted_keeps_eight'] = R.missing_words(PN, S) == miss
                rec['least_names_exact']['restricted_parts_free'] = R.parts_free(PN, S)
                rec['least_names_exact']['restricted_faithful'] = R.faithful(PN)[0]
                rec['least_names_exact']['restricted'] = PN
            if idx in knots_exact:
                rec['least_knots_exact'] = least_knots(P, S, wl)
                print(' exact knots', {k: v for k, v in rec['least_knots_exact'].items() if k != 'core'}, flush=True)
        res.append(rec)
        out.write_text(json.dumps(res, indent=1) + '\n')


if __name__ == '__main__':
    main()
