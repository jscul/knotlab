"""upper.py: a knot on the held C top readings of three separate towers.  HOLD-STRICT-20261203-001
(the advisor's direction 1 at this study's close, its first step).

Three copies of P6^2, sharing no distinction.  In each, the C top reading is held by the referee's 19-birth construction
through the tower's own pairs (HELD-READING referee, `proof_check.build(..., 'old rows')`: the knots (A[p], B[p], o) and
two chains of knots on the pairs' members and o), which keeps all 36 laws needed; as a control, by its 64-birth
construction with fresh pairs ('fresh rows'), which holds without the tower.  Then one knot on the three outputs.
Read: the gate on every prefix (the towers' laws, then each tower's births, then the upper knot); each output equal to
its tower's C top reading; whether the three C top readings are bound (never all equal); for each of the 108 tower laws,
whether removing it frees them (needed for the knot one layer up); each tower's laws needed at its own top.
Usage: upper.py OUT.json"""
import sys, json, itertools
from pathlib import Path
from pysat.solvers import Solver
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/TOWER-AMONG-20261203-001'))
sys.path.insert(0, str(ROOT / 'research/HELD-READING-20261203-001/referee-R1'))
import among as am
import proof_check as pc


def three(mode):
    """the stage: three towers with their holdings, then the upper knot; returns (knots, tower law indices, outputs,
    C groups, A/B/C groups per tower, prefix ends)"""
    knots, tl, outs, groups = [], [], [], []
    off = 0
    births = []
    for t in range(3):
        base, batches, output = pc.build('P6', mode)
        allv = sorted({x for k in base for b in [base] + batches for k in b for x in k})
        m = {x: off + i for i, x in enumerate(allv)}
        tl += list(range(len(knots), len(knots) + len(base)))
        knots += [tuple(sorted(m[x] for x in k)) for k in base]
        births.append([tuple(sorted(m[x] for x in k)) for b in batches for k in b])
        outs.append(m[output])
        groups.append(([m[1 + i] for i in range(9)], [m[10 + i] for i in range(9)], [m[19 + i] for i in range(9)]))
        off += len(allv)
    n_laws = len(knots)
    for b in births:
        knots += b
    knots.append(tuple(sorted(outs)))
    return knots, tl, n_laws, outs, groups


def main(outname):
    res = {}
    for mode in ('old rows', 'fresh rows'):
        knots, tl, n_laws, outs, groups = three(mode)
        d = {'outside knots': len(knots) - n_laws}
        first = None
        for k in range(n_laws + 1, len(knots) + 1):
            if not am.faithful(knots[:k]):
                first = k - n_laws; break
        d['first refused outside birth'] = first
        if first is not None:
            d['why'] = am.why_refused(knots[:n_laws + first])
        V = max(x for k in knots for x in k) + 1
        sel = [V + 1 + i for i in range(len(knots))]
        cl = am.clauses(knots, sel)
        nxt = [sel[-1] + 1]
        def maj(a, b, c):
            o = nxt[0]; nxt[0] += 1
            for x, y in itertools.combinations((a, b, c), 2):
                cl.append([-x, -y, o]); cl.append([x, y, -o])
            return o
        def top(dists):
            level = [x + 1 for x in dists]
            while len(level) > 1:
                level = [maj(*level[3 * i:3 * i + 3]) for i in range(len(level) // 3)]
            return level[0]
        ctop = [top(g[2]) for g in groups]
        tops = [[top(g[0]), top(g[1]), c] for g, c in zip(groups, ctop)]
        s = Solver(name='g4', bootstrap_with=cl)
        allsel = list(sel)
        def bound(act, trip):
            return not (s.solve(assumptions=act + [-x for x in trip]) or s.solve(assumptions=act + list(trip)))
        d['outputs equal the C top readings'] = [not (s.solve(assumptions=allsel + [c, -(o + 1)]) or
                                                      s.solve(assumptions=allsel + [-c, o + 1])) for c, o in zip(ctop, outs)]
        d['three C top readings bound'] = bound(allsel, ctop)
        d['three C top readings bound without the upper knot'] = bound(allsel[:-1], ctop)
        need = [i for i in tl if not bound([x for j, x in enumerate(allsel) if j != i], ctop)]
        d['tower laws needed for the knot one layer up (of 108)'] = len(need)
        oi = list(range(n_laws, len(knots)))
        need_o = [i for i in oi if not bound([x for j, x in enumerate(allsel) if j != i], ctop)]
        d['outside knots needed for the knot one layer up'] = '%d of %d' % (len(need_o), len(oi))
        # the outside knots not needed: which kind (anchors (A[p], B[p], o), chain knots, fresh rows, the upper knot)
        kinds = {}
        for i in oi:
            if i in need_o:
                continue
            k = knots[i]; o = [x for x in outs if x in k]
            kind = 'upper knot' if k == tuple(sorted(outs)) else ('touches an output' if o else 'fresh rows')
            kinds[kind] = kinds.get(kind, 0) + 1
        d['outside knots not needed, by kind'] = kinds
        own = []
        for t in range(3):
            own.append(sum(1 for i in tl[36 * t:36 * (t + 1)] if not bound([x for j, x in enumerate(allsel) if j != i], tops[t])))
        d['each tower: laws needed at its own top'] = own
        d['each tower top bound'] = [bound(allsel, tp) for tp in tops]
        res[mode] = d
        print(mode, d, flush=True)
    json.dump(res, open(HERE / outname, 'w'), indent=1)


if __name__ == '__main__':
    main(sys.argv[1])
