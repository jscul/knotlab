"""roles2.py: the necessary-condition search of LAY-TWO-20261201-001 (roles.py), extended to the recorded SHORT-TAKES
treatment with the meeting rule's take.  TWO-TAKE-20261201-001; README.md.

Under SHORT-TAKES (definitions of PARTS-MEET-AGAIN-20261124-001, section 2 item 3; pm.py 836-893) no group is cancelled;
a short member gives its usable loose distinctions to its first births and, to each further birth, an eligible shared
distinction it holds, held at the start of the round by no other parent of that birth, a different one for each birth;
it makes no offshoot.  The meeting rule then adds at most one take (pm.py 894-937).  So a birth may hold old shared
distinctions given by its short parents and one take.  The engine facts used (E1-E5 of LAY-TWO's proof.md) become:

  E1  a loose distinction gets its second holder in the next birth round if it completes, from a child of its holder;
  E2  a birth gets exactly one distinction from each parent: a loose one, or (from a short parent, in a join) a shared
      one; every parent was made in the round before (a member deals everything in the round after its birth);
  E3  at most one rule take, held at least twice at the start of the round, by no parent; a given distinction is held at
      least twice then, by the giver and by no other parent; each giver gives each distinction at most once in a round;
  E4  fresh count from all inputs;
  E5  (whole stage) a rule take is held by a knot meeting every parent; a birth with no rule take had no candidate.

law='one' gives roles.py's model (no given distinctions); law='short' adds them.
Usage: roles2.py STAGE MODE FLOOR LAW [--json OUT]"""
import sys, json, argparse, itertools, time
from pathlib import Path
import z3
z3.set_param('timeout', 300000)      # 300 s per check; a check that runs out is reported 'unknown', never as a none
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'LAY-TWO-20261201-001'))


