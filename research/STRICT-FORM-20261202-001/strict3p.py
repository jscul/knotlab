"""strict3p.py: the three-layer question by parts (the advisor's direction 1(b)).  STRICT-FORM-20261202-001.

A strict three-layer stage of strict3l.py's class needs a witness for every chosen law.  So for each first-layer
crossing X (a law of the 44-law stage put one layer up), ask only for the full witnesses of the chosen laws under X,
with every first-layer crossing bound by its own laws and every distinction held, and no connection or gate.  These
clauses are a subset of strict3l.py's, so if some X has no model, no stage of the class exists (a certificate); if
every X has one, the parts say nothing and pairs of crossings come next.
Usage: strict3p.py FIRST COUNT   (crossings FIRST .. FIRST+COUNT-1; writes out/strict3p_FIRST.json)"""
import sys, json, time, itertools
from pathlib import Path
from pysat.solvers import Solver
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import strict3l as L

POOL, P, SEL, CROSS1, members = L.POOL, L.P, L.SEL, L.CROSS1, L.members


def build(X):
    cl = []
    nxt = [P + 1]
    def new():
        nxt[0] += 1; return nxt[0]
    for i in range(27 * X, 27 * X + 27):
        W = [new() for _ in range(81)]
        _, _, top = L.layers(cl, W, new)
        for g in range(3):
            cl.append([-SEL[i], -top[g]])
        for j in range(P):
            if j != i:
                x, y, z = POOL[j]
                cl.append([-SEL[i], -SEL[j], W[x], W[y], W[z]])
                cl.append([-SEL[i], -SEL[j], -W[x], -W[y], -W[z]])
    # the crossing X must hold at least one law (it is bound by its own laws, so it holds several)
    for x in range(81):
        cl.append([SEL[i] for i in range(P) if x in POOL[i]])
    for c, (A, B, C) in enumerate(CROSS1):
        for p in [None] + members(A):
            for q in [None] + members(B):
                for r in [None] + members(C):
                    cl.append([SEL[27 * c + k] for k in range(27)
                               if POOL[27 * c + k] == (p, q, r) or
                               (POOL[27 * c + k][0] != p and POOL[27 * c + k][1] != q and POOL[27 * c + k][2] != r)])
    return cl


if __name__ == '__main__':
    first, count = int(sys.argv[1]), int(sys.argv[2])
    res = []
    for X in range(first, min(first + count, len(CROSS1))):
        t0 = time.time()
        s = Solver(name='cd19', bootstrap_with=build(X))
        ok = s.solve()
        r = {'crossing': X, 'model': ok, 'seconds': round(time.time() - t0, 1)}
        if ok:
            m = set(v for v in s.get_model() if 0 < v <= P)
            r['laws under X'] = sum(1 for i in range(27 * X, 27 * X + 27) if SEL[i] in m)
            r['laws'] = sum(1 for i in range(P) if SEL[i] in m)
        res.append(r)
        print(json.dumps(r), flush=True)
        json.dump(res, open(HERE / ('out/strict3p_%d.json' % first), 'w'))
        if not ok:
            break
