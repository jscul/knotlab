"""strict3v.py: strict3w.py with one reading word per law instead of one per crossing (the advisor's direction 1(a)):
the witness of each law may choose its own first-layer reading word.  STRICT-FORM-20261202-001.

strict3w.py: the strict form at three layers with local witnesses.

strict3l.py wrote a full witness state of the 81 distinctions for each of the 1,188 pool laws (3.1 million clauses) and
its first solve did not end in 50 minutes.  Here each witness is local, a sufficient form (so a model is still a strict
stage, but some strict stages may be missed):
- For each first-layer crossing X (a law of the 44-law two-layer stage S, put one layer up), a reading word w^X of the
  27 first-layer readings that keeps every law of S except X, breaks X (its three readings equal), and whose top word
  (through the second layer) is equal.
- For each chosen pool law l under X, member words u^l for X's three first-layer blocks, each block's majority equal to
  its reading in w^X.
- The witness state: X's blocks take u^l; every other block takes its reading in w^X on all three members.  It must
  keep every chosen law except l.  Laws under crossings that share no block with X then see three equal readings of a
  law of S other than X, which w^X keeps, so only laws touching X's blocks need clauses.
- Such a state has first-layer readings w^X and an equal top, and keeps every chosen law but l, so l is needed at the
  top.
Also: every distinction held; each first-layer crossing bound by the laws under it (64 clauses each); connection by
shared pairs learned by component clauses (strict2.py's); the registered gate checked on the result.
Why a model is a strict three-layer stage: as in strict3l.py (the crossings alone bind each layer above; every law
needed at the top).
Usage: strict3v.py   (writes out/strict3v.json)"""
import sys, json, time, itertools
from pathlib import Path
from pysat.solvers import Solver
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parents[1] / 'research/PAIR-TOWER-20261202-001'))
import strict3l as L
import order2

S44, POOL, P, SEL, CROSS1, NBR, members = L.S44, L.POOL, L.P, L.SEL, L.CROSS1, L.NBR, L.members
FB = lambda x: x // 3                       # first-layer block of raw distinction x (index 0..26)
XBLK = [[9 * A[0] + 3 * A[1] + A[2] for A in c] for c in CROSS1]   # the three first-layer block indices of crossing c


def maj(cl, a, b, c, o):
    for x, y in itertools.combinations((a, b, c), 2):
        cl.append([-x, -y, o]); cl.append([x, y, -o])


def build():
    cl = []
    nxt = [P + 1]
    def new():
        nxt[0] += 1; return nxt[0]
    # reading words, one per pool law (law l's word keeps every law of S but X = l // 27)
    Wv = []
    for l0 in range(P):
        X = l0 // 27
        w = [new() for _ in range(27)]
        l2 = [new() for _ in range(9)]
        top = [new() for _ in range(3)]
        for s in range(9):
            maj(cl, *w[3 * s:3 * s + 3], l2[s])
        for g in range(3):
            maj(cl, *l2[3 * g:3 * g + 3], top[g])
        G = [-SEL[l0]]
        cl.append(G + [-top[0], top[1]]); cl.append(G + [top[0], -top[1]])      # top word equal
        cl.append(G + [-top[1], top[2]]); cl.append(G + [top[1], -top[2]])
        for Y, (a, b, c) in enumerate(S44):
            if Y == X:
                cl.append(G + [-w[a], w[b]]); cl.append(G + [w[a], -w[b]])          # X broken: three readings equal
                cl.append(G + [-w[b], w[c]]); cl.append(G + [w[b], -w[c]])
            else:
                cl.append(G + [w[a], w[b], w[c]]); cl.append(G + [-w[a], -w[b], -w[c]])
        Wv.append(w)
    # touching laws per crossing: pool laws with a distinction in one of X's first-layer blocks
    touch = []
    for X in range(len(S44)):
        bl = set(XBLK[X])
        touch.append([j for j in range(P) if any(FB(v) in bl for v in POOL[j])])
    for l in range(P):
        X = l // 27
        w = Wv[l]
        bl = XBLK[X]
        u = {}
        for f in bl:
            mv = [new() for _ in range(3)]
            for m in range(3):
                u[3 * f + m] = mv[m]
            # majority of the block's members equals its reading w[f]
            o = new()
            maj(cl, *mv, o)
            cl.append([-SEL[l], -o, w[f]]); cl.append([-SEL[l], o, -w[f]])
        def val(x):
            return u[x] if x in u else w[FB(x)]
        for j in touch[X]:
            if j == l:
                continue
            x, y, z = POOL[j]
            cl.append([-SEL[l], -SEL[j], val(x), val(y), val(z)])
            cl.append([-SEL[l], -SEL[j], -val(x), -val(y), -val(z)])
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
        comps = L.parts(S)
        if len(comps) > 1:
            for K in comps:
                nb = {v for u in K for v in NBR[u] if v not in K}
                outer.add_clause([-SEL[i] for i in K] + [SEL[v] for v in nb])
            if rounds % 10 == 0:
                print(json.dumps({'round': rounds, 'laws': len(S), 'parts': len(comps), 'seconds': round(time.time() - t0, 1)}), flush=True)
            continue
        laws = [POOL[i] for i in S]
        res.update({'found': True, 'rounds': rounds, 'laws': len(S), 'stage': S, 'stage laws': laws,
                    'seconds to find': round(time.time() - t0, 1)})
        print(json.dumps({k: v for k, v in res.items() if k not in ('stage', 'stage laws')}), flush=True)
        res['faithful'] = order2.registered(laws)
        break
    res['seconds'] = round(time.time() - t0, 1)
    print(json.dumps({k: v for k, v in res.items() if k not in ('stage', 'stage laws')}), flush=True)
    json.dump(res, open(HERE / 'out/strict3v.json', 'w'))
