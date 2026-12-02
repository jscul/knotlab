"""strict3.py: the exact search for the strict form of two layers, with "needed at the top" encoded by witnesses.
STRICT-FORM-20261202-001.

strict2.py learned "every law needed at the top" by clauses of some 43 laws each and could not finish.  Here that
condition is written into the solver directly: for each of the 189 pool laws i, a witness state W_i of the 27
distinctions; if law i is chosen, W_i's top word is 000 (complement symmetry: not-all-equal laws are closed under
exchanging 0 and 1, so 000 stands for both equal words) and W_i keeps every other chosen law.  Such a W_i exists
exactly when the stage without law i lets the top take an equal word, i.e. when law i is needed at the top.  So every
model is a stage whose every law is needed at the top, once the selected laws bind the top (referee R1), and
nothing else is excluded.
Reading d: a law may instead be marked forced (f_i); then its witness is not required, and the rest of the stage must
force it, learned by clauses (a state of the rest that breaks law i: some law breaking that state must be chosen).
The other conditions are learned as in strict2.py and are each satisfied by every stage that meets them all:
  C1 all 27 distinctions held (direct clauses);  C2 each of T7's seven crossings bound;  C4 faithful under the
  registered gate;  C5 connected by shared pairs.
When the solver has no model left, no stage in the pool meets the conditions (certificate: the clauses).
Usage: strict3.py MODE [SEED]   MODE strict or d   (writes out/strict3_MODE[_SEED].json)"""
import sys, json, itertools, time, random
from pathlib import Path
from pysat.solvers import Solver
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import strict2 as S2
from strict2 import POOL, SEL, MID, TOP, CROSS, IN, NBR, P, N, BLOCK, maj, state, broken, core_laws, Found, grow

FV = [400 + i for i in range(P)]                 # forced marks (mode d)
BASE = 1000                                      # witness variables from here


def witness_clauses(mode):
    cl = []
    nxt = [BASE]
    def new():
        nxt[0] += 1; return nxt[0]
    for i in range(P):
        W = [new() for _ in range(N)]
        mid = [new() for _ in range(9)]
        top = [new() for _ in range(3)]
        for B in range(9):
            maj(cl, *[W[x] for x in BLOCK[B]], mid[B])
        for g in range(3):
            maj(cl, *mid[3 * g:3 * g + 3], top[g])
        guard = [-SEL[i]] + ([FV[i]] if mode == 'd' else [])
        for g in range(3):
            cl.append(guard + [-top[g]])
        for j in range(P):
            if j == i:
                continue
            x, y, z = POOL[j]
            cl.append(guard + [-SEL[j], W[x], W[y], W[z]])
            cl.append(guard + [-SEL[j], -W[x], -W[y], -W[z]])
    for x in range(N):
        cl.append([SEL[i] for i in range(P) if x in POOL[i]])
    if mode == 'd':
        for i in range(P):
            cl.append([-FV[i], SEL[i]])
    return cl


