"""strict3l.py: the strict form at three layers, built on the strict two-layer stage found by strict7.py.
STRICT-FORM-20261202-001.

81 distinctions, as tower.stage(3) lays them: group g holds 27g..27g+26; within a group, digits (d1, d2, d3) in base 3
name the second-layer block d1, the first-layer block (d1, d2) and the member d3.  The two-layer stage S (44 laws on 27
distinctions, strict) is put one layer up: its distinction j (group j // 9, block (j % 9) // 3, member j % 3) becomes
the first-layer block (g, d1, d2) = (j // 9, (j % 9) // 3, j % 3), and each of its laws becomes a first-layer crossing.
The pool: the 27 possible laws (one distinction from each of the crossing's three first-layer blocks) under each of
the 44 crossings, 1,188 laws.
Conditions, as in strict7.py: every distinction held; each first-layer crossing bound by the laws under it (64
clauses each); every chosen law needed at the top (one witness state of the 81 distinctions per pool law, whose top
word is 000 and which keeps every other chosen law).  Connection failures add clauses (strict2.py's component
clauses).  The first connected proposal receives one registered gate check; a refusal ends the run (referee R1).
Why a model is a strict three-layer stage: with every first-layer crossing bound, the first-layer readings keep S's
laws, and S binds its seven crossings by their own laws whatever else holds, so the second-layer crossings are bound,
and T7 binds the top from them; the witnesses make every law needed at the top.
The exchange of two members of a first-layer block is broken by lex-leader clauses (sound: the conditions are
unchanged by such exchanges).
Usage: strict3l.py   (writes out/strict3l.json)"""
import sys, json, time, itertools, random
from pathlib import Path
from pysat.solvers import Solver
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parents[1] / 'research/PAIR-TOWER-20261202-001'))
import strict2 as S2, order2

S44 = [S2.POOL[i] for i in json.load(open(HERE / 'out/strict7_on_off.json'))['stage']]
N = 81


