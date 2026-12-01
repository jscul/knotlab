"""carriers.py: is there any crossing two-layer carrier that a growth under the meeting rule can contain?
ANY-CARRIER-20261201-001; README.md.

The family.  Nine blocks of three read distinctions (block b holds 3b, 3b+1, 3b+2) in three upper groups (blocks 0-2,
3-5, 6-8).  A crossing triple takes one block from each group (27 of them).  A carrier is a set of raw three-place
not-all-equal laws, each a crossing law on the nine members of one crossing triple's blocks (one member from each
block; 729 possible), such that:
  - the crossing triples that carry laws bind the top on free readings: every one of the 64 middle words with at most
    one 1 in each upper group is constant on some such triple (A334's crossing reading);
  - each such triple is bound by its own laws (a direct cover): every one of the 64 raw words on its nine members with at
    most one 1 in each block is constant on one of its laws.
Then the top excludes 000 and 111 on the carrier's allowed states.  The search lets z3 choose the carrier and, at the
same time, the roles and rounds of a growth under the meeting rule (LAY-TWO's conditions E1-E4, roles.py), so a
solution is a carrier together with an assignment meeting the necessary conditions, and "unsat" means no carrier of the
family lies in any stage the rule grows.

Modes as in roles.py: 'out' (any outside laws; read distinctions no carrier law holds are left to them), 'whole' (the
carrier is the whole stage, so every read distinction is held by it; no outside role).
Usage: carriers.py MODE FLOOR [--census] [--json OUT] [--seconds S]"""
import sys, json, argparse, itertools, time
import z3


def triples():
    return [(i, j, k) for i in range(3) for j in range(3, 6) for k in range(6, 9)]


def build(mode, floor, census=False, law='one', max_laws=None, fix_triples=None, fix_laws=None, top=True):
    """fix_laws: a set of raw laws to fix as the carrier; top=False drops the top binding (controls only)."""
    T = triples()
    L = []            # potential raw laws: (triple index, (x, y, z))
    for ti, (i, j, k) in enumerate(T):
        if fix_triples is not None and ti not in fix_triples:
            continue          # with the triples fixed, only their laws can be present
        for a, b, c in itertools.product(range(3), repeat=3):
            L.append((ti, (3 * i + a, 3 * j + b, 3 * k + c)))
    n = len(L)
    P = [l for _, l in L]
    H = {x: [q for q in range(n) if x in P[q]] for x in range(27)}
    s = z3.Solver()
    one = lambda c: z3.If(c, 1, 0)
    tri = [z3.Bool('t%d' % t) for t in range(len(T))]
    pres = [z3.Bool('p%d' % q) for q in range(n)]
    for q, (ti, _) in enumerate(L):
        s.add(z3.Implies(pres[q], tri[ti]))
    if fix_triples is not None:
        for ti in range(len(T)):
            s.add(tri[ti] == (ti in fix_triples))
    if fix_laws is not None:
        fl = {tuple(sorted(l)) for l in fix_laws}
        for q in range(n):
            s.add(pres[q] == (tuple(sorted(P[q])) in fl))
    # the top is bound by the triples: middle words with at most one 1 per upper group
    for m in (itertools.product(*[[None, 0, 1, 2]] * 3) if top else []):
        ones = {g * 3 + m[g] for g in range(3) if m[g] is not None}
        s.add(z3.Or(*[tri[ti] for ti, t in enumerate(T) if len({(b in ones) for b in t}) == 1]))
    # each triple carrying laws is bound by its own laws
    for ti, t in enumerate(T):
        mine = [q for q in range(n) if L[q][0] == ti]
        if not mine:
            s.add(z3.Not(tri[ti])); continue
        for w in itertools.product(*[[None, 0, 1, 2]] * 3):
            ones = {3 * t[g] + w[g] for g in range(3) if w[g] is not None}
            s.add(z3.Implies(tri[ti], z3.Or(*[pres[q] for q in mine if len({(x in ones) for x in P[q]}) == 1])))
    if max_laws is not None:
        s.add(z3.Sum([one(p) for p in pres]) <= max_laws)
    # LAY-TWO's Lemma 1 (take count), implied by the conditions below, stated to help the solver
    cnt = [z3.Sum([one(pres[q]) for q in H[x]]) for x in range(27)]
    s.add(z3.Sum([z3.If(c > 2, c - 2, 0) for c in cnt]) <= z3.Sum([one(p) for p in pres]) - 2)
    # roles and rounds of the present laws
    r = [z3.Int('r%d' % q) for q in range(n)]
    st = [r[q] == 0 for q in range(n)]
    role = {(q, x): z3.Int('role_%d_%d' % (q, x)) for q in range(n) for x in P[q]}
    o1 = [z3.Bool('o1_%d' % x) for x in range(27)]
    o2 = [z3.Bool('o2_%d' % x) for x in range(27)]
    for q in range(n):
        s.add(r[q] >= 0)
    for v in role.values():
        s.add(v >= 1, v <= 3)
    held = [z3.Or(*[pres[q] for q in H[x]]) for x in range(27)]
    for x in range(27):
        if mode == 'whole':
            s.add(held[x], z3.Not(o1[x]), z3.Not(o2[x]))
        s.add(z3.Implies(o1[x], held[x]), z3.Implies(o2[x], held[x]))
        s.add(z3.Sum([one(z3.And(pres[q], role[q, x] == 1)) for q in H[x]]) + one(o1[x]) == one(held[x]))
        # one second holder when the carrier holds x twice or more or takes it; none yet if x is still loose
        sec = z3.Sum([one(z3.And(pres[q], role[q, x] == 2)) for q in H[x]]) + one(o2[x])
        s.add(sec <= 1)
        s.add(z3.Implies(z3.Or(z3.Sum([one(pres[q]) for q in H[x]]) >= 2,
                               *[z3.And(pres[q], role[q, x] == 3) for q in H[x]]), sec == 1))
    lo = 0 if floor == 'FLOOR0' else 1
    for q in range(n):
        nrecv = z3.Sum([one(role[q, x] == 2) for x in P[q]])
        ntake = z3.Sum([one(role[q, x] == 3) for x in P[q]])
        nfresh = z3.Sum([one(role[q, x] == 1) for x in P[q]])
        s.add(z3.Implies(z3.And(pres[q], st[q]), ntake == 0))
        s.add(z3.Implies(z3.And(pres[q], z3.Not(st[q])), z3.And(nrecv >= 1, ntake <= 1,
                                                               nfresh == z3.If(3 - nrecv - ntake > lo, 3 - nrecv - ntake, lo))))
    for x in range(27):
        hs = H[x]
        for i in hs:
            for j in hs:
                if i == j:
                    continue
                both = z3.And(pres[i], pres[j])
                s.add(z3.Implies(z3.And(both, role[i, x] == 1, role[j, x] == 2),
                                 z3.Or(z3.And(st[i], st[j]), z3.And(z3.Not(st[j]), r[j] == r[i] + 1))))
                s.add(z3.Implies(z3.And(both, role[i, x] == 3, role[j, x] == 2), r[i] > r[j]))
                s.add(z3.Implies(z3.And(both, role[i, x] == 3, o2[x], role[j, x] == 1, z3.Not(st[j])), r[i] >= r[j] + 2))
    for k in range(n):
        for x, y in itertools.permutations(P[k], 2):
            for q in H[x]:
                if q != k and y in P[q]:
                    s.add(z3.Not(z3.And(pres[k], pres[q], z3.Not(st[k]), role[k, x] == 2, role[k, y] == 2, role[q, x] == 1, role[q, y] == 1)))
                    s.add(z3.Not(z3.And(pres[k], pres[q], role[k, y] == 3, role[k, x] == 2, role[q, x] == 1)))
    if census:
        s.add(z3.Sum([one(z3.And(pres[q], st[q])) for q in range(n)]) <= 5)
        for q in range(n):
            loose = [one(z3.And(role[q, x] == 1, z3.Or(*[z3.And(pres[j], role[j, x] == 2, z3.Not(st[j])) for j in H[x] if j != q])))
                     for x in P[q]]
            s.add(z3.Implies(z3.And(pres[q], st[q]), z3.Sum(loose) <= 2))
    return dict(s=s, L=L, T=T, tri=tri, pres=pres, r=r, role=role, o1=o1, o2=o2, held=held)


