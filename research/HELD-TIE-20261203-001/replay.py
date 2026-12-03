"""replay.py: the advisor's hand-built stage, read with this study's code.  HELD-TIE-20261203-001.

The advisor (3 December 2026, by hand) proposed a 48-knot height-2 stage on P6's crossings: in each crossing (i,i,i) the
plain cover less (a_i[0], b_i[0], c_i[0]) plus four joining knots a_(i-1)[0] x {b_i[1], b_i[2]} x {c_i[1], c_i[2]}; in
each crossing (i,i,i+1) seven knots (a_i[s], b_i[t], c_(i+1)[u]) for (s,t,u) in 001, 012, 021, 022, 110, 112, 222 (T7 with
groups A and B and members 0 and 1 exchanged).  Its localising controls: the plain stage with one exchange of
(3,12,21) for four joining knots (39 knots); and the recorded T7 labels in place of the exchanged ones.
Read here: strictness, the gate, the 27 reading triples, shared-pair components, joining knots, work groups; for every
union of copies (62 splits), whether the rest reaches it and whether it reaches the rest (exact: a counterexample state,
or every state of the part's shared distinctions shown to extend); held-pair orders from several start knots with every
prefix read by the registered gate after every birth and after every two births; and one order's weight under W_hp(q).
Usage: replay.py"""
import sys, itertools, json, random, math, time
from pathlib import Path
from pysat.solvers import Solver
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import heldtie as H
import tied

a = lambda i, m: 3 * i + m
b = lambda i, m: 9 + 3 * i + m
c = lambda k, m: 18 + 3 * k + m


def advisor_stage(t7_labels=False):
    K = []
    for i in range(3):
        for (s, t, u) in [(0, 0, 0), (1, 1, 1), (2, 2, 2), (0, 0, 1), (1, 1, 2), (2, 2, 0)]:   # P6's cover under (i,i,i)
            if (s, t, u) != (0, 0, 0):
                K.append((a(i, s), b(i, t), c(i, u)))
        for (t, u) in itertools.product((1, 2), (1, 2)):
            K.append((a((i - 1) % 3, 0), b(i, t), c(i, u)))
        pats = [(0, 0, 1), (0, 1, 2), (0, 2, 1), (0, 2, 2), (1, 1, 0), (1, 1, 2), (2, 2, 2)]
        if t7_labels:   # undo the advisor's exchange of groups A and B and of members 0 and 1
            sw = {0: 1, 1: 0, 2: 2}
            pats = [(sw[t], sw[s], u) for (s, t, u) in pats]
        for (s, t, u) in pats:
            K.append((a(i, s), b(i, t), c((i + 1) % 3, u)))
    return sorted(set(K))


def localised():
    K = [k for k in H.LAWS if k != (3, 12, 21)]
    return sorted(K + [(1, 13, 22), (1, 13, 23), (1, 14, 22), (1, 14, 23)])


def cl(knots):
    out = []
    for t in knots:
        x, y, z = (v + 1 for v in t); out.append([x, y, z]); out.append([-x, -y, -z])
    return out


def reaches(S, T, cap=200000):
    """does T reach S (some state S allows fails to extend)?  True with a witness, False if every state extends,
    None if the cap is hit"""
    VS = sorted({x for k in S for x in k}); VT = {x for k in T for x in k}
    I = [x for x in VS if x in VT]
    A = Solver(name='g4', bootstrap_with=cl(S)); B = Solver(name='g4', bootstrap_with=cl(T))
    n = 0
    try:
        while A.solve():
            n += 1
            if n > cap:
                return None, n
            m = A.get_model(); lits = [(x + 1) if m[x] > 0 else -(x + 1) for x in I]
            if not B.solve(assumptions=lits):
                return True, n
            A.add_clause([-l for l in lits])
            if not I:
                return False, n
        return False, n
    finally:
        A.delete(); B.delete()


