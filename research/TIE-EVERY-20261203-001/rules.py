"""rules.py: growth rules as products of stages, and an exact one-way reach test.  TIE-EVERY-20261203-001.

A stage of height a is a set of knots on three groups of 3^a distinctions (group g holds g * 3^a .. (g + 1) * 3^a - 1),
with crossing lists at layers 1 .. a - 1.  The product A (x) B of a stage A of height a and a stage B of height b is the
stage of height a + b whose knots are the pairs (t, w), t in A, w in B, the group-g member having index
idx_A(t_g) * 3^b + idx_B(w_g): beneath every knot t of A, a copy of B on the descendants of t's members.  Its crossings: A's at layers 1 .. a - 1; A's knots
at layer a; and at layer a + j (0 < j < b) the pairs (t, c) for c in B's crossings at layer j.
- S2 (x) P6 is the written substitution (TIED-COPIES); P6 (x) S2 is the paper's form, a copy of the stage before under
  every law of the first cover; S2 (x) S2 is the rule "every knot lays the tied layer beneath it", two heights a step.

reach(K, S): does the rest of the stage restrict the part S (some state S allows on its own distinctions with no
extension)?  Exact counterexample search: a state of S is drawn, the rest is solved with the shared distinctions fixed;
when the rest extends it, the rest's state is generalised to enough shared values that it still extends (not always the fewest) (every rest knot keeps a
0 and a 1 among its fixed members), and every state of S agreeing on those is set aside.  Returns (True, n) with a
witness, (False, n) when S has no state left, (None, n) at the cap.
"""
import sys, itertools
from pathlib import Path
from pysat.solvers import Solver
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tieevery as TE
H, R, tied = TE.H, TE.R, TE.tied


def product_crossing(A, a, c, j):
    """the crossings (t, c) at layer a + j, named at height a + j"""
    sa, sj = 3 ** a, 3 ** j
    out = []
    for t in A:
        t = sorted(t); cc = sorted(c)
        out.append(tuple(g * sa * sj + (t[g] - g * sa) * sj + (cc[g] - g * sj) for g in range(3)))
    return out


def product(A, a, crA, B, b, crB):
    sa, sb = 3 ** a, 3 ** b
    knots = set()
    for t in A:
        ts = sorted(t)
        for w in B:
            ws = sorted(w)
            knots.add(tuple(g * sa * sb + (ts[g] - g * sa) * sb + (ws[g] - g * sb) for g in range(3)))
    cr = {j: list(v) for j, v in crA.items()}
    cr[a] = [tuple(sorted(t)) for t in A]
    for j, cs in crB.items():
        lst = set()
        for c in cs:
            lst.update(product_crossing(A, a, c, j))
        cr[a + j] = sorted(lst)
    return sorted(knots), cr


def reach(K, S, cap=200000):
    Sset = set(S); T = [k for k in K if k not in Sset]
    VS = sorted({x for k in S for x in k}); VT = {x for k in T for x in k}
    I = [x for x in VS if x in VT]; Iset = set(I)
    A = Solver(name='g4', bootstrap_with=R.cl(S)); B = Solver(name='g4', bootstrap_with=R.cl(T))
    n = 0
    try:
        while A.solve():
            n += 1
            if n > cap:
                return None, n
            m = A.get_model(); val = {x: m[x] > 0 for x in I}
            lits = [(x + 1) if val[x] else -(x + 1) for x in I]
            if not B.solve(assumptions=lits):
                return True, n
            mb = B.get_model(); tv = {x: mb[x] > 0 for x in VT}
            need = set()
            for k in T:
                have = {tv[x] for x in k if x not in Iset}
                for x in k:
                    if len(have) == 2:
                        break
                    if x in Iset and tv[x] not in have:
                        need.add(x); have.add(tv[x])
            A.add_clause([-(x + 1) if tv[x] else (x + 1) for x in sorted(need)])
            if not need:
                return False, n
        return False, n
    finally:
        A.delete(); B.delete()


def components(K):
    return TE.components_big(K)


def strict_read(K, h, cr, gate=True):
    tw = tied.Tower(K, h, cr); r = tw.read()
    out = {'height': h, 'knots': len(K), 'strict': r['strict'], 'top bound': r['top bound'],
           'knots needed': r['knots needed at the top'],
           'crossings bound': {j: f"{c['bound']}/{c['crossings']}" for j, c in r['crossings'].items()},
           'shared-pair components': components(K)}
    if gate:
        out['gate'] = tied.faithful(K, 3 * 3 ** h)
    return out
