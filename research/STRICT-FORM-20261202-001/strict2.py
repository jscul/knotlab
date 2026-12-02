"""strict2.py: an exact search for the strict form of two layers under the pair rule.  STRICT-FORM-20261202-001.

The pool: on 27 distinctions (group g holds 9g..9g+8, block B = 3g+k holds 9g+3k..9g+3k+2), the 27 possible laws
(one distinction from each block) under each of T7's seven crossings of blocks, 189 laws.  T7's 49-law substitution
stage (PAIR-TOWER) lies in it.  A stage S is a subset of the pool.  Wanted (A339 strict):
  C1  S holds all 27 distinctions;
  C2  each of T7's seven crossings is bound by S (its three block majorities never all equal), so the crossings alone
      bind the top (T7 needs all seven);
  C3  every law of S is needed at the top (without it the top takes an equal word);
      reading (d) instead: every law is needed at the top or forced by the rest of S;
  C4  S is faithful under the registered gate (KNOTS-ALONE read_law_sat);
  C5  S is connected by shared pairs (the pair rule can only grow a connected stage).
Under strict, no law of S is forced by the rest, so every sub-collection of a faithful S is faithful and every
pair-connected order is a legal growth order (PAIR-TOWER's order2.py lemma); the order is checked anyway.

The search is exact: a solver over the 189 choices proposes S; each failed condition adds a clause that every stage
meeting the conditions satisfies and S does not:
  C2  a state x of S with a crossing's majorities all 0: some law that x breaks (all equal on it) must be chosen;
  C3  S - {l} binds the top: a subset R of S - {l} that binds it (an unsatisfiable core): not (l and all of R);
      (d) also: some law that a state of S - {l} breaking l breaks must be chosen (so that the rest could force l);
  C4  S forces a word away on a pair, or on a triple that is no law of S: the core R that forces it: not all of R,
      or (a triple in the pool, only the two equal words forced away) that triple chosen;
  C5  a component K of S that does not hold all 27: not all of K, or some pool law sharing a pair with K chosen.
Complement symmetry (not-all-equal laws are closed under exchanging 0 and 1) lets one query with all 0 stand for both.
If the solver runs out of proposals, the clauses are a certificate that no stage in the pool meets the conditions.
Usage: strict2.py MODE [SEED]   MODE strict or d   (writes out/strict2_MODE[_SEED].json)"""
import sys, json, itertools, time, random
from pathlib import Path
from pysat.solvers import Solver
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/PAIR-TOWER-20261202-001'))
import tower, order2