def model(laws, mode, floor, law='short', census=True):
    n = len(laws)
    P = [tuple(l) for l in laws]
    X = sorted({d for l in P for d in l})
    H = {x: [i for i in range(n) if x in P[i]] for x in X}
    s = z3.Solver()
    one = lambda c: z3.If(c, 1, 0)
    r = [z3.Int('r%d' % i) for i in range(n)]
    st = [r[i] == 0 for i in range(n)]
    role = {(i, x): z3.Int('role_%d_%d' % (i, x)) for x in X for i in H[x]}
    o1 = {x: z3.Bool('o1_%d' % x) for x in X}
    o2 = {x: z3.Bool('o2_%d' % x) for x in X}
    le = {x: z3.Bool('le_%d' % x) for x in X}
    rf = z3.Int('rfinal')
    g = {}            # g[k, x, q]: q gave x to k (SHORT-TAKES)
    gout = {}
    if law == 'short':
        for (k, x) in role:
            for q in H[x]:
                if q != k:
                    g[k, x, q] = z3.Bool('g_%d_%d_%d' % (k, x, q))
            gout[k, x] = z3.Bool('gout_%d_%d' % (k, x)) if mode == 'out' else z3.BoolVal(False)
    gs = {(k, x): z3.Or(*[g[k, x, q] for q in H[x] if q != k], gout.get((k, x), z3.BoolVal(False))) if law == 'short'
          else z3.BoolVal(False) for (k, x) in role}
    for i in range(n):
        s.add(r[i] >= 0, r[i] <= rf)
    s.add(z3.Or(*[r[i] == rf for i in range(n)]))
    for v in role.values():
        s.add(v >= 1, v <= 3)
    if mode == 'whole':
        for x in X:
            s.add(z3.Not(o1[x]), z3.Not(o2[x]))
    # holders: one first, one second (or loose at the end)
    for x in X:
        s.add(z3.Sum([one(role[i, x] == 1) for i in H[x]]) + one(o1[x]) == 1)
        s.add(z3.Sum([one(role[i, x] == 2) for i in H[x]]) + one(o2[x]) + one(le[x]) == 1)
        if len(H[x]) > 1:
            s.add(z3.Not(le[x]))
        else:
            s.add(z3.Implies(le[x], z3.And(role[H[x][0], x] == 1, r[H[x][0]] == rf)))
    # given distinctions: at most one giver, a later holding
    if law == 'short':
        for (k, x) in role:
            s.add(z3.Sum([one(g[k, x, q]) for q in H[x] if q != k] + [one(gout[k, x])]) <= 1)
            s.add(z3.Implies(gs[k, x], role[k, x] == 3))
    # parents
    def recv_from(k, q):
        return [z3.And(role[k, x] == 2, role[q, x] == 1) for x in P[k] if x in P[q]]
    def gave(k, q):
        return [g[k, x, q] for x in P[k] if (k, x, q) in g]
    isparent = {}
    for k in range(n):
        for q in range(n):
            if q != k and set(P[k]) & set(P[q]):
                isparent[k, q] = z3.Or(*(recv_from(k, q) + gave(k, q)))
    par = lambda k, q: isparent.get((k, q), z3.BoolVal(False))
    for (k, q), v in isparent.items():
        s.add(z3.Implies(z3.Not(st[k]), z3.Sum([one(c) for c in recv_from(k, q) + gave(k, q)]) <= 1))   # E2
    # E1 and the giver's round
    for x in X:
        for i in H[x]:
            for j in H[x]:
                if i != j:
                    s.add(z3.Implies(z3.And(role[i, x] == 1, role[j, x] == 2),
                                     z3.Or(z3.And(st[i], st[j]), z3.And(z3.Not(st[j]), r[j] == r[i] + 1))))
    for (k, x, q), v in g.items():
        s.add(z3.Implies(v, z3.And(z3.Not(st[k]), r[q] == r[k] - 1)))
        # the giver is a member that round: it holds a loose distinction dealt that round
        mem = [z3.And(role[q, y] == 1, z3.Or(o2[y], *[z3.And(role[j, y] == 2, z3.Not(st[j])) for j in H[y] if j != q]))
               for y in P[q]]
        s.add(z3.Implies(v, z3.Or(*mem)))
        # held at the start of the round by no other parent
        for q2 in H[x]:
            if q2 not in (k, q):
                s.add(z3.Not(z3.And(v, par(k, q2))))
        # a giver gives a distinction once in a round
        for k2 in H[x]:
            if k2 not in (k, q) and (k2, x, q) in g:
                s.add(z3.Not(z3.And(v, g[k2, x, q])))
    for (k, x), v in gout.items():
        if law == 'short' and mode == 'out':
            for q2 in H[x]:
                if q2 != k:
                    s.add(z3.Not(z3.And(v, par(k, q2))))
    # counts, takes, fresh
    lo = 0 if floor == 'FLOOR0' else 1
    for k in range(n):
        nrecv = z3.Sum([one(role[k, x] == 2) for x in P[k]])
        ngs = z3.Sum([one(gs[k, x]) for x in P[k]])
        nrule = z3.Sum([one(z3.And(role[k, x] == 3, z3.Not(gs[k, x]))) for x in P[k]])
        nfresh = z3.Sum([one(role[k, x] == 1) for x in P[k]])
        s.add(z3.Implies(st[k], z3.Sum([one(role[k, x] == 3) for x in P[k]]) == 0))
        s.add(z3.Implies(z3.Not(st[k]), z3.And(nrecv + ngs >= 1, nrule <= 1)))
        s.add(z3.Implies(z3.And(z3.Not(st[k]), nrecv + ngs == 1), nrecv == 1))      # a one-parent birth is an offshoot
        tot = nrecv + ngs + nrule
        s.add(z3.Implies(z3.Not(st[k]), nfresh == z3.If(3 - tot > lo, 3 - tot, lo)))
        for x in P[k]:
            for q in H[x]:
                if q != k:      # a rule take is held by no parent
                    s.add(z3.Not(z3.And(role[k, x] == 3, z3.Not(gs[k, x]), par(k, q))))
    # a later holder comes after the second holder
    for x in X:
        for k in H[x]:
            later = role[k, x] == 3
            for j in H[x]:
                if j != k:
                    s.add(z3.Implies(z3.And(later, role[j, x] == 2), r[k] > r[j]))
            for i in H[x]:
                if i != k:
                    s.add(z3.Implies(z3.And(later, o2[x], role[i, x] == 1, z3.Not(st[i])), r[k] >= r[i] + 2))
    # the start
    if census:
        for i in range(n):
            loose = [one(z3.And(role[i, x] == 1, z3.Or(z3.BoolVal(False), *[z3.And(role[j, x] == 2, z3.Not(st[j]))
                                                                            for j in H[x] if j != i]))) for x in P[i]]
            s.add(z3.Implies(st[i], z3.Sum(loose) <= 2))
        for i, j in itertools.combinations(range(n), 2):
            common = [x for x in P[i] if x in P[j]]
            if common:
                s.add(z3.Implies(z3.And(st[i], st[j]), z3.Sum([one(z3.And(role[i, x] <= 2, role[j, x] <= 2)) for x in common]) <= 2))
        s.add(z3.Sum([one(v) for v in st]) <= 5)
    if mode == 'whole':
        meets = lambda a, b: bool(set(P[a]) & set(P[b]))
        if census:
            s.add(z3.Sum([one(z3.Or(*[st[i] for i in H[x]])) for x in X]) <= 12)
        def wit_ok(k, w):
            conds = [r[w] < r[k]]
            for q in range(n):
                if q not in (k, w) and (k, q) in isparent and not meets(w, q):
                    conds.append(z3.Not(par(k, q)))
            return z3.And(*conds)
        for k in range(n):
            for x in P[k]:
                wit = [wit_ok(k, w) for w in H[x] if w != k]
                s.add(z3.Implies(z3.And(role[k, x] == 3, z3.Not(gs[k, x])), z3.Or(*wit) if wit else z3.BoolVal(False)))
            norule = z3.And(z3.Not(st[k]), z3.Sum([one(z3.And(role[k, x] == 3, z3.Not(gs[k, x]))) for x in P[k]]) == 0)
            for d in X:
                others = [j for j in H[d] if j != k]
                if not others:
                    continue
                twice = z3.Or(*[z3.And(role[j, d] == 2, r[j] < r[k]) for j in others])
                parent_holds = z3.Or(*[par(k, q) for q in others])
                inp = z3.Or(role[k, d] == 2, gs[k, d]) if d in P[k] else z3.BoolVal(False)
                for w in others:
                    s.add(z3.Implies(norule, z3.Not(z3.And(twice, z3.Not(parent_holds), z3.Not(inp), wit_ok(k, w)))))
    nout = z3.Sum([one(o1[x]) + one(o2[x]) for x in X] + [one(v) for v in gout.values()])
    return dict(s=s, r=r, role=role, g=g, gout=gout, gs=gs, o1=o1, o2=o2, nout=nout, st=st, X=X, H=H, isparent=isparent)


