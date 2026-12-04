"""joined.py: towers joined by knots on their held tops.  TOWERS-JOINED-20261203-001.

N separate towers (P6^2 or S6^2, 27 distinctions each, sharing nothing).  In each, the C top reading is held through the
tower's own pairs by the 19-birth construction of HELD-READING's referee (`proof_check.build(pattern, 'old rows')`: the
knots (A[p], B[p], o) and two odd chains of knots on the pairs' members and o).  The held outputs are the slots of an
upper pattern U^k (U = P6 or S6; k = 1 for nine towers, k = 2 for 27): its laws are knots on the outputs.  With k = 2
the upper stage's own C top is held the same way, through the upper pairs (the outputs at upper slots A[p], B[p]), by a
second 19-birth construction with a new output O.  (With k = 1 it cannot be: the upper C top is a bottom-layer reading of
the upper pattern, refused by Lemma T; recorded as a check.)
Read, all on the towers' own readings (each tower's C top, its block majorities):
  - the gate on the whole stage (and on every prefix for nine towers: towers, holdings, upper laws, upper holding);
  - each output equal to its tower's C top; the upper top (block majorities of the upper groups, computed from the
    towers' C top readings) bound; with k = 2, O equal to the upper C top in every state;
  - laws needed: each lower (tower) law and each upper law, removed in turn: is the upper top still bound?  with k = 2,
    is O still equal to the upper C top?  each tower's laws at its own top;
  - which outside knots are needed for the upper top.
Usage: joined.py N TOWER_PATTERN UPPER_PATTERN OUT.json"""
import sys, json, itertools, time
from pathlib import Path
from pysat.solvers import Solver
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/TOWER-AMONG-20261203-001'))
sys.path.insert(0, str(ROOT / 'research/HELD-READING-20261203-001/referee-R1'))
import among as am
import proof_check as pc

S6 = [(0, 3, 6), (0, 3, 7), (1, 4, 6), (1, 4, 7), (2, 5, 6), (2, 5, 8)]
PAT = {'P6': am.P6, 'S6': S6}


def holding(pattern, names):
    """the 19-birth construction on a P6^2 / S6^2 whose distinction j (1..27, the builder's numbering: A 1-9, B 10-18,
    C 19-27) is names[j]; output name names[28]; returns (laws, births)"""
    base, batches, output = pc.build(pattern, 'old rows')
    m = lambda x: names[x]
    return ([tuple(sorted(m(x) for x in k)) for k in base],
            [tuple(sorted(m(x) for x in k)) for b in batches for k in b])


def build(N, tp, up):
    k = 1 if N == 9 else 2
    nxt = 0; laws = []; births = []; outs = []; groups = []
    for t in range(N):
        names = {j: nxt + j - 1 for j in range(1, 28)}; names[28] = nxt + 27
        L, B = holding(tp, names)
        laws.append(L); births.append(B); outs.append(nxt + 27)
        groups.append([[nxt + i for i in range(9 * g, 9 * g + 9)] for g in range(3)])
        nxt += 28
    # the upper pattern U^k on the outputs: slot s (group g holds slots g*3^k ..) is the output of tower s
    upat, nslots = am.stage(k, PAT[up])
    assert nslots == N
    upper = [tuple(sorted(outs[s] for s in l)) for l in upat]
    uhold = []; O = None
    if k == 2:
        names = {j: outs[j - 1] for j in range(1, 28)}; names[28] = nxt; O = nxt; nxt += 1
        ulaws, uhold = holding(up, names)
        assert sorted(ulaws) == sorted(upper), 'the builder numbers slots as am.stage does'
    return laws, births, upper, uhold, outs, groups, O, k


