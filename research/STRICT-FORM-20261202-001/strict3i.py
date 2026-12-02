"""strict3i.py: the three-layer question with witnesses added crossing by crossing (incremental; the advisor's
direction 1(b) continued).  STRICT-FORM-20261202-001.
Start from strict3p.py's base (every first-layer crossing bound by its own laws, every distinction held) and add the
full witnesses of the laws under one more crossing at a time, in an order where each new crossing shares a first-layer
block with one already added, solving after each.  Each step's clauses are a subset of strict3l.py's, so a step with no
model is a certificate that no stage of the class exists; the step reached before the time limit says how far the
witnesses can be met together.  No connection, no gate.
Usage: strict3i.py   (writes out/strict3i.json)"""
import sys, json, time
from pathlib import Path
from pysat.solvers import Solver
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import strict3l as L
import strict3p as Q

POOL, P, SEL, CROSS1 = L.POOL, L.P, L.SEL, L.CROSS1

if __name__ == '__main__':
    t0 = time.time()
    # order: breadth-first over crossings sharing a first-layer block
    blocks = [set(c) for c in CROSS1]
    order = [0]; seen = {0}; i = 0
    while i < len(order):
        for Y in range(len(CROSS1)):
            if Y not in seen and blocks[order[i]] & blocks[Y]:
                order.append(Y); seen.add(Y)
        i += 1
    nxt = [P + 1]
    def new():
        nxt[0] += 1; return nxt[0]
    base = [c for c in Q.build(0) if all(abs(v) <= P for v in c)]     # held and direct binding only
    s = Solver(name='cd19', bootstrap_with=base)
    res = {'order': order, 'steps': []}
    for k, X in enumerate(order):
        cl = []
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
        for c in cl:
            s.add_clause(c)
        t1 = time.time(); ok = s.solve()
        step = {'crossings with witnesses': k + 1, 'added': X, 'model': ok, 'seconds': round(time.time() - t1, 1)}
        if ok:
            m = set(v for v in s.get_model() if 0 < v <= P)
            step['laws'] = sum(1 for i in range(P) if SEL[i] in m)
        res['steps'].append(step)
        print(json.dumps(step), flush=True)
        json.dump(res, open(HERE / 'out/strict3i.json', 'w'))
        if not ok:
            break
    res['seconds'] = round(time.time() - t0, 1)
    json.dump(res, open(HERE / 'out/strict3i.json', 'w'))
