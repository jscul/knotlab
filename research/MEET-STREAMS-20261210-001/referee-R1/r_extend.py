"""Referee R1, point 5: check the extension lemma on samples. Take certificate solutions on a region (status CNF, E free,
some with blocks forced into E), extend them by the explicit rule (outside E = canonical backward hulls of forced
predecessors: V via H, R via D; other outside blocks 'not one-colour' with odd places 1, 2 alternating; inner names
completed per meeting) to a much larger box, and check every knot of the box."""
import random, json, itertools
from pysat.solvers import Solver
from r_medium import Med
from r_faith import status_cnf, sigma, part_of
L, MG, TOP = 3, 1, 8
R0 = Med(range(-MG, L + MG), range(-MG, L + TOP), all_middles=True)
cl, e = status_cnf(R0); cl = [list(t) for t in R0.K] + [[-t[0], -t[1], -t[2]] for t in R0.K] + cl
s = Solver(name='g4', bootstrap_with=cl)
BI, BJ = range(-14, 20), range(-14, 30)
BIG = Med(BI, BJ)            # box: links inside; boundary blocks just lack outside links (we check knots inside only)
S0 = set(R0.sites)
DIR = {'H': (1, 0), 'V': (0, 1), 'D': (1, 1), 'R': (1, -1)}
def pred(X):
    T, i, j = X
    if T == 'mH': return ('H', i, j)
    if T == 'H': return ('mH', i - 1, j)
    di, dj = DIR[T]; return (T, i - di, j - dj)
def hull(X, acc):
    st = [X]
    while st:
        Y = st.pop()
        if Y in acc or not (Y[1] in BI and Y[2] in BJ): continue
        acc.add(Y); st.append(pred(Y))
        if Y[0] == 'V': st.append(('H', Y[1], Y[2]))
        if Y[0] == 'R': st.append(('D', Y[1], Y[2]))
def status_of(vals, c):
    off = [k for k in range(3) if vals[k] != c]
    if not off: return 'M'
    assert len(off) == 1, (vals, c); return 'N%d' % off[0]
def run(trial, rng):
    # random certificate state, sometimes with random core blocks forced into E
    forced = [e[X] for X in rng.sample([X for X in e if 0 <= X[1] < L and 0 <= X[2] < L], rng.randint(0, 3))]
    s.set_phases([v if rng.random() < 0.5 else -v for v in range(1, len(R0.var) + len(e) + 1)])
    if not s.solve(assumptions=forced): return None
    m = s.get_model(); val = {v: (m[v - 1] > 0) * 1 for v in range(1, len(R0.var) + 1)}
    E = {X for X, ev in e.items() if m[ev - 1] > 0}
    # values on the big box
    V = {}
    for key, v in R0.var.items():
        if key in BIG.var: V[BIG.var[key]] = val[v]
    Eout = set()
    for Y in E:
        X = pred(Y)
        if (X[1], X[2]) not in S0: hull(X, Eout)
    assert not (Eout & {X for X in e}), 'an outside hull re-entered the region'
    stat = {}
    for X in BIG.rays():
        if (X[1], X[2]) in S0: stat[X] = status_of(tuple(val[R0.var[(X, k)] if X[0] == 'mH' else R0.var[(X[0], X[1], X[2], k)]] for k in range(3)), sigma(X))
        elif X in Eout: stat[X] = 'M'
    # odd places along every ray line: walk in order, choose 1/2 different from neighbours already fixed
    lines = {}
    for X in BIG.rays():
        T = 'H' if X[0] in ('H', 'mH') else X[0]
        if T == 'H': key = ('H', X[2]); pos = 2 * X[1] + (1 if X[0] == 'mH' else 0)
        elif T == 'V': key = ('V', X[1]); pos = X[2]
        elif T == 'D': key = ('D', X[1] - X[2]); pos = X[1]
        else: key = ('R', X[1] + X[2]); pos = X[1]
        lines.setdefault(key, []).append((pos, X))
    for key, lst in lines.items():
        lst.sort(); seq = [X for _, X in lst]
        fixed = [n for n, X in enumerate(seq) if X in stat]
        if not fixed:
            for n, X in enumerate(seq): stat[X] = 'N%d' % (1 + n % 2)
            continue
        f0 = fixed[0]
        for n in range(f0 - 1, -1, -1):                     # backwards from the first fixed block
            nb = stat[seq[n + 1]]; stat[seq[n]] = 'N1' if nb != 'N1' else 'N2'
        for n in range(f0 + 1, len(seq)):
            if seq[n] in stat: continue
            pb = stat[seq[n - 1]]; nxt = stat.get(seq[n + 1]) if n + 1 < len(seq) else None
            choice = [c for c in ('N1', 'N2', 'N0') if c != pb and c != nxt]
            stat[seq[n]] = choice[0]
    for X, st in stat.items():
        if (X[1], X[2]) in S0: continue
        c = sigma(X); names = BIG.blk[X]
        for k in range(3): V[names[k]] = c if st == 'M' or st != 'N%d' % k else 1 - c
    # inner names outside the region: complete each meeting
    nae = lambda a, b, c: not (a == b == c)
    def lk(Xv, Yv): return nae(Xv[0], Yv[1], Yv[2]) and nae(Xv[1], Yv[0], Yv[2]) and nae(Xv[2], Yv[0], Yv[1])
    nocomp = 0
    for x, y, z in BIG.meets:
        g, i, j = x[:3]
        if (i, j) in S0: continue
        IN1, IN2, OUT = {'G1': (('V', i, j), ('D', i, j), ('R', i, j)), 'G2': (('R', i, j), ('H', i, j), ('V', i, j))}[g]
        a, b, o = (tuple(V[t] for t in BIG.blk[B]) for B in (IN1, IN2, OUT))
        ok = False
        for p, q, r, q2, r2, p2 in itertools.product((0, 1), repeat=6):
            if nae(p2, q, r2) and nae(p2, q2, r) and lk(a, (p, q, r)) and lk(b, (p, q2, r2)) and lk((p2, q2, r2), o):
                for nm_, vv in zip((BIG.blk[x][0], BIG.blk[x][1], BIG.blk[x][2], BIG.blk[y][1], BIG.blk[y][2], BIG.blk[z][0]), (p, q, r, q2, r2, p2)): V[nm_] = vv
                ok = True; break
        nocomp += not ok
    bad = sum(1 for t in BIG.K if V[t[0]] == V[t[1]] == V[t[2]])
    return {'E_in_region': len(E), 'E_outside': len(Eout), 'meetings_without_completion': nocomp, 'violated_knots': bad, 'knots': len(BIG.K)}
rng = random.Random(7); res = []
for trial in range(30):
    r = run(trial, rng)
    if r: res.append(r)
print(json.dumps({'trials': len(res), 'all_ok': all(r['violated_knots'] == 0 and r['meetings_without_completion'] == 0 for r in res),
                  'max_E_region': max(r['E_in_region'] for r in res), 'max_E_outside': max(r['E_outside'] for r in res), 'sample': res[:3]}))
