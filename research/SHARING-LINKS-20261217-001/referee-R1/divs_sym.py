"""Ticket A at 24 names (and a cross-check at 20): divisions reduced to counts per issuing rule, after an exact check
that the table is invariant under every exchange of two names of one rule (so any two divisions with the same counts
are carried onto each other by a symmetry of the table and have the same rank).  Rank: certificate on a random 64x64
submatrix (mod a prime), else the full table, deduplicated, exact Bareiss capped at 5.  Reports rank-two divisions
beyond single names, crossing pairs, pairings of four names at thresholds 2, 3, 4, and rank-two divisions not in the
referee's own predicted list (single names; sides of rule-block incidences; groupings of branches at blocks of >= 4
rules; the split of an O rule with exactly two changing places)."""
import sys, json, time, itertools, ast
import numpy as np
from rlib import law, replay, living, bitmap, groups_of, swap_ok, law_net
from divs import batched_rank_ge5, full_table, bareiss_rank

_R = np.random.default_rng(7)


def fast_dedupe(M):
    """Distinct rows, then distinct columns, by 64-bit random hashes; verified exactly (no merged unequal rows)."""
    r1 = _R.integers(0, 2**63, size=M.shape[1], dtype=np.int64).astype(np.uint64)
    hr = M.astype(np.uint64) @ r1
    _, rep, inv = np.unique(hr, return_index=True, return_inverse=True)
    Mr = M[rep]
    assert (Mr[inv.ravel()] == M).all()
    r2 = _R.integers(0, 2**63, size=Mr.shape[0], dtype=np.int64).astype(np.uint64)
    hc = r2 @ Mr.astype(np.uint64)
    _, repc, invc = np.unique(hc, return_index=True, return_inverse=True)
    Md = Mr[:, repc]
    assert (Md[:, invc.ravel()] == Mr).all()
    return Md


def predicted(net, names, n):
    pos = {x: k for k, x in enumerate(names)}
    full = (1 << n) - 1
    nm = lambda rules: sum(1 << pos[x] for r in rules for x in net.exposed[r])
    out = {}
    def add(D, why):
        if D and D != full:
            D = D if not D >> (n - 1) & 1 else full ^ D
            out.setdefault(D, why)
    for k, (v, bi, m) in enumerate(net.inc):
        add(nm(net.side[k]), 'link')
    for bi, B in enumerate(net.blocks):
        ks = net.inc_block[bi]
        if len(ks) >= 4:
            branch = {k: [r for r in range(net.R) if r not in net.side[k]] for k in ks}
            for r in range(2, len(ks) - 1):
                for G in itertools.combinations(ks, r):
                    add(nm({x for k in G for x in branch[k]}), 'block-grouping')
    for v in range(net.R):
        chg = [('x', x) for x in net.exposed[v]] + [('y', k) for k in net.inc_rule[v] if net.inc[k][2] % 2]
        if len(chg) == 2:
            D = 0
            for t, ref in chg:
                D |= (1 << pos[ref]) if t == 'x' else nm(net.side[ref])
            add(D, 'two-changing split')
    return out


