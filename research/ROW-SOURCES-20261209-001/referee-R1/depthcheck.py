"""Referee R1, Part 2: the depth recursion recomputed with own code, plus two order-free readings of the same graph.

Own code: one Minisat22 solver per (row, stage) with a chain of prefix selectors (knot j active only when knot j-1 is), so a
prefix is two assumptions; own falls (binary search, each end checked); own carrier graph. Nothing imported from depth.py.

For a row (a, b, c, d) at write (a, b, t), stage P before the write, and v in {0, 1}: pins A = {a:0, b:0, c:v, d:v},
Ac = A without c, Ad = A without d.
  val(z): the value A forces on z over all of P, or None.  joint(z): val(z) is set and neither Ac nor Ad forces z.
  fall(z): least prefix length on which A forces z (search from z's birth + 1, as in the study).
  admissible carriers of z: knots (p, q, z) of P[:fall(z)] with val(p) = val(q) = 1 - val(z) and fall(p), fall(q) <= fall(z).
Three readings of depth on this graph:
  R-study: the study's depth-first recursion as I read it (memo by fact, cycles cut by the stack, an option's status
           open > lower > joined, a fact's best option joined first, then least depth). Its value is compared with the study's.
  R-any:   least fixed point, order free: D(z) = 1 for a fact with no admissible carrier (open) or a fall inside the lower;
           otherwise min over carriers of (1 if no joint parent, else 1 + max D(joint parent)). A fact with only circular
           derivations gets no value (reported as 'circular').
  R-joined: the same, but only joining knots count as leaves (open facts and lower falls get no value): the least depth of a
           derivation that is closed by joining knots on every branch.
Also per fact reached: whether an open fact (no admissible carrier) has a carrier anywhere in P (a knot carrying it later),
and the one-knot propagation rounds from the pins and the knot-graph steps to t.
Run from the repository root:
  prlimit --as=8589934592 .venv/bin/python -B research/ROW-SOURCES-20261209-001/referee-R1/depthcheck.py OUT NAME:a,b,c,d [...]
"""
from collections import deque
from pathlib import Path
import json
import sys
import time

from pysat.solvers import Minisat22

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import HERE, L, load, rows02   # noqa: E402

INF = float('inf')
import os
from collections import Counter
UPCHECK = bool(os.environ.get('UPCHECK'))


class Prefix:
    def __init__(self, P):
        self.P = P; self.n = len(P)
        N = 1 + max(max(k) for k in P)
        self.sel = [N + 1 + j for j in range(self.n)]
        s = Minisat22()
        for j, k in enumerate(P):
            sj = self.sel[j]
            s.add_clause([v + 1 for v in k] + [-sj]); s.add_clause([-(v + 1) for v in k] + [-sj])
            if j:
                s.add_clause([-sj, self.sel[j - 1]])
        self.s = s

    def pre(self, m):
        a = []
        if m > 0:
            a.append(self.sel[m - 1])
        if m < self.n:
            a.append(-self.sel[m])
        return a

    def forced(self, pins, z, m=None):
        m = self.n if m is None else m
        base = self.pre(m) + [L(v, b) for v, b in pins.items()]
        z0 = self.s.solve(assumptions=base + [L(z, 0)]); z1 = self.s.solve(assumptions=base + [L(z, 1)])
        assert z0 or z1, 'pins have no state'
        if z0 and z1:
            return None
        return 0 if z0 else 1

    def close(self):
        self.s.delete()


def up_rounds(P, pins):
    val = dict(pins); rnd = {v: 0 for v in pins}; r = 0
    while True:
        r += 1; new = {}
        for k in P:
            kn = [x for x in k if x in val]
            if len(kn) == 2 and val[kn[0]] == val[kn[1]]:
                z = next(x for x in k if x not in val)
                new[z] = 1 - val[kn[0]]
        if not new:
            return rnd
        for z, b in new.items():
            val[z] = b; rnd[z] = r


def graph_steps(P, src):
    nb = {}
    for k in P:
        for v in k:
            nb.setdefault(v, set()).update(u for u in k if u != v)
    dist = {v: 0 for v in src}; dq = deque(src)
    while dq:
        v = dq.popleft()
        for u in nb.get(v, ()):
            if u not in dist:
                dist[u] = dist[v] + 1; dq.append(u)
    return dist


