"""Claims 3, 4 and 5: future records from whole openings, the private count d, rivals.

For a whole opening S on N names (positions 0..N-1 are the opening names) follow every
future record of legal payments (issue sizes from SIZES) to depth DMAX, stopping a branch
at the first record where d == h. Rivals: every distinct table, under every relabelling
of the N positions, of every whole opening with the same N and h ("one matching of
names" = the identity on positions after relabelling). Each rival receives the same
record; it refuses when its table becomes empty.

Pieces: opening names grouped by later ancestry. For each piece the private tables
G(0), G(1) are obtained by running the piece's own payments from the table of all words
of that sign on its opening names. d = number of pieces with both private signs.
Everything is computed from the definitions; the rule is law.pay.

Checks at every state of every record (S and every surviving rival):
  F  the actual table equals the union over viable sign lists a of the product of G_i(a_i)
  Z  no piece has sign one available without sign zero; odd pieces have both or none
  D  d >= h; d never increases along a record
  E  at the first d == h: exactly one viable sign list, the actual table is its product,
     and every surviving rival has exactly the same present table
  B  while d > h: the exact merger chance is >= 2/N and >= max 2ps/(N(p+s-1)) over the
     pairs of pieces on which two viable sign lists differ alone; every flexible piece
     has a changeable name; internal partners of changeable names are changeable;
     every changeable name of A can pay with every changeable name of B
  Q  equality of S and a rival at any record implies a common pair product at the opening
"""
import sys, json, time, itertools, hashlib
from fractions import Fraction as Fr
import numpy as np
import law


def permute(T, n, perm):
    """Relabel: bit i of x goes to bit perm[i]."""
    idx = np.arange(1 << n)
    new = np.zeros(1 << n, dtype=np.int64)
    for i in range(n):
        new |= ((idx >> i) & 1) << perm[i]
    out = np.zeros(1 << n, dtype=bool)
    out[new] = T
    return out


def key(T):
    return hashlib.sha1(np.packbits(T).tobytes()).hexdigest()


