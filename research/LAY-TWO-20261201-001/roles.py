"""roles.py: can an order of births under the meeting rule lay a given stage?  LAY-TWO-20261201-001; README.md.

A necessary-condition search (z3) over the roles a stage's laws could play in a growth under the recorded meeting-rule
forms (pm.py with take MET, CANCEL-OFFSHOOT, RELEASE, no FILLERS, FLOOR0 or FLOOR1), from a start in which every
distinction has one or two holders.  Each holder of a distinction is its first holder (a start knot, or the birth that made
it fresh), its second holder (a start knot sharing it, or the birth that received it loose, a child of the first, made
in the next round), or a later holder (a birth that took it).  The engine facts used, each cited in README.md:

  E1  every usable loose distinction is dealt in the round after it appears, to exactly one birth, whose parent holds it;
  E2  a birth receives exactly one distinction from each parent (that a join's parents were made in the same round
      follows from E1's immediate dealing);
  E3  a birth takes at most one distinction, held twice or more at the start of the round and by none of its parents;
  E4  a birth with p parents and t takes gets 3 - p - t fresh distinctions (FLOOR0) or max(3 - p - t, 1) (FLOOR1);
  E5  (whole stage only) a take is held by a knot that meets every parent; a birth with no take had no candidate.

Modes:
  out    outside laws allowed without limit: a distinction's first or second holder may be a law outside the stage
         (an "outside role"), and E5 is dropped (an outside law may be the knot that meets the parents).  A "none" here
         covers every number of outside laws.
  whole  the given laws are the whole stage: no outside role, the start is the stage's laws of round 0 (at most five,
         census sizes), and E5 holds.

Usage: roles.py STAGE MODE FLOOR [--max-out K] [--rounds R] [--json OUT]
  STAGE  a JSON file with "laws" (lists of three distinctions), or one of the built-in names (see stages.py)."""
import sys, json, argparse, itertools, time
from collections import defaultdict
import z3
z3.set_param('timeout', 300000)      # 300 s per check; a check that runs out is reported 'unknown', never as a none


class Tracked:
    """A solver whose constraints are grouped by the engine fact they encode, so an unsatisfiable core names facts."""
    def __init__(self):
        self.s = z3.Solver(); self.fam = 'BASE'; self.lits = {}
    def add(self, *cs):
        if self.fam not in self.lits:
            self.lits[self.fam] = z3.Bool('fam_' + self.fam)
        self.s.add(z3.Implies(self.lits[self.fam], z3.And(*cs)))
    def core(self):
        res = self.s.check(*self.lits.values())
        return str(res), sorted(str(c)[4:] for c in self.s.unsat_core()) if res == z3.unsat else None