T7 = tower.T7
N = 27
BLOCK = [[9 * (B // 3) + 3 * (B % 3) + i for i in range(3)] for B in range(9)]
POOL = [(x, y, z) for (a, b, c) in T7 for x in BLOCK[a] for y in BLOCK[b] for z in BLOCK[c]]
CROSS = [tuple(t) for t in T7]
P = len(POOL)

# variables: raw x -> x+1 (1..27); middle majority of block B -> 28+B; top of group g -> 37+g; law selector i -> 100+i
MID = [28 + B for B in range(9)]
TOP = [37 + g for g in range(3)]
SEL = [100 + i for i in range(P)]


def maj(cl, a, b, c, o):
    for x, y in itertools.combinations((a, b, c), 2):
        cl.append([-x, -y, o]); cl.append([x, y, -o])


def inner():
    cl = []
    for B in range(9):
        maj(cl, *[x + 1 for x in BLOCK[B]], MID[B])
    for g in range(3):
        maj(cl, *MID[3 * g:3 * g + 3], TOP[g])
    for s_, (x, y, z) in zip(SEL, POOL):
        cl.append([-s_, x + 1, y + 1, z + 1]); cl.append([-s_, -(x + 1), -(y + 1), -(z + 1)])
    return Solver(name='g4', bootstrap_with=cl)


IN = inner()
PAIRS = [set(itertools.combinations(sorted(l), 2)) for l in POOL]
NBR = [[j for j in range(P) if j != i and PAIRS[i] & PAIRS[j]] for i in range(P)]
INDEX = {tuple(sorted(l)): i for i, l in enumerate(POOL)}


def state(model):
    return [1 if model[x] > 0 else 0 for x in range(N)]


def broken(x):
    """pool laws a raw state x breaks (all three equal)"""
    return [i for i, (a, b, c) in enumerate(POOL) if x[a] == x[b] == x[c]]


def core_laws(S_set):
    return [v - 100 for v in IN.get_core() if v >= 100 and v - 100 in S_set]


class Found(Exception):
    def __init__(self, S):
        self.S = S


def check(S, mode):
    """the clauses (lists of selector literals) S breaks; empty when S meets C1-C5"""
    Ss = set(S); sel = [SEL[i] for i in S]
    out = []
    held = {x for i in S for x in POOL[i]}
    if len(held) < N:
        return [[SEL[i] for i in range(P) if x in POOL[i]] for x in range(N) if x not in held]
    # C5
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
            if len({x for i in K for x in POOL[i]}) == N:
                sub = check(sorted(K), mode)            # K alone may be a stage meeting every condition
                if sub == []:
                    raise Found(sorted(K))
            nb = {v for u in K for v in NBR[u] if v not in K}
            out.append([-SEL[i] for i in K] + [SEL[v] for v in nb])
    # C2
    for (a, b, c) in CROSS:
        if IN.solve(assumptions=sel + [-MID[a], -MID[b], -MID[c]]):
            out.append([SEL[i] for i in broken(state(IN.get_model()))])
    if out:
        return out
    # C3
    for l in S:
        rest = [SEL[i] for i in S if i != l]
        if IN.solve(assumptions=rest + [-t for t in TOP]):
            continue                                   # l is needed at the top
        R = core_laws(Ss - {l})
        cl = [-SEL[l]] + [-SEL[i] for i in R]
        if mode == 'd':
            if not IN.solve(assumptions=rest + [-(x + 1) for x in POOL[l]]):
                continue                               # l is forced by the rest: allowed under (d)
            cl += [SEL[i] for i in broken(state(IN.get_model())) if i != l]
        out.append(cl)
    if out:
        return out
    # C4: pairs and triples, words seen in sampled states skipped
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
                if only_equal and t in INDEX:
                    cl.append(SEL[INDEX[t]])
                out.append(cl)
    return out


def grow(S):
    """a breadth-first pair order from each law in turn until one passes the registered gate on every prefix"""
    Ss = set(S)
    for first in S:
        order = [first]; placed = {first}; i = 0
        while i < len(order):
            for v in NBR[order[i]]:
                if v in Ss and v not in placed:
                    order.append(v); placed.add(v)
            i += 1
        fails = [k for k in range(1, len(order) + 1) if not order2.registered([POOL[j] for j in order[:k]])]
        if not fails:
            return {'birth order': order, 'prefixes failing the registered gate': 0, 'founders tried': S.index(first) + 1}
    return {'birth order': None, 'founders tried': len(S)}


def run(mode, seed=0):
    outer = Solver(name='g4')
    rng = random.Random(seed)
    phases = [-s_ for s_ in SEL]
    if seed:
        rng.shuffle(phases)
    outer.set_phases(phases)
    rounds = 0; clauses = 0; t0 = time.time()
    log = []
    while True:
        if not outer.solve():
            return {'mode': mode, 'seed': seed, 'found': False, 'rounds': rounds, 'clauses': clauses,
                    'seconds': round(time.time() - t0, 1)}, None
        m = set(v for v in outer.get_model() if v > 0)
        S = [i for i in range(P) if SEL[i] in m]
        try:
            cls = check(S, mode)
        except Found as f:
            S, cls = f.S, []
        rounds += 1
        if rounds % 50 == 0:
            print(json.dumps({'round': rounds, 'laws': len(S), 'new clauses': len(cls), 'clauses': clauses,
                              'seconds': round(time.time() - t0, 1)}), flush=True)
        if not cls:
            res = {'mode': mode, 'seed': seed, 'found': True, 'rounds': rounds, 'clauses': clauses, 'laws': len(S),
                   'registered gate on the whole stage': order2.registered([POOL[i] for i in S]),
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
    print(json.dumps({k: v for k, v in res.items() if k not in ('stage', 'stage laws')}), flush=True)
    json.dump(res, open(HERE / ('out/strict2_%s%s.json' % (mode, '_%d' % seed if seed else '')), 'w'))
