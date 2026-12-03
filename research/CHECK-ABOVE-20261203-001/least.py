"""least.py: the least finished layers on the crossings' blocks.  CHECK-ABOVE-20261203-001.

On P6's height-2 crossings the knots on one crossing's blocks fall into three pairs of crossings sharing two blocks
(a_i, b_i with c_i and with c_(i+1)); the rest never restricts a pair (TIED-COPIES' Corollary 4), so a stage of such
knots binds every crossing exactly when each pair's own knots bind its two crossings, and then it is finished (constant
blocks realise every state).  For one pair: the 54 knots on its two crossings' blocks and the 4,096 states of its twelve
distinctions; a set of knots binds both crossings when it breaks every state whose three majorities on either crossing
are equal (2,048 such states).  Exact: the least size (integer program, `scipy.optimize.milp`), every least set (by
cuts), each read alone (binds each crossing alone? the gate?), and layers made of three least pair sets (the rotation
i -> i + 1 of one, and mixtures) read for strictness and the gate.
Usage: least.py | least.py sizes 8 9 10   (every binding set of those sizes for one pair, read by the gate)"""
import sys, json, itertools
from pathlib import Path
import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
_argv = sys.argv[:]
import above as A, grow as G
import tied
sys.argv = _argv

a = lambda i, m: 3 * i + m
b = lambda i, m: 9 + 3 * i + m
c = lambda k, m: 18 + 3 * k + m


def pair_knots(i):
    return [(a(i, s), b(i, t), c(k, u)) for k in (i, (i + 1) % 3) for s in range(3) for t in range(3) for u in range(3)]


def bad_states(i):
    D = [a(i, m) for m in range(3)] + [b(i, m) for m in range(3)] + [c(i, m) for m in range(3)] + \
        [c((i + 1) % 3, m) for m in range(3)]
    X = np.array(list(itertools.product((0, 1), repeat=12)), dtype=bool)
    maj = lambda cols: X[:, cols].sum(1) >= 2
    mA, mB, mC1, mC2 = maj([0, 1, 2]), maj([3, 4, 5]), maj([6, 7, 8]), maj([9, 10, 11])
    bad = ((mA == mB) & (mB == mC1)) | ((mA == mB) & (mB == mC2))
    return D, X[bad]


def least_sets(i, limit=2000):
    D, X = bad_states(i); pos = {d: j for j, d in enumerate(D)}; K = pair_knots(i)
    M = np.zeros((len(X), len(K)))
    for j, t in enumerate(K):
        v = X[:, [pos[x] for x in t]]; M[:, j] = v.all(1) | (~v).all(1)
    cons = [LinearConstraint(M, lb=1, ub=np.inf)]
    res = milp(np.ones(len(K)), constraints=cons, integrality=np.ones(len(K)), bounds=Bounds(0, 1))
    best = int(round(res.fun)); sols = []
    cons.append(LinearConstraint(np.ones((1, len(K))), lb=best, ub=best))
    while len(sols) < limit:
        r = milp(np.ones(len(K)), constraints=cons, integrality=np.ones(len(K)), bounds=Bounds(0, 1))
        if r.status != 0:
            break
        S = [j for j in range(len(K)) if r.x[j] > 0.5]; sols.append([K[j] for j in S])
        row = np.zeros((1, len(K))); row[0, S] = 1
        cons.append(LinearConstraint(row, lb=-np.inf, ub=best - 1))
    return best, sols


def rotate(t, r):
    out = []
    for x in t:
        g, rest = divmod(x, 9); blk, m = divmod(rest, 3)
        out.append(g * 9 + 3 * ((blk + r) % 3) + m)
    return tuple(out)


def by_size(i, sizes, cap=200000):
    """every binding set of each size (SAT with a cardinality bound and blocking clauses), and how many pass the gate"""
    from pysat.solvers import Solver
    from pysat.card import CardEnc, EncType
    D, X = bad_states(i); pos = {d: j for j, d in enumerate(D)}; K = pair_knots(i)
    cl = []
    for x in X:
        row = [j + 1 for j, t in enumerate(K) if len({bool(x[pos[y]]) for y in t}) == 1]
        cl.append(row)
    out = {}
    for s in sizes:
        enc = CardEnc.equals(lits=list(range(1, len(K) + 1)), bound=s, top_id=len(K), encoding=EncType.seqcounter)
        n = ok = 0; first = None
        with Solver(name='g4', bootstrap_with=cl + enc.clauses) as so:
            while n < cap and so.solve():
                m = so.get_model(); S = [j for j in range(len(K)) if m[j] > 0]; n += 1
                if G.gate_fast([K[j] for j in S]):
                    ok += 1; first = first or [K[j] for j in S]
                so.add_clause([-(j + 1) for j in S])
        out[s] = {'binding sets': n, 'capped': n >= cap, 'pass the gate': ok, 'first passing': first}
        print(s, out[s]['binding sets'], out[s]['capped'], ok, flush=True)
    return out


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'sizes':
        out = by_size(0, [int(x) for x in sys.argv[2:]], cap=300000)
        (HERE / 'out' / 'least_by_size.json').write_text(json.dumps({str(k): v for k, v in out.items()}, indent=1))
        sys.exit()
    best, sols = least_sets(0)
    print('least knots binding one pair', best, 'least sets', len(sols), flush=True)
    rows = []
    for S in sols:
        alone = []
        for k in (0, 1):
            u = tuple(sorted((0, 3, 6 + k)))
            T = [t for t in S if A.blocks_of(t) == u]
            tw = tied.Tower(T, 2, {1: A.P6}) if T else None
            alone.append(bool(T) and tw.bound(tw.lits(1, u), tw.sel))
        L = sorted(set(S) | {rotate(t, 1) for t in S} | {rotate(t, 2) for t in S})
        tw = tied.Tower(L, 2, {1: A.P6}); r = tw.read()
        rows.append({'set': S, 'binds each crossing alone': alone, 'gate (pair alone)': G.gate_fast(S),
                     'layer of three rotations': {'knots': len(L), 'strict': r['strict'],
                                                  'needed at the top': r['knots needed at the top'],
                                                  'gate': G.gate_fast(L)}})
    n = len(rows)
    summary = {'least knots binding one pair': best, 'least sets': n,
               'binding both crossings alone': sum(all(x['binds each crossing alone']) for x in rows),
               'gate (pair alone)': sum(x['gate (pair alone)'] for x in rows),
               'three rotations strict': sum(x['layer of three rotations']['strict'] for x in rows),
               'three rotations strict and gate': sum(x['layer of three rotations']['strict'] and
                                                      x['layer of three rotations']['gate'] for x in rows)}
    print(summary)
    (HERE / 'out' / 'least.json').write_text(json.dumps({'summary': summary, 'rows': rows}, indent=1))