def solve(mode, floor, census=False, max_laws=None, seconds=3600, fix_triples=None):
    z3.set_param('timeout', seconds * 1000)
    M = build(mode, floor, census, max_laws=max_laws, fix_triples=fix_triples)
    t0 = time.time(); res = M['s'].check()
    out = {'mode': mode, 'floor': floor, 'census': census, 'max_laws': max_laws, 'result': str(res), 'seconds': round(time.time() - t0, 1)}
    if res == z3.sat:
        m = M['s'].model()
        laws = [q for q in range(len(M['L'])) if z3.is_true(m.eval(M['pres'][q]))]
        out['triples'] = [M['T'][t] for t in range(len(M['T'])) if z3.is_true(m.eval(M['tri'][t]))]
        out['laws'] = [list(M['L'][q][1]) for q in laws]
        out['rounds_of'] = [m.eval(M['r'][q]).as_long() for q in laws]
        out['roles'] = {'%d:%d' % (i, x): m.eval(M['role'][q, x]).as_long() for i, q in enumerate(laws) for x in M['L'][q][1]}
        out['outside'] = {str(x): [z3.is_true(m.eval(M['o1'][x])), z3.is_true(m.eval(M['o2'][x]))] for x in range(27)}
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('mode', choices=['out', 'whole']); ap.add_argument('floor', choices=['FLOOR0', 'FLOOR1'])
    ap.add_argument('--census', action='store_true'); ap.add_argument('--json'); ap.add_argument('--seconds', type=int, default=3600)
    ap.add_argument('--max-laws', type=int)
    a = ap.parse_args()
    res = solve(a.mode, a.floor, a.census, a.max_laws, a.seconds)
    print(json.dumps({k: v for k, v in res.items() if k not in ('roles', 'outside')}))
    if a.json:
        json.dump(res, open(a.json, 'w'), indent=1)