def check(S, F, mode):
    """clauses S breaks, for C5, C2, the forced marks (mode d) and C4"""
    Ss = set(S); sel = [SEL[i] for i in S]
    out = []
    comp, seen = [], set()
    for i in S:
        if i in seen:
            continue
        K = {i}; stack = [i]
        while stack:
            u = stack.pop()
            for v in NBR[u]:
                if v in Ss and v not in K:
                    K.add(v); stack.append(v)
        seen |= K; comp.append(K)
    if len(comp) > 1:
        for K in comp:
            nb = {v for u in K for v in NBR[u] if v not in K}
            if len({x for i in K for x in POOL[i]}) == N:
                sub = check(sorted(K), [f for f in F if f in K], mode)
                if sub == []:
                    raise Found(sorted(K))
            out.append([-SEL[i] for i in K] + [SEL[v] for v in nb])
    for (a, b, c) in CROSS:
        if IN.solve(assumptions=sel + [-MID[a], -MID[b], -MID[c]]):
            out.append([SEL[i] for i in broken(state(IN.get_model()))])
    if mode == 'd':
        for i in F:
            rest = [SEL[j] for j in S if j != i]
            if IN.solve(assumptions=rest + [-(x + 1) for x in POOL[i]]):
                out.append([-SEL[i], -FV[i]] + [SEL[j] for j in broken(state(IN.get_model())) if j != i])
    if out:
        return out
    # C4, as in strict2.py
    rng = random.Random(0); models = []
    for _ in range(64):
        IN.set_phases([v if rng.random() < 0.5 else -v for v in range(1, N + 1)])
        IN.solve(assumptions=sel); models.append(state(IN.get_model()))
    IN.set_phases([])

    def missing(vs):
        seen_w = {tuple(m[v] for v in vs) for m in models}
        miss = []
        for w in itertools.product((0, 1), repeat=len(vs)):
            if w in seen_w:
                continue
            if not IN.solve(assumptions=sel + [v + 1 if b else -(v + 1) for v, b in zip(vs, w)]):
                miss.append((w, core_laws(Ss)))
        return miss
    free = set()
    for u, v in itertools.combinations(range(N), 2):
        m = missing((u, v))
        if m:
            for w, R in m:
                out.append([-SEL[i] for i in R])
        else:
            free.add((u, v))
    if out:
        return out
    knots = {tuple(sorted(POOL[i])) for i in S}
    for t in itertools.combinations(range(N), 3):
        if t in knots or not all(q in free for q in itertools.combinations(t, 2)):
            continue
        m = missing(t)
        if m:
            only_equal = all(w in ((0, 0, 0), (1, 1, 1)) for w, _ in m)
            for w, R in m:
                cl = [-SEL[i] for i in R]
                if only_equal and t in S2.INDEX:
                    cl.append(SEL[S2.INDEX[t]])
                out.append(cl)
    return out


def run(mode, seed=0):
    t0 = time.time()
    outer = Solver(name='cd19', bootstrap_with=witness_clauses(mode))
    phases = [-s_ for s_ in SEL]
    if seed:
        random.Random(seed).shuffle(phases)
    outer.set_phases(phases)
    rounds = clauses = 0
    while True:
        if not outer.solve():
            return {'mode': mode, 'seed': seed, 'found': False, 'rounds': rounds, 'clauses learned': clauses,
                    'seconds': round(time.time() - t0, 1)}, None
        m = set(v for v in outer.get_model() if v > 0)
        S = [i for i in range(P) if SEL[i] in m]
        F = [i for i in S if FV[i] in m] if mode == 'd' else []
        try:
            cls = check(S, F, mode)
        except Found as f:
            S, cls = f.S, []
        rounds += 1
        if rounds % 20 == 0:
            print(json.dumps({'round': rounds, 'laws': len(S), 'forced marks': len(F), 'new clauses': len(cls),
                              'clauses learned': clauses, 'seconds': round(time.time() - t0, 1)}), flush=True)
        if not cls:
            res = {'mode': mode, 'seed': seed, 'found': True, 'rounds': rounds, 'clauses learned': clauses, 'laws': len(S),
                   'forced marks': len(F), 'registered gate on the whole stage': S2.order2.registered([POOL[i] for i in S]),
                   'seconds': round(time.time() - t0, 1)}
            res.update(grow(S))
            return res, S
        for c in cls:
            outer.add_clause(c); clauses += 1


if __name__ == '__main__':
    mode = sys.argv[1]; seed = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    res, S = run(mode, seed)
    res['stage'] = S
    res['stage laws'] = [POOL[i] for i in S] if S else None
    print(json.dumps({k: v for k, v in res.items() if k not in ('stage', 'stage laws', 'birth order')}), flush=True)
    json.dump(res, open(HERE / ('out/strict3_%s%s.json' % (mode, '_%d' % seed if seed else '')), 'w'))