def run(pairs, seed=1, K=64, allowed=False):
    t0 = time.time()
    h = replay(pairs); names = living(h); n = len(names)
    bm = bitmap(h, names)
    if allowed:
        bm = (1 - bm).astype(np.uint8)
    g = groups_of(names)
    gl = [ks for _, ks in sorted(g.items())]
    sym = all(swap_ok(bm, n, ks[0], k) for ks in gl for k in ks[1:])
    assert sym
    full = (1 << n) - 1
    rng = np.random.default_rng(seed)
    types = {}
    for counts in itertools.product(*[range(len(ks) + 1) for ks in gl]):
        if sum(counts) in (0, n):
            continue
        comp = tuple(len(ks) - c for ks, c in zip(gl, counts))
        if comp in types:
            continue
        types[counts] = None
    tlist = list(types)
    Ds = np.array([sum(1 << k for ks, c in zip(gl, cnt) for k in ks[:c]) for cnt in tlist], dtype=np.int64)
    cert = np.zeros(len(Ds), dtype=bool)
    for s in range(0, len(Ds), 512):
        Db = Ds[s:s + 512]; B = len(Db)
        r = rng.integers(0, 1 << n, size=(B, K), dtype=np.int64) & Db[:, None]
        c = rng.integers(0, 1 << n, size=(B, K), dtype=np.int64) & (full ^ Db)[:, None]
        cert[s:s + B] = batched_rank_ge5(bm[r[:, :, None] | c[:, None, :]])
    rank_t = {}
    rowcls = {}
    nfull = 0
    for cnt, D, ce in zip(tlist, Ds, cert):
        if ce:
            rank_t[cnt] = 5
        else:
            nfull += 1
            Md = fast_dedupe(full_table(bm, n, int(D)))
            rank_t[cnt] = bareiss_rank(Md, 5)
            if rank_t[cnt] <= 2:
                rowcls[cnt] = (int(Md.any(axis=1).sum()), int(Md.any(axis=0).sum()))
    # expand types of rank <= 4 to divisions (side without name n-1)
    low = {}
    for cnt, rk in rank_t.items():
        if rk > 4:
            continue
        for choice in itertools.product(*[itertools.combinations(ks, c) for ks, c in zip(gl, cnt)]):
            D = sum(1 << k for ch in choice for k in ch)
            if D >> (n - 1) & 1:
                D = full ^ D
            low[D] = rk
    net = law_net(pairs, h)
    pred = predicted(net, names, n)
    show = lambda D: [names[k] for k in range(n) if D >> k & 1]
    two = [D for D, rk in low.items() if rk <= 2 and 1 < bin(D).count('1') < n - 1]
    crosses = lambda a, b: bool(a & b) and bool(a & ~b & full) and bool(b & ~a & full) and bool(full & ~(a | b))
    res = dict(pairs=pairs, reading='allowed' if allowed else 'missing', n=n, words=int(bm.sum()), blocks=sorted(len(B['rules']) for B in net.blocks),
               group_sizes=[len(ks) for ks in gl], types=len(tlist), fully_computed=nfull,
               rank_types_hist={r: sum(1 for v in rank_t.values() if v == r) for r in range(1, 6)},
               low_divisions={r: sum(1 for v in low.values() if v == r) for r in range(1, 5)},
               rank_two_beyond_singles=len(two),
               rank_two_distinct_nonzero_rows_cols=sorted(set(rowcls.values())),
               crossing_pairs=sum(1 for a, b in itertools.combinations(two, 2) if crosses(a, b)),
               unpredicted=[show(D) for D in two if D not in pred],
               predicted_not_rank_two=[(show(D), pred[D], low.get(D, 5)) for D in pred if D not in two and 1 < bin(D).count('1') < n - 1])
    qs = list(itertools.combinations(range(n), 4))
    for thr in (2, 3, 4):
        S = np.array([D for D, rk in low.items() if rk <= thr], dtype=np.int64)
        hist = {0: 0, 1: 0, 2: 0, 3: 0}
        ex = []
        for q in qs:
            qm = sum(1 << k for k in q)
            s = S & qm
            pc = np.bitwise_count(s.astype(np.uint64))
            sel = s[pc == 2]
            sel = np.where((sel >> q[0]) & 1, sel, qm ^ sel)
            k = len(np.unique(sel))
            hist[k] += 1
            if k == 2 and len(ex) < 3:
                ex.append([names[j] for j in q])
        res['pairings_rank_le_%d' % thr] = hist
        res['two_examples_%d' % thr] = ex
    res['seconds'] = round(time.time() - t0, 1)
    return res


if __name__ == '__main__':
    from states import classes
    arg = sys.argv[1]
    if arg.startswith('d'):
        d = int(arg[1:]); lo, hi = int(sys.argv[2]), int(sys.argv[3])
        hs, refused, cl = classes(d)
        cases = [m[0] for m in cl.values()][lo:hi]
    else:
        cases = [ast.literal_eval(arg)]
    allowed = sys.argv[-1] == 'allowed'
    for pairs in cases:
        print(json.dumps(run(pairs, allowed=allowed)), flush=True)