def solve(laws, mode, floor, law='short', census=True, max_out=None):
    M = model(laws, mode, floor, law, census)
    s = M['s']
    if max_out is not None:
        s.add(M['nout'] <= max_out)
    t0 = time.time(); res = s.check()
    out = {'mode': mode, 'floor': floor, 'law': law, 'census': census, 'result': str(res), 'seconds': round(time.time() - t0, 2)}
    if res == z3.sat:
        m = s.model()
        out['rounds_of'] = [m.eval(v).as_long() for v in M['r']]
        out['roles'] = {'%d:%d' % k: m.eval(v).as_long() for k, v in M['role'].items()}
        out['given'] = ['%d:%d:%d' % k for k, v in M['g'].items() if z3.is_true(m.eval(v))]
        out['given_outside'] = ['%d:%d' % k for k, v in M['gout'].items() if z3.is_true(m.eval(v))]
        out['outside'] = {str(x): [z3.is_true(m.eval(M['o1'][x])), z3.is_true(m.eval(M['o2'][x]))] for x in M['X']}
        out['outside_roles'] = m.eval(M['nout']).as_long()
        out['start_knots'] = sum(1 for v in out['rounds_of'] if v == 0)
    return out, M


if __name__ == '__main__':
    import stages
    ap = argparse.ArgumentParser()
    ap.add_argument('stage'); ap.add_argument('mode', choices=['out', 'whole']); ap.add_argument('floor', choices=['FLOOR0', 'FLOOR1'])
    ap.add_argument('law', choices=['one', 'short']); ap.add_argument('--json'); ap.add_argument('--no-census', action='store_true')
    ap.add_argument('--max-out', type=int)
    a = ap.parse_args()
    res, _ = solve(stages.get(a.stage), a.mode, a.floor, a.law, not a.no_census, a.max_out)
    res['stage'] = a.stage
    print(json.dumps({k: v for k, v in res.items() if k not in ('roles', 'outside')}))
    if a.json:
        json.dump(res, open(a.json, 'w'))
