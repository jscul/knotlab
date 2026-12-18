"""Finite ingredients of the count for the class (ticket F, entry B543),
independent code. Opening = the seed (h = 2 at the opening).

At every state reached by legal payments from the seed E \\ L (walk with literal
twins refined by birth group, so that skipped pairs are images under a
symmetry of both the table and the history):
  * pieces = seed names joined by the history; G_i(t) = the private table of
    piece i grown from "inputs of sum t" through the piece's own payments;
  * check literally: actual table = union over viable tuples alpha of the
    products of G_i(alpha_i), where alpha is viable when every G_i(alpha_i)
    is nonempty and the whole seed product of sums alpha lies in E \\ L;
  * d = number of pieces with both private signs; check d >= 2, every viable
    tuple has >= 2 ones, the viable set has at least 2**(d-2) members, a
    unique viable tuple exactly when d = 2; zero is available on every piece
    that is viable with one; odd pieces have both signs.
Usage: foundation_count.py <out.json> m:q:depth ...
"""
import sys, json, time, hashlib
from multiprocessing import Pool
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from foundation_law import *
from foundation_subspaces import all_subspaces, orbits, from_mask, generated


def private_tables(m, hist, names_now):
    """For each piece: its seed inputs, its living names (positions in
    names_now order) and the two private tables."""
    owner = {n: n for n in range(1, m + 1)}         # name -> piece root (seed name)
    members = {n: [n] for n in range(1, m + 1)}      # root -> seed inputs
    pays = {n: [] for n in range(1, m + 1)}          # root -> payments
    for (a, b), issue in hist:
        ra, rb = owner[a], owner[b]
        if ra != rb:
            members[ra] += members.pop(rb)
            pays[ra] += pays.pop(rb)
            for n, r in list(owner.items()):
                if r == rb:
                    owner[n] = ra
        pays[ra].append(((a, b), issue))
        for n in issue:
            owner[n] = ra
    out = []
    for root, inputs in members.items():
        inputs = sorted(inputs)
        k = len(inputs)
        tabs = {}
        for t in (0, 1):
            pc = popcount_table(k)
            T = (pc.astype(np.int64) % 2 == t)
            st = State(inputs, T.copy(), [], 10 ** 6)
            for (a, b), issue in pays[root]:
                q = len(issue)
                st2 = pay(st, a, b, q)
                # rename fresh names to the actual issue names
                st2.names = st2.names[:-q] + list(issue)
                st = st2
            tabs[t] = st
        living = [n for n in names_now if owner.get(n) == root]
        assert sorted(living) == sorted(tabs[0].names), (living, tabs[0].names)
        out.append(dict(inputs=inputs, names=tabs[0].names, G={t: tabs[t].T for t in (0, 1)}))
    return out


def assemble(pieces, names_now, combo):
    """Product table of G_i(combo_i) laid out in names_now order."""
    # build in concatenated order then permute axes
    order = []
    T = np.ones(1, dtype=bool)
    for pcs, t in zip(pieces, combo):
        g = pcs['G'][t]
        T = (g[:, None] & T[None, :]).reshape(-1)      # new piece's bits are higher
        order = order + pcs['names']
    N = len(order)
    V = T.reshape((2,) * N)          # axis k <-> bit N-1-k of the concatenated order
    # target: bit i <-> names_now[i]; axis for names_now[i] must be N-1-i
    src_axis = {n: N - 1 - order.index(n) for n in order}
    perm = [src_axis[names_now[N - 1 - k]] for k in range(N)]
    return np.transpose(V, perm).reshape(-1)