def whole_openings(N, sizes=(4, 6)):
    """Representatives of every whole opening table with N names, with its h.
    Exhaustive with the class symmetry of exhaust12 (each table reached is a whole
    opening; every whole opening on N names is isomorphic to one listed)."""
    from exhaust12 import class_pairs
    out = {}
    for m in range(4, N + 1, 2):
        for k in range(1, m // 2 + 1):
            stack = [(law.seed(m, k), m, ['s'] * m, 0, ())]
            seen = set()
            while stack:
                T, n, cls, r, hist = stack.pop()
                kk = (n, key(T))
                if kk in seen:
                    continue
                seen.add(kk)
                if n == N:
                    out.setdefault(key(T), dict(T=T, h=k + r, origin=(m, k, hist)))
                    continue
                off = set(law.offers(T, n))
                for q in sizes:
                    if n - 2 + q > N:
                        continue
                    for a, b in class_pairs(cls):
                        if (min(a, b), max(a, b)) in off:
                            T2, n2 = law.pay(T, n, a, b, q)
                            cls2 = [c for i, c in enumerate(cls) if i not in (a, b)] + [('i', r + 1)] * q
                            stack.append((T2, n2, cls2, r + 1, hist + ((a, b, q),)))
    return list(out.values())


def orbit(T, N):
    seen = {}
    for perm in itertools.permutations(range(N)):
        U = permute(T, N, perm)
        seen.setdefault(key(U), U)
    return list(seen.values())


def common_Q(S, R, N, h):
    """Is there a perfect matching of the N names, h pairs designated opposite and the
    rest equal, whose whole product lies in S and in R? Returns a witness or None."""
    both = S & R
    idx = np.arange(1 << N)

    def matchings(rest):
        if not rest:
            yield []
            return
        a = rest[0]
        for i in range(1, len(rest)):
            b = rest[i]
            for m in matchings(rest[1:i] + rest[i + 1:]):
                yield [(a, b)] + m
    for M in matchings(list(range(N))):
        for opp in itertools.combinations(range(N // 2), h):
            Q = np.ones(1 << N, dtype=bool)
            for j, (a, b) in enumerate(M):
                diff = ((idx >> a) ^ (idx >> b)) & 1
                Q &= (diff == 1) if j in opp else (diff == 0)
            if not (Q & ~both).any():
                return dict(matching=M, opposite=[M[j] for j in opp])
    return None


class Record:
    """S together with rivals, all receiving one record."""

    def __init__(self, S, N, h, rivals):
        self.N = N
        self.h = h
        self.n = N
        self.T = S
        self.R = dict(rivals)   # rid -> table
        self.pos = list(range(N))
        self.next_id = N
        self.pieces = {x: dict(members=(x,), names=[x], P=[np.array([True, False]), np.array([False, True])],
                               s=0, hist=[]) for x in range(N)}
        self.piece_of = {x: x for x in range(N)}
        self.depth = 0
        self.dprev = N
        self.sizes_used = []
        self.path = []

    def clone(self):
        c = Record.__new__(Record)
        c.N, c.h, c.n, c.T = self.N, self.h, self.n, self.T
        c.R = dict(self.R)
        c.pos = list(self.pos)
        c.next_id = self.next_id
        c.pieces = {k: dict(members=v['members'], names=list(v['names']), P=list(v['P']), s=v['s'],
                            hist=list(v['hist'])) for k, v in self.pieces.items()}
        c.piece_of = dict(self.piece_of)
        c.depth = self.depth
        c.dprev = self.dprev
        c.sizes_used = list(self.sizes_used)
        c.path = list(self.path)
        return c

    def pay(self, a, b, q):
        u, v = self.pos[a], self.pos[b]
        self.path.append((u, v, q))
        T2, n2 = law.pay(self.T, self.n, a, b, q)
        new = list(range(self.next_id, self.next_id + q))
        self.next_id += q
        R2 = {}
        for rid, Rt in self.R.items():
            U, _ = law.pay(Rt, self.n, a, b, q)
            if U.any():
                R2[rid] = U
        self.R = R2
        self.T, self.n = T2, n2
        self.pos = [x for x in self.pos if x not in (u, v)] + new
        i, j = self.piece_of[u], self.piece_of[v]
        if i == j:
            p = self.pieces[i]
            la, lb = p['names'].index(u), p['names'].index(v)
            L = len(p['names'])
            p['P'] = [law.pay(P, L, la, lb, q)[0] for P in p['P']]
            p['names'] = [x for x in p['names'] if x not in (u, v)] + new
            p['s'] += 1
            p['hist'].append((u, v, q, tuple(new)))
            for x in new:
                self.piece_of[x] = i
        else:
            A, B = self.pieces.pop(i), self.pieces.pop(j)
            names = A['names'] + B['names']
            LA, LB = len(A['names']), len(B['names'])
            P = []
            for t in (0, 1):
                acc = np.zeros(1 << (LA + LB), dtype=bool)
                for t1 in (0, 1):
                    t2 = t ^ t1
                    acc |= np.outer(B['P'][t2], A['P'][t1]).reshape(-1)
                la, lb = names.index(u), names.index(v)
                P.append(law.pay(acc, LA + LB, la, lb, q)[0])
            c = dict(members=tuple(sorted(A['members'] + B['members'])),
                     names=[x for x in names if x not in (u, v)] + new, P=P, s=A['s'] + B['s'] + 1,
                     hist=sorted(A['hist'] + B['hist'], key=lambda z: z[3][0]) + [(u, v, q, tuple(new))])
            kk = min(i, j)
            self.pieces[kk] = c
            for x in c['names']:
                self.piece_of[x] = kk
        self.depth += 1
        self.sizes_used.append(q)

    def replay(self, k):
        """Direct private run of piece k from the sign classes (independent of the
        incremental update)."""
        p = self.pieces[k]
        out = []
        for t in (0, 1):
            names = list(p['members'])
            P = law.parity_class(len(names), t)
            for (u, v, q, new) in p['hist']:
                P, _ = law.pay(P, len(names), names.index(u), names.index(v), q)
                names = [x for x in names if x not in (u, v)] + list(new)
            assert sorted(names) == sorted(p['names']), (names, p['names'])
            perm = [p['names'].index(x) for x in names]
            out.append(permute(P, len(names), perm))
        return out

    def d(self):
        return sum(1 for p in self.pieces.values() if p['P'][0].any() and p['P'][1].any())


def viable_lists(Sopen, N, pieces_members):
    """Sign lists a (one bit per piece, in the order given) with the whole product of
    sign classes contained in the opening table."""
    idx = np.arange(1 << N)
    keyarr = np.zeros(1 << N, dtype=np.int64)
    for j, mem in enumerate(pieces_members):
        par = np.zeros(1 << N, dtype=np.int64)
        for x in mem:
            par ^= (idx >> x) & 1
        keyarr |= par << j
    cnt = np.bincount(keyarr[Sopen], minlength=1 << len(pieces_members))
    full = 1 << (N - len(pieces_members))
    return [a for a in range(1 << len(pieces_members)) if cnt[a] == full]


def analyse(rec, Sopen, rivals_open, stats, off, check_rivals_formula=True):
    """All per-state checks. Returns True when this record has reached d == h."""
    N, h, n = rec.N, rec.h, rec.n
    keys = sorted(rec.pieces)
    P = [rec.pieces[k]['P'] for k in keys]
    d = sum(1 for G in P if G[0].any() and G[1].any())
    st = stats
    st['states'] += 1
    # Z
    for k in keys:
        p = rec.pieces[k]
        G0, G1 = p['P']
        if G1.any() and not G0.any():
            st['fail_Z'].append(('one without zero', rec.depth, k))
        if len(p['members']) % 2 == 1 and (G0.any() != G1.any()):
            st['fail_Z'].append(('odd piece one sign', rec.depth, k))
    if st['replay_every'] and st['states'] % st['replay_every'] == 0:
        for k in keys:
            R0, R1 = rec.replay(k)
            if not ((R0 == P[keys.index(k)][0]).all() and (R1 == P[keys.index(k)][1]).all()):
                st['fail_replay'].append(rec.depth)
        st['replayed'] += 1
    # D
    if d > rec.dprev:
        st['fail_D'].append(('increase', rec.depth, rec.dprev, d))
    rec.dprev = d
    if d < h:
        st['fail_D'].append(('below h', rec.depth, d, h))
    st['d_hist'][d] = st['d_hist'].get(d, 0) + 1
    # F on S and (optionally) on rivals
    members = [rec.pieces[k]['members'] for k in keys]
    gpos = [[rec.pos.index(x) for x in rec.pieces[k]['names']] for k in keys]

    def union_for(Topen):
        V = viable_lists(Topen, N, members)
        U = np.zeros(1 << n, dtype=bool)
        Vlive = []
        for a in V:
            if all(P[j][(a >> j) & 1].any() for j in range(len(keys))):
                Vlive.append(a)
                U |= law.product_of_tables([(gpos[j], P[j][(a >> j) & 1]) for j in range(len(keys))], n)
        return U, Vlive
    U, Vlive = union_for(Sopen)
    if not (U == rec.T).all():
        st['fail_F'].append(rec.depth)
    if check_rivals_formula:
        for rid, Rt in list(rec.R.items())[:st.get('rival_formula_cap', 10 ** 9)]:
            Ur, _ = union_for(rivals_open[rid])
            if not (Ur == Rt).all():
                st['fail_F_rival'].append((rec.depth, rid))
    flexible = [j for j in range(len(keys)) if P[j][0].any() and P[j][1].any()]
    # every viable list has >= h ones; locks at zero
    for a in Vlive:
        if bin(a).count('1') < h:
            st['fail_D'].append(('viable list below h', rec.depth))
    # Q: equality with a rival implies a common pair product
    for rid, Rt in rec.R.items():
        if (Rt == rec.T).all():
            st['equal_seen'].add(rid)
    if d == h:
        st['reached'] += 1
        if len(Vlive) != 1 or Vlive[0] != sum(1 << j for j in flexible):
            st['fail_E'].append(('not unique', rec.depth, Vlive))
        for rid, Rt in rec.R.items():
            st['rival_survivals_at_stop'] += 1
            if not (Rt == rec.T).all():
                st['fail_E'].append(('rival differs', rec.depth, rid))
                st['counterexamples'].append(dict(rid=rid, depth=rec.depth))
        # all opening names spent: every piece has even size
        if any(len(rec.pieces[k]['members']) % 2 for k in keys):
            st['fail_E'].append(('odd piece at stop', rec.depth))
        return True
    # B: merger bound
    dcount = law.partner_counts(off, n)
    e = sum(1 for x in dcount if x)
    if e != n:
        st['not_all_eligible'] += 1
    pmerge = Fr(0)
    cross = set()
    for a_, b_ in off:
        if rec.piece_of[rec.pos[a_]] != rec.piece_of[rec.pos[b_]]:
            pmerge += (Fr(1, dcount[a_]) + Fr(1, dcount[b_])) / e
            cross.add((a_, b_))
    # changeable names
    chg = {}
    for j in flexible:
        G0, G1 = P[j]
        L = len(rec.pieces[keys[j]]['names'])
        ix = np.arange(1 << L)
        ch = [gpos[j][x] for x in range(L) if (G0 & G1[ix ^ (1 << x)]).any()]
        chg[j] = ch
        if not ch:
            st['fail_B'].append(('no changeable name', rec.depth))
    offs = set(off)
    for j in flexible:
        chs = set(chg[j])
        mine = set(gpos[j])
        for a_, b_ in off:
            if a_ in mine and b_ in mine:
                if (a_ in chs) != (b_ in chs):
                    st['fail_B'].append(('internal partner not changeable', rec.depth))
    Vset = set(Vlive)
    best = None
    qual = 0
    for i1, j1 in itertools.combinations(flexible, 2):
        flip = (1 << i1) | (1 << j1)
        if any((a ^ flip) in Vset for a in Vlive):
            qual += 1
            p_, s_ = len(chg[i1]), len(chg[j1])
            bound = Fr(2 * p_ * s_, n * (p_ + s_ - 1))
            best = bound if best is None else max(best, bound)
            for x in chg[i1]:
                for y in chg[j1]:
                    if (min(x, y), max(x, y)) not in offs:
                        st['fail_B'].append(('changeable pair refused', rec.depth))
    if qual == 0:
        st['fail_B'].append(('no two-piece change while d > h', rec.depth))
    else:
        if pmerge < best:
            st['fail_B'].append(('below 2ps bound', rec.depth, str(pmerge), str(best)))
        ratio = pmerge / best
        if st['min_ratio_ps'] is None or ratio < st['min_ratio_ps'][0]:
            st['min_ratio_ps'] = (ratio, rec.depth)
            st['min_ps_witness'] = dict(path=list(rec.path), pmerge=str(pmerge), bound=str(best), n=n,
                                        d=d, h=h, partner_counts=dcount)
    if pmerge < Fr(2, n):
        st['fail_B'].append(('below 2/N', rec.depth, str(pmerge)))
    r2 = pmerge / Fr(2, n)
    if st['min_ratio_2N'] is None or r2 < st['min_ratio_2N'][0]:
        st['min_ratio_2N'] = (r2, rec.depth)
        st['min_2N_witness'] = dict(path=list(rec.path), pmerge=str(pmerge), n=n, d=d, h=h,
                                    partner_counts=dcount)
    if len(set(dcount)) > 1:
        st['irregular_states'] += 1
    return False


def automorphisms(T, N):
    out = []
    for perm in itertools.permutations(range(N)):
        if (permute(T, N, perm) == T).all():
            out.append(perm)
    return out


def explore(Sopen, N, h, rivals, dmax, sizes, stats, nmax, rival_every=1):
    """Every record to depth dmax, up to two symmetries that act on S and on the whole
    rival set at once: (i) relabellings of opening names fixing S and the record so far
    (they map the rival set, all relabelled whole openings with this N and h, to itself);
    (ii) permutations of the unpaid fresh names of one issue (symmetric for every table)."""
    root = Record(Sopen, N, h, rivals)
    rivals_open = dict(rivals)
    G0 = automorphisms(Sopen, N)
    stats['aut_S'] = len(G0)
    # type of a position: ('o', opening name) or ('f', issue index)
    stack = [(root, [('o', x) for x in range(N)], G0)]
    while stack:
        rec, typ, G = stack.pop()
        off = law.offers(rec.T, rec.n)
        stopped = analyse(rec, Sopen, rivals_open, stats, off,
                          check_rivals_formula=(stats['states'] % rival_every == 0))
        if stopped or rec.depth >= dmax:
            if not stopped:
                stats['censored'] += 1
            continue
        reps = {}
        for a, b in off:
            ta, tb = typ[a], typ[b]
            best = None
            for g in G:
                ka = ta if ta[0] == 'f' else ('o', g[ta[1]])
                kb = tb if tb[0] == 'f' else ('o', g[tb[1]])
                kk = tuple(sorted([ka, kb]))
                if best is None or kk < best:
                    best = kk
            if best not in reps:
                reps[best] = (a, b)
        for q in sizes:
            if rec.n - 2 + q > nmax:
                continue
            for kk, (a, b) in reps.items():
                c = rec.clone()
                c.pay(a, b, q)
                typ2 = [z for i, z in enumerate(typ) if i not in (a, b)] + [('f', rec.depth + 1)] * q
                ta, tb = typ[a], typ[b]
                pair_o = sorted(z[1] for z in (ta, tb) if z[0] == 'o')

                def keeps(g):
                    img = sorted(g[x] for x in pair_o)
                    return img == pair_o
                G2 = [g for g in G if keeps(g)]
                stack.append((c, typ2, G2))
        stats['expanded'] = stats.get('expanded', 0) + 1
        if stats['expanded'] % 2000 == 0:
            print('PARTIAL', json.dumps(summarise(stats)), flush=True)


def new_stats(replay_every=5):
    return dict(states=0, reached=0, censored=0, fail_Z=[], fail_D=[], fail_F=[], fail_F_rival=[],
                fail_E=[], fail_B=[], fail_replay=[], replayed=0, replay_every=replay_every,
                counterexamples=[], rival_survivals_at_stop=0, equal_seen=set(), d_hist={},
                min_ratio_ps=None, min_ratio_2N=None, irregular_states=0, not_all_eligible=0)


def summarise(st):
    out = {}
    for k, v in st.items():
        if isinstance(v, list):
            out[k] = len(v) if k.startswith('fail') or k == 'counterexamples' else v
            if k.startswith('fail') and v:
                out[k + '_examples'] = [str(z) for z in v[:5]]
        elif isinstance(v, set):
            out[k] = len(v)
        elif isinstance(v, tuple):
            out[k] = [str(v[0]), v[1]]
        elif isinstance(v, dict):
            out[k] = {str(a): b for a, b in sorted(v.items())}
        else:
            out[k] = v
    return out


RIVAL_CAP = None
REPS = None


def main(N, dmax, sizes, nmax, hs=None, max_rivals=None, rival_every=1):
    t0 = time.time()
    reps = whole_openings(N)
    byh = {}
    for r in reps:
        byh.setdefault(r['h'], []).append(r)
    result = dict(N=N, dmax=dmax, sizes=list(sizes), nmax=nmax, cases=[])
    for h in sorted(byh):
        if hs and h not in hs:
            continue
        # every relabelled table of every whole opening with this N and h
        tables = {}
        for r in byh[h]:
            for U in orbit(r['T'], N):
                tables.setdefault(key(U), (U, r['origin']))
        tl = list(tables.values())
        print(f'N={N} h={h}: {len(byh[h])} representatives, {len(tl)} relabelled tables', flush=True)
        for si, r in enumerate(byh[h]):
            if REPS is not None and si not in REPS:
                continue
            S = r['T']
            rivals = {j: U for j, (U, o) in enumerate(tl) if key(U) != key(S)}
            if max_rivals is not None:
                rivals = dict(list(rivals.items())[:max_rivals])
            qinfo = {}
            for j, U in rivals.items():
                qinfo[j] = common_Q(S, U, N, h) is not None
            st = new_stats()
            if RIVAL_CAP is not None:
                st['rival_formula_cap'] = RIVAL_CAP
            explore(S, N, h, rivals, dmax, sizes, st, nmax, rival_every=rival_every)
            # Q: equality seen only for rivals with a common pair product
            bad = [j for j in st['equal_seen'] if not qinfo[j]]
            case = dict(h=h, rep=si, origin=str(r['origin']), rivals=len(rivals), aut=st.get('aut_S'),
                        rivals_with_common_Q=sum(qinfo.values()),
                        equal_seen_with_Q=sum(1 for j in st['equal_seen'] if qinfo[j]),
                        equal_seen_without_Q=len(bad), summary=summarise(st))
            result['cases'].append(case)
            print(json.dumps(case), flush=True)
    result['seconds'] = round(time.time() - t0, 1)
    return result


if __name__ == '__main__':
    N = int(sys.argv[1]); dmax = int(sys.argv[2])
    sizes = tuple(int(x) for x in sys.argv[3].split(','))
    nmax = int(sys.argv[4])
    hs = [int(x) for x in sys.argv[5].split(',')] if len(sys.argv) > 5 and sys.argv[5] != '-' else None
    mr = int(sys.argv[6]) if len(sys.argv) > 6 and sys.argv[6] != '-' else None
    re_ = int(sys.argv[7]) if len(sys.argv) > 7 else 1
    if len(sys.argv) > 8:
        RIVAL_CAP = int(sys.argv[8])
    if len(sys.argv) > 9:
        REPS = [int(x) for x in sys.argv[9].split(',')]
    res = main(N, dmax, sizes, nmax, hs, mr, re_)
    res['rival_every'] = re_
    out = f'futures_N{N}_d{dmax}_q{"-".join(map(str, sizes))}_n{nmax}' + (f'_h{sys.argv[5]}' if hs else '') + \
        (f'_reps{sys.argv[9].replace(",", "-")}' if REPS is not None else '') + '.json'
    json.dump(res, open(out, 'w'), indent=1)
    print('wrote', out, res['seconds'])
