"""Referee R1, point 5: is the bare medium faithful?  Three readings.
 window W      : the W x W window stage (open edges); an implied triple there is implied by the endless medium (lower bound)
 torus W       : indices mod W; a torus state repeats to an endless state, so a triple one-colour on the torus is
                 one-colour in the endless medium (upper bound on what the endless medium implies)
 endless L M T : certificates: SAT on a box region with sign-status constraints whose every solution extends to a state
                 of the endless medium (see report, 'extension lemma'); reads every unwritten crossing triple with all
                 names in an L x L core (translation classes: touching the core's first row and first column), region =
                 core with margin M on the left, right and below, and T rows above.
Parts: place k of a ray or middle block -> part k; inner p, p2 -> 0; q, q2 -> 1; r, r2 -> 2."""
import sys, json, time, random
import numpy as np
from pysat.solvers import Solver
from r_medium import Med

def part_of(key):
    if isinstance(key[-1], int): return key[-1]                       # (T,i,j,k) or (('mH',i,j),k)
    return {'p': 0, 'p2': 0, 'q': 1, 'q2': 1, 'r': 2, 'r2': 2}[key[-1]]
def site_of(key):
    if isinstance(key[-1], int): return (key[1], key[2]) if isinstance(key[0], str) else (key[0][1], key[0][2])
    return (key[0][1], key[0][2])

def sigma(blk):          # bounce medium sign: V, H: j; mH, D, R: j + 1 (mod 2)
    T, i, j = blk
    return (j + (0 if T in ('V', 'H') else 1)) % 2

def status_cnf(M, top_unsafe=True, force_N=False):
    """clauses: every ray/middle block is M (all three names at its sign colour) iff e, else exactly one name off;
    closure: links e_Y -> e_X, meetings e_OUT -> e_IN1 or e_IN2; boundary: a block whose ray predecessor lies above the
    region (not to the left) is never in E."""
    n = len(M.var); e = {}; cl = []
    for X in M.rays(): e[X] = n + 1 + len(e)
    lit = lambda v, c: v if c == 1 else -v                              # literal 'name v has colour c'
    for X, ev in e.items():
        c = sigma(X); a, b, d = M.blk[X]
        A, B, D = lit(a, c), lit(b, c), lit(d, c)
        cl += [[-ev, A], [-ev, B], [-ev, D], [ev, -A, -B, -D], [ev, A, B], [ev, A, D], [ev, B, D]]
        if force_N: cl.append([-ev])
    for X, Y in M.links:
        if X in e and Y in e: cl.append([-e[Y], e[X]])
    preds = {Y for X, Y in M.links if X in e and Y in e}
    for x, y, z in M.meets:
        G = x[:3]; g, i, j = G
        IN1, IN2, OUT = {'G1': (('V', i, j), ('D', i, j), ('R', i, j)), 'G2': (('R', i, j), ('H', i, j), ('V', i, j))}[g]
        cl.append([-e[OUT], e[IN1], e[IN2]])
    S = set(M.sites); jmax = max(j for i, j in S); imin = min(i for i, j in S)
    if top_unsafe:
        for X in e:
            if X[0] == 'R' and X not in preds:
                i, j = X[1], X[2]
                if (i - 1, j + 1) not in S and i - 1 >= imin: cl.append([-e[X]])   # predecessor above the region
    # check the sign on every link and meeting
    for X, Y in M.links:
        if X in e and Y in e: assert sigma(X) == 1 - sigma(Y), (X, Y)
    for x, y, z in M.meets:
        g, i, j = x[:3]
        IN1, IN2, OUT = {'G1': (('V', i, j), ('D', i, j), ('R', i, j)), 'G2': (('R', i, j), ('H', i, j), ('V', i, j))}[g]
        assert sigma(IN2) == 1 - sigma(IN1) and sigma(OUT) == 1 - sigma(IN1)
    return cl, e