def check_state(m, Ls, st):
    pieces = private_tables(m, st.history, st.names)
    avail = [[t for t in (0, 1) if pcs['G'][t].any()] for pcs in pieces]
    viable = []
    for combo in itertools.product(*avail):
        ok = True
        # whole seed product of sums combo inside E \ L
        for x in range(1 << m):
            good = True
            for pcs, t in zip(pieces, combo):
                s = sum((x >> (i - 1)) & 1 for i in pcs['inputs']) % 2
                if s != t:
                    good = False
                    break
            if good and (bin(x).count('1') % 2 == 1 or x in Ls):
                ok = False
                break
        if ok:
            viable.append(combo)
    U = np.zeros(1 << st.N, dtype=bool)
    for combo in viable:
        U |= assemble(pieces, st.names, combo)
    d = sum(1 for a in avail if len(a) == 2)
    info = dict(pieces=len(pieces), d=d, viable=len(viable),
                product_formula=bool(np.array_equal(U, st.T)),
                min_ones=min((sum(c) for c in viable), default=None),
                zero_ok=all((0 in a) for a in avail if 1 in a),
                odd_both=all(len(a) == 2 for pcs, a in zip(pieces, avail) if len(pcs['inputs']) % 2 == 1))
    info['d_ge_2'] = d >= 2
    info['family_ok'] = len(viable) >= 2 ** (d - 2) if d >= 2 else False
    info['unique_iff_d2'] = (len(viable) == 1) == (d == 2)
    return info


def run_job(args):
    m, q, depth, rep, mask = args
    Ls = set(from_mask(mask))
    st0 = seed_state(m, lambda x: bin(x).count('1') % 2 == 0 and x not in Ls)
    seen = set()
    agg = {}
    bad = []

    def visit(st, r, seq):
        key = hashlib.sha1(st.T.tobytes()).hexdigest() + str(sorted(map(tuple, (sorted(p) for p, _ in st.history))))
        if key in seen:
            return
        seen.add(key)
        info = check_state(m, Ls, st)
        a = agg.setdefault(r, dict(states=0, failures=0, d_values={}, stops_d2=0))
        a['states'] += 1
        a['d_values'][info['d']] = a['d_values'].get(info['d'], 0) + 1
        if info['d'] == 2:
            a['stops_d2'] += 1
        if not all(info[k] for k in ('product_formula', 'zero_ok', 'odd_both', 'd_ge_2', 'family_ok', 'unique_iff_d2')) \
                or (info['min_ones'] is not None and info['min_ones'] < 2):
            a['failures'] += 1
            bad.append(dict(seq=seq, **{k: v for k, v in info.items()}))
        if r == depth:
            return
        lp = legal_pairs(st)
        tw0 = twin_classes(st)
        birth = {}
        for t_, (_, issue) in enumerate(st.history):
            for n in issue:
                birth[n] = t_ + 1
        # refine literal twins by birth group, so a reduced pair is also an
        # image under a symmetry of the history (pieces are transported)
        tw = [(tw0[k], birth.get(st.names[k], 0)) for k in range(st.N)]
        reps = {}
        for i, j in lp:
            reps.setdefault((min(tw[i], tw[j]), max(tw[i], tw[j]), tw[i] == tw[j]), (i, j))
        for i, j in reps.values():
            a_, b_ = st.names[i], st.names[j]
            visit(pay(st, a_, b_, q), r + 1, seq + [[a_, b_]])
    t = time.time()
    visit(st0, 0, [])
    return dict(m=m, q=q, depth=depth, rep=rep, generated=generated(mask, m),
                stats={str(k): v for k, v in sorted(agg.items())}, failures=bad[:20],
                seconds=round(time.time() - t, 1))


if __name__ == '__main__':
    jobs = []
    for spec in sys.argv[2:]:
        m, q, depth = map(int, spec.split(':'))
        for k, o in enumerate(orbits(m, all_subspaces(m))):
            jobs.append((m, q, depth, k, min(o)))
    with Pool(4) as pool:
        res = pool.map(run_job, jobs, chunksize=1)
    json.dump(res, open(sys.argv[1], 'w'), indent=1, default=str)
    for r in res:
        print(r['m'], r['q'], r['depth'], r['rep'], r['generated'],
              {k: (v['states'], v['failures'], v['stops_d2']) for k, v in r['stats'].items()}, r['seconds'])