def model(laws, mode, floor, rounds, max_out=None, census=True, track=False, e1='exact', max_take=1):
    """e1='later' and max_take=2 are probes of the settings the result rests on (README.md, 'Which settings'), not laws."""
    n = len(laws)
    X = sorted({d for l in laws for d in l})
    H = {x: [i for i in range(n) if x in laws[i]] for x in X}
    s = Tracked() if track else z3.Solver()
    fam = lambda name: setattr(s, 'fam', name) if track else None
    r = [z3.Int('r%d' % i) for i in range(n)]
    st = [r[i] == 0 for i in range(n)]
    role = {(i, x): z3.Int('role_%d_%d' % (i, x)) for x in X for i in H[x]}      # 1 first, 2 second, 3 later (a take)
    o1 = {x: z3.Bool('o1_%d' % x) for x in X}
    o2 = {x: z3.Bool('o2_%d' % x) for x in X}
    le = {x: z3.Bool('le_%d' % x) for x in X}        # still loose when the stage is read (one holder only)
    rf = z3.Int('rfinal')
    for i in range(n):
        s.add(r[i] >= 0, r[i] <= rf)
        if rounds is not None:
            s.add(r[i] <= rounds)
    s.add(z3.Or(*[r[i] == rf for i in range(n)]))
    for (i, x), v in role.items():
        s.add(v >= 1, v <= 3)
    if mode == 'whole':
        for x in X:
            s.add(z3.Not(o1[x]), z3.Not(o2[x]))
    one = lambda c: z3.If(c, 1, 0)
    fam('HOLDERS')
    # each distinction has exactly one first holder and one second holder (a law of the stage, or an outside role)
    for x in X:
        s.add(z3.Sum([one(role[i, x] == 1) for i in H[x]]) + one(o1[x]) == 1)
        s.add(z3.Sum([one(role[i, x] == 2) for i in H[x]]) + one(o2[x]) + one(le[x]) == 1)
        if len(H[x]) > 1:
            s.add(z3.Not(le[x]))
        else:      # a loose distinction at the end: its holder made it fresh in the last round
            i = H[x][0]
            s.add(z3.Implies(le[x], z3.And(role[i, x] == 1, r[i] == rf)))
    nout = z3.Sum([one(o1[x]) + one(o2[x]) for x in X])
    if max_out is not None:
        s.add(nout <= max_out)
    P = laws
    fam('E2E3E4-COUNTS')
    for i in range(n):
        nrecv = z3.Sum([one(role[i, x] == 2) for x in P[i]])
        ntake = z3.Sum([one(role[i, x] == 3) for x in P[i]])
        nfresh = z3.Sum([one(role[i, x] == 1) for x in P[i]])
        s.add(z3.Implies(st[i], ntake == 0))                                       # a start knot takes nothing
        s.add(z3.Implies(z3.Not(st[i]), z3.And(nrecv >= 1, ntake <= max_take)))  # E2, E3
        lo = 0 if floor == 'FLOOR0' else 1                                         # E4
        s.add(z3.Implies(z3.Not(st[i]), nfresh == z3.If(3 - nrecv - ntake > lo, 3 - nrecv - ntake, lo)))
    fam('E1')
    # E1: the second holder is the first's child, one round later, unless both are start knots
    for x in X:
        for i in H[x]:
            for j in H[x]:
                if i == j:
                    continue
                s.add(z3.Implies(z3.And(role[i, x] == 1, role[j, x] == 2),
                                 z3.Or(z3.And(st[i], st[j]), z3.And(z3.Not(st[j]), r[j] == r[i] + 1 if e1 == 'exact' else r[j] >= r[i] + 1))))
    fam('LATER')
    # a later holder comes after the second holder has been made
    for x in X:
        for k in H[x]:
            later = role[k, x] == 3
            for j in H[x]:
                if j != k:
                    s.add(z3.Implies(z3.And(later, role[j, x] == 2), r[k] > r[j]))
            for i in H[x]:
                if i != k:
                    # outside second holder: a child of a born first holder is made one round after it
                    s.add(z3.Implies(z3.And(later, o2[x], role[i, x] == 1, z3.Not(st[i])), r[k] >= r[i] + 2))   # also for e1='later'
    fam('E2E3-PARENTS')
    # E2: one distinction from each parent; E3: no parent holds the take
    for k in range(n):
        for x, y in itertools.permutations(P[k], 2):
            for q in H[x]:
                if q != k and q in H[y]:
                    s.add(z3.Not(z3.And(z3.Not(st[k]), role[k, x] == 2, role[k, y] == 2, role[q, x] == 1, role[q, y] == 1)))
                    s.add(z3.Not(z3.And(role[k, y] == 3, role[k, x] == 2, role[q, x] == 1)))
    fam('CENSUS')
    # the start
    for i in range(n):
        loose = []
        for x in P[i]:
            loose.append(z3.If(z3.And(role[i, x] == 1, z3.Or(z3.BoolVal(False), *[z3.And(role[j, x] == 2, z3.Not(st[j]))
                                                                                 for j in H[x] if j != i])), 1, 0))
        if census:
            s.add(z3.Implies(st[i], z3.Sum(loose) <= 2))
    for i, j in itertools.combinations(range(n), 2):
        common = [x for x in P[i] if x in P[j]]
        if common and census:
            s.add(z3.Implies(z3.And(st[i], st[j]), z3.Sum([one(z3.And(role[i, x] <= 2, role[j, x] <= 2)) for x in common]) <= 2))
    nstart = z3.Sum([one(st[i]) for i in range(n)])
    if census:
        s.add(nstart <= 5)
    if mode == 'whole':
        meets = lambda a, b: bool(set(P[a]) & set(P[b]))
        sdist = z3.Sum([one(z3.Or(*[st[i] for i in H[x]])) for x in X])
        if census:
            s.add(sdist <= 12)
        parent = {}
        for k in range(n):
            for q in range(n):
                if q == k or not meets(k, q):
                    continue
                parent[k, q] = z3.Or(*[z3.And(role[k, y] == 2, role[q, y] == 1) for y in P[k] if y in P[q]])
        def is_parent(k, q):
            return parent.get((k, q), z3.BoolVal(False))
        fam('E5A')
        # E5a: a take is held at the start of the round by a knot that meets every parent
        for k in range(n):
            for x in P[k]:
                wit = []
                for w in H[x]:
                    if w == k:
                        continue
                    conds = [r[w] < r[k]]
                    for q in range(n):
                        if q != k and q != w and (k, q) in parent and not meets(w, q):
                            conds.append(z3.Not(is_parent(k, q)))
                    wit.append(z3.And(*conds))
                s.add(z3.Implies(role[k, x] == 3, z3.Or(*wit) if wit else z3.BoolVal(False)))
        fam('E5B')
        # E5b: a born law without a take had no candidate
        for k in range(n):
            notake = z3.And(z3.Not(st[k]), z3.Sum([one(role[k, x] == 3) for x in P[k]]) == 0)
            for d in X:
                twice = z3.Or(*[z3.And(role[j, d] == 2, r[j] < r[k]) for j in H[d] if j != k]) if any(j != k for j in H[d]) else z3.BoolVal(False)
                parent_holds = z3.Or(*[is_parent(k, q) for q in H[d] if q != k]) if H[d] else z3.BoolVal(False)
                for w in H[d]:
                    if w == k:
                        continue
                    conds = [r[w] < r[k]]
                    for q in range(n):
                        if q != k and q != w and (k, q) in parent and not meets(w, q):
                            conds.append(z3.Not(is_parent(k, q)))
                    cand = z3.And(twice, z3.Not(parent_holds), *conds)
                    s.add(z3.Implies(notake, z3.Not(cand)))
        # every law has a parent or is a start knot, and some law is made (the start is not the whole stage)
    return s, r, role, o1, o2, nout, nstart, X, H