def cover_check(M, clauses, nvars, names_of_interest, canon=None, nrand=200, seed=1, label=''):
    """unwritten crossing triples among names_of_interest; returns those one-colour in no solution of clauses"""
    t0 = time.time()
    P = [[v for k, v in M.var.items() if v in names_of_interest and part_of(k) == c] for c in range(3)]
    for t in M.K: assert len({part_of_v[t[0]], part_of_v[t[1]], part_of_v[t[2]]}) == 3, 'a knot not crossing'
    idx = [np.array(p) for p in P]; pos = [{v: q for q, v in enumerate(p)} for p in P]
    cov = np.zeros(tuple(len(p) for p in P), dtype=bool)
    for t in M.K:                                                      # written knots: not asked
        if all(x in names_of_interest for x in t):
            q = sorted(t, key=lambda x: part_of_v[x]); cov[pos[0][q[0]], pos[1][q[1]], pos[2][q[2]]] = True
    if canon is not None: cov |= ~canon(P)
    s = Solver(name='g4', bootstrap_with=clauses); rng = random.Random(seed)
    def absorb(m):
        val = np.zeros(nvars + 1, dtype=bool); arr = np.array(m[:nvars]); val[np.abs(arr)] = arr > 0
        for c in (True, False):
            a, b, d = (val[ix] == c for ix in idx)
            cov[a[:, None, None] & b[None, :, None] & d[None, None, :]] = True
    assert s.solve(), 'no state'
    for r in range(nrand):
        s.set_phases([v if rng.random() < 0.5 else -v for v in range(1, nvars + 1)])
        assert s.solve(); absorb(s.get_model())
    left = np.argwhere(~cov); nleft0 = len(left); implied = []
    for (x, y, z) in left:
        if cov[x, y, z]: continue
        a, b, d = int(idx[0][x]), int(idx[1][y]), int(idx[2][z]); ok = False
        for sg in (1, -1):
            if s.solve(assumptions=[sg * a, sg * b, sg * d]): absorb(s.get_model()); ok = True; break
        if not ok: implied.append((a, b, d))
    s.delete()
    tot = int(np.prod(cov.shape)); asked = tot - int(np.count_nonzero(cov)) + nleft0  # approximate bookkeeping
    return implied, {'label': label, 'parts': [len(p) for p in P], 'left_after_random': nleft0, 'not_one_colour': len(implied), 'secs': round(time.time() - t0, 1)}

part_of_v = {}
if __name__ == '__main__':
    mode = sys.argv[1]
    if mode in ('window', 'torus'):
        W = int(sys.argv[2])
        M = Med(range(W), range(W), torus=W if mode == 'torus' else None)
        part_of_v.update({v: part_of(k) for k, v in M.var.items()})
        cl = [list(t) for t in M.K] + [[-t[0], -t[1], -t[2]] for t in M.K]
        imp, info = cover_check(M, cl, len(M.var), set(M.var.values()), nrand=int(sys.argv[3]) if len(sys.argv) > 3 else 150, label=f'{mode} {W}')
        inv = {v: k for k, v in M.var.items()}
        info['names'] = len(M.var); info['knots'] = len(M.K)
        info['examples'] = [[str(inv[x]) for x in t] for t in imp[:12]]
        # classify implied triples: joining triples of a link X -> Y (two names of X, one of Y, places all different)
        lk = {}
        for X, Y in M.links:
            x, y = M.blk[X], M.blk[Y]
            for a in range(3):
                for b in range(a + 1, 3):
                    c = 3 - a - b; lk[tuple(sorted((x[a], x[b], y[c])))] = (X, Y)
        info['implied_joining'] = sum(1 for t in imp if tuple(sorted(t)) in lk)
        info['joining_link_kinds'] = sorted({(lk[tuple(sorted(t))][0][0] if isinstance(lk[tuple(sorted(t))][0][0], str) else 'inner') + '->' + (lk[tuple(sorted(t))][1][0] if isinstance(lk[tuple(sorted(t))][1][0], str) else 'inner') for t in imp if tuple(sorted(t)) in lk})
        print(json.dumps(info)); json.dump(info, open(f'out/faith_{mode}_{W}.json', 'w'), indent=1)
    elif mode == 'endless':
        L, Mg, T = int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); force_N = len(sys.argv) > 5 and sys.argv[5] == 'N'
        M = Med(range(-Mg, L + Mg), range(-Mg, L + T), all_middles=True)
        part_of_v.update({v: part_of(k) for k, v in M.var.items()})
        cl, e = status_cnf(M, force_N=force_N)
        cl = [list(t) for t in M.K] + [[-t[0], -t[1], -t[2]] for t in M.K] + cl
        core = {v for k, v in M.var.items() if 0 <= site_of(k)[0] < L and 0 <= site_of(k)[1] < L}
        site_v = {v: site_of(k) for k, v in M.var.items()}
        def canon(P):
            I = [np.array([site_v[v][0] for v in p]) for p in P]; J = [np.array([site_v[v][1] for v in p]) for p in P]
            mi = np.minimum(np.minimum(I[0][:, None, None], I[1][None, :, None]), I[2][None, None, :])
            mj = np.minimum(np.minimum(J[0][:, None, None], J[1][None, :, None]), J[2][None, None, :])
            return (mi == 0) & (mj == 0)
        imp, info = cover_check(M, cl, len(M.var) + len(e), core, canon=canon, nrand=int(sys.argv[6]) if len(sys.argv) > 6 else 200, label=f'endless core {L} margin {Mg} top {T}' + (' E empty' if force_N else ''))
        inv = {v: k for k, v in M.var.items()}
        info['region_names'] = len(M.var); info['core_names'] = len(core)
        info['uncertified'] = [[str(inv[x]) for x in t] for t in imp[:40]]
        print(json.dumps(info)); json.dump(info, open(f'out/faith_endless_{L}_{Mg}_{T}{"_N" if force_N else ""}.json', 'w'), indent=1)