def depth_row(P, nbase, row, v, ps):
    a, b = row['pair']; t = row['third']
    c, d = [x for x in row['set'] if x not in (a, b)]
    A = {a: 0, b: 0, c: v, d: v}; Ac = {a: 0, b: 0, d: v}; Ad = {a: 0, b: 0, c: v}
    born = {}
    for i, k in enumerate(P):
        for x in k:
            born.setdefault(x, i)
    on = {}
    for i, k in enumerate(P):
        for x in k:
            on.setdefault(x, []).append(i)
    V = {}; J = {}; F = {}

    def val(z):
        if z not in V:
            V[z] = ps.forced(A, z)
        return V[z]

    def joint(z):
        if z not in J:
            J[z] = val(z) is not None and ps.forced(Ac, z) is None and ps.forced(Ad, z) is None
        return J[z]

    def fall(z):
        if z not in F:
            lo, hi = born[z] + 1, len(P)
            while lo < hi:
                mid = (lo + hi) // 2
                if ps.forced(A, z, mid) is not None:
                    hi = mid
                else:
                    lo = mid + 1
            assert ps.forced(A, z, lo) is not None
            if lo - 1 > born[z]:
                assert ps.forced(A, z, lo - 1) is None
            F[z] = lo
        return F[z]

    def static_carriers(z):
        out = []
        for i in on[z]:
            p, q = [x for x in P[i] if x != z]
            if val(p) is not None and val(q) is not None and val(p) != val(z) and val(q) != val(z):
                out.append(i)
        return out

    CAR = {}

    def carriers(z):
        if z not in CAR:
            out = []
            fz = fall(z)
            for i in on[z]:
                p, q = [x for x in P[i] if x != z]
                if val(p) is None or val(q) is None or val(p) == val(z) or val(q) == val(z):
                    continue
                if i >= fz:
                    continue
                if fall(p) > fz or fall(q) > fz:
                    continue
                out.append((i, p, q))
            CAR[z] = out
        return CAR[z]

    assert val(t) is not None and joint(t), 'third not joint'
    # R-study: the study's recursion as read (order +1: carriers in knot order, as the study; -1: reversed, a check of
    # whether the value depends on the order of the depth-first walk)
    memo = {}; cut = set(); order = [1]

    def rec(z, stack):
        if z in memo:
            return memo[z]
        if fall(z) <= nbase:
            memo[z] = (1, 'lower'); return memo[z]
        opts = []
        for i, p, q in carriers(z)[::order[0]]:
            kids = [x for x in (p, q) if joint(x)][::order[0]]
            if not kids:
                opts.append((1, 'joined')); continue
            if any(x in stack for x in kids):
                continue
            subs = [rec(x, stack | {z}) for x in kids]
            st = 'open' if any(s[1] == 'open' for s in subs) else ('lower' if any(s[1] == 'lower' for s in subs) else 'joined')
            opts.append((1 + max(s[0] for s in subs), st))
        if not opts:
            if carriers(z):
                cut.add(z)
            memo[z] = (1, 'open')
        else:
            memo[z] = min(opts, key=lambda o: (o[1] != 'joined', o[0]))
        return memo[z]

    study = rec(t, frozenset()); cut_study = set(cut)
    memo = {}; order[0] = -1
    study_rev = rec(t, frozenset())
    cut = cut_study
    # the whole graph of joint facts reachable from t through admissible carriers
    R = []; seen = {t}; dq = deque([t])
    while dq:
        z = dq.popleft(); R.append(z)
        if fall(z) <= nbase:
            continue
        for i, p, q in carriers(z):
            for x in (p, q):
                if joint(x) and x not in seen:
                    seen.add(x); dq.append(x)

    def fixpoint(open_val, lower_val, skip_cd=False):
        D = {z: INF for z in R}
        changed = True
        while changed:
            changed = False
            for z in R:
                if fall(z) <= nbase:
                    nv = lower_val
                elif not carriers(z):
                    nv = open_val
                else:
                    nv = INF
                    for i, p, q in carriers(z):
                        kids = [x for x in (p, q) if joint(x)]
                        if skip_cd and not kids and c in P[i] and d in P[i]:
                            continue   # the knot holding the tied pair itself, read as no joining
                        o = 1 if not kids else 1 + max(D[x] for x in kids)
                        nv = min(nv, o)
                if nv < D[z]:
                    D[z] = nv; changed = True
        return D

    Dany = fixpoint(1, 1)
    Djoin = fixpoint(INF, INF)
    Djoin_nocd = fixpoint(INF, INF, skip_cd=True)
    # R-wf (order free, by cohorts of equal fall): a carrier is usable when each joint parent either fell strictly
    # earlier or is itself well founded in the same cohort. W is the least such set. A fact with admissible carriers but
    # none usable is forced at its fall only through a loop of facts falling together: read as open (cyclic-open).
    W = {z for z in R if fall(z) <= nbase or not carriers(z)}   # lower and open facts are leaves
    changed = True
    while changed:
        changed = False
        for z in R:
            if z in W:
                continue
            for i, p, q in carriers(z):
                kids = [x for x in (p, q) if joint(x)]
                if all(fall(x) < fall(z) or x in W for x in kids):
                    W.add(z); changed = True; break
    cyc = {z for z in R if z not in W}
    # depth with open, lower and cyclic-open facts as leaves of value 1 (least fixed point, so no loop is counted)
    Dwf = {z: INF for z in R}
    changed = True
    while changed:
        changed = False
        for z in R:
            if fall(z) <= nbase or not carriers(z) or z in cyc:
                nv = 1
            else:
                nv = INF
                for i, p, q in carriers(z):
                    kids = [x for x in (p, q) if joint(x)]
                    nv = min(nv, 1 if not kids else 1 + max(Dwf[x] for x in kids))
            if nv < Dwf[z]:
                Dwf[z] = nv; changed = True
    opens = [z for z in R if fall(z) > nbase and not carriers(z)]
    circ = [z for z in R if Dany[z] == INF]
    upcheck = None
    if UPCHECK:
        # independent check of 'forced only by case analysis at its fall': one-knot propagation from the pins on the
        # prefix where the fact first holds never reaches an open or cyclic-open fact
        upcheck = Counter()
        for z in R:
            if fall(z) <= nbase:
                continue
            kind = 'open' if not carriers(z) else ('cyclic' if z in cyc else 'well-founded')
            reached = up_rounds(P[:fall(z)], A).get(z) is not None
            upcheck[kind + (' reached by propagation' if reached else ' not reached')] += 1
        upcheck = dict(upcheck)
    rnd = up_rounds(P, A); gst = graph_steps(P, [a, b, c, d])
    return {
        'study_reading': {'depth': study[0], 'status': study[1], 'stack_cut_opens': len(cut),
                          'stack_cut_opens_well_founded': len(cut - cyc)},
        'study_reading_reversed_walk': {'depth': study_rev[0], 'status': study_rev[1]},
        'R_any': None if Dany[t] == INF else Dany[t],
        'R_joined': None if Djoin[t] == INF else Djoin[t],
        'R_joined_without_the_cd_knot': None if Djoin_nocd[t] == INF else Djoin_nocd[t],
        'R_wf': Dwf[t], 't_cyclic_open': t in cyc, 't_no_finite_R_any': t in set(circ),
        'facts_reached': len(R),
        'open_facts': len(opens),
        'open_facts_with_a_later_carrier': sum(bool(static_carriers(z)) for z in opens),
        'cyclic_open_facts': len(cyc),
        'circular_facts': len(circ),
        't_has_admissible_carrier': bool(carriers(t)),
        't_static_carriers': len(static_carriers(t)),
        'fall_t': fall(t),
        'rounds_t': rnd.get(t), 'graph_steps_t': gst.get(t),
        'max_fall_reached': max(fall(z) for z in R),
        'upcheck': upcheck,
    }


def main():
    out_path = HERE / sys.argv[1]
    specs = sys.argv[2:]
    res = []
    cache = {}
    for sp in specs:
        name, sset = sp.split(':')
        S = [int(x) for x in sset.split(',')]
        if name not in cache:
            cache[name] = load(name)
        lower, upper = cache[name]
        nbase = len(lower) if name.startswith('l94') else 0
        row = next(r for r in rows02(name) if r['set'] == S)
        P = lower + upper[:row['birth']]
        t0 = time.time()
        ps = Prefix(P)
        rec = {'stage': name, 'set': S, 'write': row['write'], 'by_value': {}}
        for v in (0, 1):
            rec['by_value'][str(v)] = depth_row(P, nbase, row, v, ps)
        ps.close()
        rec['seconds'] = round(time.time() - t0, 1)
        res.append(rec)
        print(name, S, {v: (x['study_reading']['depth'], x['study_reading']['status'], x['study_reading_reversed_walk']['depth'],
                            x['R_any'], x['R_wf'], x['R_joined'])
                        for v, x in rec['by_value'].items()}, rec['seconds'], 's', flush=True)
        out_path.write_text(json.dumps(res, indent=1) + '\n')


if __name__ == '__main__':
    main()