def orders(K, starts, seeds, cad):
    """random held-pair orders (breadth by shared pairs, random choice) from each start; the gate reads the stage as
    growth from the start would: after the start and after every CAD further births (sizes 1, 1 + CAD, 1 + 2 CAD, ...;
    the referee's fix), and at the last size"""
    out = []
    for st in starts:
        for sd in range(seeds):
            rng = random.Random(sd); seq = [st]; rest = set(K) - {st}
            while rest:
                opts = [t for t in rest if any(H.share(t, u) for u in seq)]
                if not opts:
                    break
                t = rng.choice(sorted(opts)); seq.append(t); rest.discard(t)
            reads = [k for k in range(1, len(seq) + 1) if (k - 1) % cad == 0 or k == len(seq)]
            ok = all(tied.faithful(seq[:k], 27) for k in reads)
            out.append({'start': list(st), 'seed': sd, 'cadence': cad, 'reached': len(seq), 'every read prefix passes': ok})
    return out


def weight(K, start, q):
    """log10 of the chance W_hp(q) proposes one breadth-first order of K, birth by birth (a lower bound on the chance of
    growing K); cadence 1, every proposal kept"""
    pool = H.pool('cover+join'); seq = [start]; rest = set(K) - {start}; lw = 0.0
    while rest:
        held = set(seq)
        opts = [t for t in pool if t not in held and any(H.share(t, u) for u in seq)]
        j = [t for t in opts if H.joins(t)]; c_ = [t for t in opts if not H.joins(t)]
        nxt = sorted(t for t in rest if t in set(opts))[0]
        if H.joins(nxt):
            p = (q if c_ else 1.0) / len(j)
        else:
            p = ((1 - q) if j else 1.0) / len(c_)
        lw += math.log10(p); seq.append(nxt); rest.discard(nxt)
    return lw


if __name__ == '__main__':
    t0 = time.time(); res = {}
    stages = {'advisor 48': advisor_stage(), 'localised 39': localised(), 'T7 labels': advisor_stage(True)}
    for name, K in stages.items():
        r = H.read(K)
        tw = tied.Tower(K, 2, H.CROSS)
        trip = [(x, y, z) for x in range(3) for y in range(3, 6) for z in range(6, 9)]
        r['bound reading triples'] = [list(t) for t in trip if tw.bound(tw.lits(1, t), tw.sel)]
        r['in the cover+join pool'] = sum(k in set(H.pool('cover+join')) for k in K)
        r['holds the founder'] = H.FOUNDER in K
        res[name] = r
        print(name, {k: v for k, v in r.items()}, flush=True)
    K = stages['advisor 48']
    copies = [[k for k in K if H.blocks(k) == H.COPY_BLOCKS[ci]] for ci in range(H.NT)]
    if any(not cp for cp in copies):
        print('a copy holds no knot')
    unions = []
    for r_ in range(1, H.NT):
        for C in itertools.combinations(range(H.NT), r_):
            S = [k for ci in C for k in copies[ci]]; T = [k for k in K if k not in set(S)]
            rs, n1 = reaches(S, T); rt, n2 = reaches(T, S)
            unions.append({'copies': [list(H.T[ci]) for ci in C], 'rest reaches it': rs, 'it reaches the rest': rt,
                           'states tried': [n1, n2]})
    res['unions of copies (joining knots in the rest)'] = unions
    print('unions the rest never reaches:', [u['copies'] for u in unions if u['rest reaches it'] is False],
          '| undecided:', sum(u['rest reaches it'] is None for u in unions), flush=True)
    starts = [K[0], K[len(K) // 2], K[-1]]
    res['orders'] = orders(K, starts, 3, 1) + orders(K, starts, 3, 2)
    print('orders:', [(o['cadence'], o['reached'], o['every read prefix passes']) for o in res['orders']], flush=True)
    res['log10 weight of one order under W_hp(q)'] = {str(q): round(weight(K, K[0], q), 1) for q in (0.1, 0.5)}
    print(res['log10 weight of one order under W_hp(q)'], round(time.time() - t0, 1), 's')
    json.dump(res, open(HERE / 'out/replay.json', 'w'), indent=1)