def main(N, tp, up, outname):
    t0 = time.time()
    laws, births, upper, uhold, outs, groups, O, k = build(N, tp, up)
    tower_laws = [x for L in laws for x in L]
    knots = tower_laws + [x for B in births for x in B] + upper + uhold
    nT = len(tower_laws); nH = sum(len(B) for B in births); nU = len(upper)
    d = {'towers': N, 'tower pattern': tp, 'upper pattern': up, 'tower laws': nT, 'holding births': nH,
         'upper laws': nU, 'upper holding births': len(uhold)}
    ok = am.faithful(knots)
    d['whole stage through the gate'] = ok
    if not ok:
        d['why'] = am.why_refused(knots)
    if ok and N <= 9:
        first = None
        for j in range(nT + 1, len(knots) + 1):
            if not am.faithful(knots[:j]):
                first = j - nT; break
        d['first refused outside birth (every prefix read)'] = first
    if k == 1:
        # can the upper C top (a bottom-layer reading of the upper pattern) be held? its first gadget knot
        zs = [outs[s] for s in range(6, 9)]
        g = (zs[0], zs[1], max(max(t) for t in knots) + 1)
        d['upper C top: first gadget knot kept'] = am.faithful(knots + [tuple(sorted(g))])
    # readings
    V = max(x for t in knots for x in t) + 1
    sel = [V + 1 + i for i in range(len(knots))]
    cl = am.clauses(knots, sel)
    nxt = [sel[-1] + 1]
    def maj(a, b, c):
        o = nxt[0]; nxt[0] += 1
        for x, y in itertools.combinations((a, b, c), 2):
            cl.append([-x, -y, o]); cl.append([x, y, -o])
        return o
    def reduce(lits):
        while len(lits) > 1:
            lits = [maj(*lits[3 * i:3 * i + 3]) for i in range(len(lits) // 3)]
        return lits[0]
    ctop = [reduce([x + 1 for x in g[2]]) for g in groups]          # each tower's C top reading
    ttops = [[reduce([x + 1 for x in g[0]]), reduce([x + 1 for x in g[1]]), c] for g, c in zip(groups, ctop)]
    side = N // 3
    utop = [reduce(ctop[g * side:(g + 1) * side]) for g in range(3)]   # the upper top, from the towers' readings
    s = Solver(name='g4', bootstrap_with=cl)
    allsel = list(sel)
    def bound(act, trip):
        return not (s.solve(assumptions=act + [-x for x in trip]) or s.solve(assumptions=act + list(trip)))
    def equal(act, a, b):
        return not (s.solve(assumptions=act + [a, -b]) or s.solve(assumptions=act + [-a, b]))
    d['outputs equal the C tops'] = all(equal(allsel, c, o + 1) for c, o in zip(ctop, outs))
    d['upper top bound'] = bound(allsel, utop)
    d['upper top bound without the upper laws'] = bound(allsel[:nT + nH] + allsel[nT + nH + nU:], utop)
    without = lambda i: [x for j, x in enumerate(allsel) if j != i]
    need_t = [i for i in range(nT) if not bound(without(i), utop)]
    need_u = [i for i in range(nT + nH, nT + nH + nU) if not bound(without(i), utop)]
    need_h = [i for i in range(nT, nT + nH) if not bound(without(i), utop)]
    d['tower laws needed at the upper top'] = '%d of %d' % (len(need_t), nT)
    d['upper laws needed at the upper top'] = '%d of %d' % (len(need_u), nU)
    d['holding births needed at the upper top'] = '%d of %d' % (len(need_h), nH)
    d['each tower: laws needed at its own top (min, max)'] = (
        min(sum(1 for i in range(36 * t, 36 * t + 36) if not bound(without(i), ttops[t])) for t in range(min(N, 3))),
        max(sum(1 for i in range(36 * t, 36 * t + 36) if not bound(without(i), ttops[t])) for t in range(min(N, 3))))
    if k == 2:
        uc = utop[2]
        d['O equals the upper C top (from the tower readings)'] = equal(allsel, uc, O + 1)
        brk_t = [i for i in range(nT) if not equal(without(i), uc, O + 1)]
        brk_u = [i for i in range(nT + nH, nT + nH + nU) if not equal(without(i), uc, O + 1)]
        d['tower laws whose removal breaks O = upper C top'] = '%d of %d' % (len(brk_t), nT)
        d['upper laws whose removal breaks O = upper C top'] = '%d of %d' % (len(brk_u), nU)
        last = list(range(nT + nH + nU, len(knots)))
        d['upper top bound without the upper holding'] = bound([x for j, x in enumerate(allsel) if j not in set(last)], utop)
    d['seconds'] = round(time.time() - t0, 1)
    json.dump(d, open(HERE / outname, 'w'), indent=1)
    print(json.dumps(d), flush=True)


if __name__ == '__main__':
    main(int(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4])