def solve(laws, mode, floor, rounds=40, max_out=None, census=True, minimize=True, e1='exact', max_take=1):
    s, r, role, o1, o2, nout, nstart, X, H = model(laws, mode, floor, rounds, max_out, census, e1=e1, max_take=max_take)
    t0 = time.time()
    res = s.check()
    out = {'mode': mode, 'floor': floor, 'rounds': rounds, 'max_out': max_out, 'census': census, 'result': str(res)}
    if res == z3.sat and mode == 'out' and minimize:
        best = s.model().eval(nout).as_long()
        while best > 0:
            s.push(); s.add(nout <= best - 1)
            if s.check() == z3.sat:
                best = s.model().eval(nout).as_long(); s.pop()
                s.add(nout <= best)          # keep the bound found
            else:
                s.pop(); break
        s.add(nout <= best)
        assert s.check() == z3.sat
        out['min_outside_roles'] = best
    if s.check() == z3.sat:
        m = s.model()
        out['rounds_of'] = [m.eval(v).as_long() for v in r]
        out['roles'] = {'%d:%d' % k: m.eval(v).as_long() for k, v in role.items()}
        out['outside'] = {str(x): [bool(m.eval(o1[x])), bool(m.eval(o2[x]))] for x in X}
        out['outside_roles'] = m.eval(nout).as_long()
        out['start_knots'] = m.eval(nstart).as_long()
    out['seconds'] = round(time.time() - t0, 2)
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('stage'); ap.add_argument('mode', choices=['out', 'whole']); ap.add_argument('floor', choices=['FLOOR0', 'FLOOR1'])
    ap.add_argument('--max-out', type=int); ap.add_argument('--rounds', type=int, default=None); ap.add_argument('--json')
    ap.add_argument('--no-census', action='store_true')
    a = ap.parse_args()
    import stages
    laws = stages.get(a.stage)
    res = solve(laws, a.mode, a.floor, a.rounds, a.max_out, not a.no_census)
    res['stage'] = a.stage
    print(json.dumps({k: v for k, v in res.items() if k not in ('roles',)}))
    if a.json:
        json.dump(res, open(a.json, 'w'))