def fblock(j):
    """first-layer block of the 81 for distinction j of the 27"""
    g, k = j // 9, j % 9
    return (g, k // 3, k % 3)


def members(fb):
    g, d1, d2 = fb
    return [27 * g + 9 * d1 + 3 * d2 + m for m in range(3)]


CROSS1 = [tuple(fblock(j) for j in law) for law in S44]
POOL = [(x, y, z) for (A, B, C) in CROSS1 for x in members(A) for y in members(B) for z in members(C)]
P = len(POOL)
SEL = [1 + i for i in range(P)]
PAIRS = [set(itertools.combinations(l, 2)) for l in POOL]
BYPAIR = {}
for i, ps in enumerate(PAIRS):
    for p in ps:
        BYPAIR.setdefault(p, []).append(i)
NBR = [sorted({j for p in PAIRS[i] for j in BYPAIR[p] if j != i}) for i in range(P)]


def maj(cl, a, b, c, o):
    for x, y in itertools.combinations((a, b, c), 2):
        cl.append([-x, -y, o]); cl.append([x, y, -o])


def layers(cl, raw, new):
    """majority variables: 27 first-layer, 9 second-layer, 3 top, built on raw (81 variables)"""
    l1 = [new() for _ in range(27)]
    for f in range(27):
        maj(cl, *raw[3 * f:3 * f + 3], l1[f])
    l2 = [new() for _ in range(9)]
    for s in range(9):
        maj(cl, *l1[3 * s:3 * s + 3], l2[s])
    top = [new() for _ in range(3)]
    for g in range(3):
        maj(cl, *l2[3 * g:3 * g + 3], top[g])
    return l1, l2, top


def build():
    cl = []
    nxt = [P + 1]
    def new():
        nxt[0] += 1; return nxt[0]
    for i in range(P):
        W = [new() for _ in range(N)]
        _, _, top = layers(cl, W, new)
        for g in range(3):
            cl.append([-SEL[i], -top[g]])
        for j in range(P):
            if j != i:
                x, y, z = POOL[j]
                cl.append([-SEL[i], -SEL[j], W[x], W[y], W[z]])
                cl.append([-SEL[i], -SEL[j], -W[x], -W[y], -W[z]])
    for x in range(N):
        cl.append([SEL[i] for i in range(P) if x in POOL[i]])
    for c, (A, B, C) in enumerate(CROSS1):
        for p in [None] + members(A):
            for q in [None] + members(B):
                for r in [None] + members(C):
                    cl.append([SEL[27 * c + k] for k in range(27)
                               if POOL[27 * c + k] == (p, q, r) or
                               (POOL[27 * c + k][0] != p and POOL[27 * c + k][1] != q and POOL[27 * c + k][2] != r)])
    # symmetry: exchanging two members of a first-layer block maps the pool to itself and keeps every condition
    # (lex-leader clauses for the exchanges (0 1) and (1 2) of each block, as in strict5.py)
    pos = {l: i for i, l in enumerate(POOL)}
    for f in range(27):
        for u, v in ((0, 1), (1, 2)):
            a, b = 3 * f + u, 3 * f + v
            sw = {a: b, b: a}
            perm = [pos[tuple(sw.get(x, x) for x in POOL[i])] for i in range(P)]
            moved = [i for i in range(P) if perm[i] != i]
            e = None
            for i in moved:
                j = perm[i]
                pre = [] if e is None else [-e]
                cl.append(pre + [SEL[i], -SEL[j]])
                e2 = new()
                cl.append(pre + [-SEL[i], -SEL[j], e2])
                cl.append(pre + [SEL[i], SEL[j], e2])
                e = e2
    return cl


def reader():
    cl = []
    nxt = [P + 100000]
    def new():
        nxt[0] += 1; return nxt[0]
    raw = [new() for _ in range(N)]
    l1, l2, top = layers(cl, raw, new)
    for i, (x, y, z) in enumerate(POOL):
        cl.append([-SEL[i], raw[x], raw[y], raw[z]]); cl.append([-SEL[i], -raw[x], -raw[y], -raw[z]])
    return Solver(name='g4', bootstrap_with=cl), raw, l1, l2, top


def parts(S):
    Ss = set(S); seen = set(); comps = []
    for i in S:
        if i in seen:
            continue
        K = {i}; st = [i]
        while st:
            u = st.pop()
            for v in NBR[u]:
                if v in Ss and v not in K:
                    K.add(v); st.append(v)
        seen |= K; comps.append(K)
    return comps


if __name__ == '__main__':
    t0 = time.time()
    cl = build()
    print(json.dumps({'pool': P, 'clauses': len(cl), 'seconds': round(time.time() - t0, 1)}), flush=True)
    outer = Solver(name='cd19', bootstrap_with=cl)
    del cl
    outer.set_phases([-s for s in SEL])
    rounds = 0; res = {'pool': P}
    while True:
        ok = outer.solve(); rounds += 1
        if not ok:
            res.update({'found': False, 'rounds': rounds}); break
        m = set(v for v in outer.get_model() if 0 < v <= P)
        S = [i for i in range(P) if SEL[i] in m]
        comps = parts(S)
        if len(comps) > 1:
            for K in comps:
                nb = {v for u in K for v in NBR[u] if v not in K}
                outer.add_clause([-SEL[i] for i in K] + [SEL[v] for v in nb])
            if rounds % 10 == 0:
                print(json.dumps({'round': rounds, 'laws': len(S), 'parts': len(comps), 'seconds': round(time.time() - t0, 1)}), flush=True)
            continue
        laws = [POOL[i] for i in S]
        faithful = order2.registered(laws)
        res.update({'found': True, 'rounds': rounds, 'laws': len(S), 'faithful': faithful, 'stage': S, 'stage laws': laws})
        break
    res['seconds'] = round(time.time() - t0, 1)
    print(json.dumps({k: v for k, v in res.items() if k not in ('stage', 'stage laws')}), flush=True)
    json.dump(res, open(HERE / 'out/strict3l.json', 'w'))
