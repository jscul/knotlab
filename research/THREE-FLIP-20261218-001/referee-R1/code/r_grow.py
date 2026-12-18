"""Referee R1: one tape on my engine, with my own measures.  Imports nothing from the study's bench/.

usage: python -B r_grow.py ARM SEED MAXB OUT.json [--protocol study|mine] [--pivot high|low] [--cap 3]
ARM: FT, TF, F, blind.  protocol 'study' re-implements the study's random calls (to replay its tapes pair for pair);
'mine' uses my own numpy draws (independent samples of the same law).

Per birth: x, y, d, origins, holder counts, newest holders, names spent, rank change, merges of old classes (counted
from the partition, not from the engine's moves), names closed, and the Lemma T1 checks:
  c changes by +1 / 0 / -1 as no name / one name or both of one class / both of different classes are spent;
  the number of classes among the old names (available before, not taken) falls by exactly the number of occupied
  pairs {u, u + a + b} in case 3 with a != b, and by 0 otherwise;
  fresh names take class e_k (case 1) or class a (cases 2, 3); in case 2 the other name takes a + b;
  in case 3 with a != b every old name of class a + b is closed;
  no old name moves to class 0 except as the lemma's two routes.
At checkpoints: the partition of the available names recomputed from scratch from the spent names alone (an echelon
basis keyed by the lowest bit) against the engine's.
At sizes 100 * 2^j: steps apart over all pairs (scipy csgraph BFS), the largest, steps to the seed, ball sizes about every
centre for r = 0..7, groups after removing the seed's 2- and 3-ball.
"""
import sys, os, json, time, argparse
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import shortest_path, connected_components
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from r_engine import Eng, steps, StudyProtocolDraw, MyDraw


def scratch_partition(e):
    """Classes of the available names from the spent names alone: fully reduced basis, pivots at lowest bits."""
    basis = {}
    for n, hs in e.holders.items():
        if n in e.key:
            continue
        v = 0
        for h in hs:
            v ^= 1 << h
        for p in sorted(basis):
            if (v >> p) & 1:
                v ^= basis[p]
        if v:
            p = (v & -v).bit_length() - 1
            for q in list(basis):
                if (basis[q] >> p) & 1:
                    basis[q] ^= v
            basis[p] = v
    canon = []
    for i in range(e.K):
        canon.append(basis[i] ^ (1 << i) if i in basis else (1 << i))
    groups = {}
    for n in e.live:
        k = 0
        for h in e.holders[n]:
            k ^= canon[h]
        groups.setdefault(k, set()).add(n)
    return {frozenset(v) for v in groups.values()}, frozenset(groups.get(0, ())), len(basis)


def graph_measures(adj, rmax=7, chunk=512):
    K = len(adj)
    rows, cols = [], []
    for u, nb in enumerate(adj):
        rows.extend([u] * len(nb))
        cols.extend(nb)
    G = csr_matrix((np.ones(len(rows), dtype=np.int8), (rows, cols)), shape=(K, K))
    tot = 0.0
    mx = 0
    balls = np.zeros(rmax + 1)
    dist0 = None
    for s in range(0, K, chunk):
        idx = np.arange(s, min(K, s + chunk))
        D = shortest_path(G, directed=False, unweighted=True, indices=idx)
        assert not np.isinf(D).any()
        tot += D.sum()
        mx = max(mx, int(D.max()))
        for r in range(rmax + 1):
            balls[r] += np.count_nonzero(D <= r)
        if s == 0:
            dist0 = D[0].copy()
    balls /= K
    groups = {}
    for R in (2, 3):
        keep = np.where(dist0 > R)[0]
        sub = G[keep][:, keep]
        nc, lab = connected_components(sub, directed=False)
        sizes = sorted(np.bincount(lab).tolist(), reverse=True) if len(keep) else []
        left = len(keep)
        groups[str(R)] = dict(removed=int(K - left), large=int(sum(1 for z in sizes if z >= 0.01 * K)), top=sizes[:6],
                              u=(1 - sizes[0] / left) if left else None)
    return dict(K=K, mean_apart=float(tot / (K * (K - 1))), max_apart=mx, mean_to_seed=float(dist0.sum() / (K - 1)),
                ecc_seed=int(dist0.max()), balls=balls.tolist(), ratios=[balls[r + 1] / balls[r] for r in range(1, rmax)],
                groups=groups, to_seed_half=float(dist0[K // 2:].mean()), to_seed_quarter=float(dist0[K // 4:K // 2].mean()))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('arm'); ap.add_argument('seed', type=int); ap.add_argument('maxb', type=int); ap.add_argument('out')
    ap.add_argument('--protocol', default='study'); ap.add_argument('--pivot', default='high')
    ap.add_argument('--cap', type=int, default=3)
    ap.add_argument('--checkpoints', default='100,400,1600,6400')
    ap.add_argument('--nomeasure', action='store_true'); ap.add_argument('--draw', default='named')
    a = ap.parse_args()
    e = Eng(a.cap, a.pivot)
    dr = StudyProtocolDraw(e, a.arm, a.seed, a.draw) if a.protocol == 'study' else MyDraw(e, a.arm, a.seed)
    sizes = [100 * 2 ** j for j in range(12) if 100 * 2 ** j <= a.maxb]
    cps = {int(v) for v in a.checkpoints.split(',') if v}
    rec = {k: [] for k in ('x', 'y', 'src', 'd', 'ox', 'oy', 'nx', 'ny', 'hx', 'hy', 'spent', 'dc', 'merges', 'closed')}
    T1 = dict(bad_dc=0, bad_merge=0, bad_fresh=0, bad_case2_other=0, bad_z=0, bad_close_route=0, case3_diff=0,
              merges_total=0, closed_route_T=0, closed_route_F1=0)
    scratch = []
    meas = {}
    t0 = time.time()
    for k in range(1, a.maxb + 1):
        res = dr.next()
        if res is None:
            meas['stopped'] = k
            break
        x, y, src = res
        d = steps(e.adj, e.holders[x], e.holders[y])
        a_, b_ = e.key[x], e.key[y]
        r = a_ ^ b_
        c_before = e.K - e.rank
        # classes among the old names (not x, y) before; only x's and y's classes can lose all their old names
        will_x = len(e.holders[x]) + 1 >= a.cap
        will_y = len(e.holders[y]) + 1 >= a.cap
        case3diff = will_x and will_y and a_ != b_
        only_xy = sum(1 for kk in {a_, b_} if not (e.cls[kk] - {x, y}))
        n_old_classes_before = len(e.cls) - only_xy
        if case3diff:
            ok_before = {kk for kk, ns in e.cls.items() if ns - {x, y}}
            pairs_occ = sum(1 for u in ok_before if (u ^ r) in ok_before) // 2
            zclass = set(e.cls.get(r, set())) - {x, y}
        else:
            pairs_occ = 0
            zclass = set()
        wit_a = next(iter(e.cls[a_] - {x, y}), None)
        wit_b = next(iter(e.cls[b_] - {x, y}), None)
        wit_ab = next(iter(e.cls.get(r, set()) - {x, y}), None)
        zero_before = set(e.cls.get(0, set())) - {x, y}
        info = e.birth(x, y)
        fresh = info['fresh']
        newset = set(fresh) | {x, y}
        cand = {e.key[f] for f in fresh} | {e.key[v] for v in (x, y) if v in e.key}
        only_new = sum(1 for kk in cand if not (e.cls[kk] - newset))
        n_old_classes_after = len(e.cls) - only_new
        merges = n_old_classes_before - n_old_classes_after
        dc = (e.K - e.rank) - c_before
        sp = info['spent']
        exp_dc = 1 if sp == 0 else (-1 if case3diff else 0)
        T1['bad_dc'] += dc != exp_dc
        T1['bad_merge'] += merges != pairs_occ
        T1['merges_total'] += merges
        fk = e.key[fresh[0]]
        badf = any(e.key[f] != fk for f in fresh)
        if sp == 0:
            # fresh form a class of their own (e_k); x joins it only if a = 0, y only if b = 0
            badf |= any(e.key[v] == fk for v, c0 in ((x, a_), (y, b_)) if c0 != 0)
            badf |= len(e.cls[fk] - newset) > 0
        else:
            # cases 2 and 3: the fresh names join class a (the spent name's class); witnessed by an old name of class a
            spent_cls = a_ if will_x else b_
            w = wit_a if will_x else wit_b
            if w is not None:
                badf |= e.key[w] != fk
            T1['fresh_witnessed'] = T1.get('fresh_witnessed', 0) + (w is not None)
        T1['bad_fresh'] += badf
        if sp == 1:
            other = y if will_x else x
            bad2 = (e.key[other] == 0) != (a_ == b_)
            if wit_ab is not None and a_ != b_:
                bad2 |= e.key[wit_ab] != e.key[other]
                T1['case2_witnessed'] = T1.get('case2_witnessed', 0) + 1
            T1['bad_case2_other'] += bad2
        zero_after = set(e.cls.get(0, set())) - newset
        newly_closed = zero_after - zero_before
        if case3diff:
            T1['case3_diff'] += 1
            T1['bad_z'] += not zclass <= zero_after
            T1['closed_route_T'] += len(newly_closed)
            T1['bad_close_route'] += newly_closed != zclass
        else:
            T1['bad_close_route'] += len(newly_closed) > 0
        closed_taken = (sp == 1 and a_ == b_)
        if closed_taken:
            T1['closed_route_F1'] += 1
        for kk, v in (('x', x), ('y', y), ('src', src), ('d', d), ('ox', info['ox']), ('oy', info['oy']),
                      ('nx', info['nx']), ('ny', info['ny']), ('hx', info['hx']), ('hy', info['hy']), ('spent', sp),
                      ('dc', dc), ('merges', merges), ('closed', len(newly_closed) + int(closed_taken))):
            rec[kk].append(v)
        if k in cps:
            part, zero, rk = scratch_partition(e)
            mp, mz = e.partition()
            scratch.append(dict(births=k, same_partition=(part == mp and zero == mz), rank_same=(rk == e.rank),
                                classes=len(mp), zero=len(mz)))
        if k in sizes and not a.nomeasure:
            m = graph_measures(e.adj)
            own = np.zeros(e.K)
            for n in e.live:
                if len(e.holders[n]) == 1:
                    own[e.holders[n][0]] += 1
            m['own_older_half'] = float(own[:e.K // 2].sum() / own.sum())
            m['c'] = e.K - e.rank
            m['L'] = len(e.live)
            m['seconds'] = round(time.time() - t0, 1)
            meas[str(k)] = m
            print(a.arm, a.seed, k, round(m['mean_apart'], 4), m['groups']['2']['large'], m['groups']['3']['large'],
                  m['seconds'], flush=True)
    out = dict(arm=a.arm, seed=a.seed, protocol=a.protocol, pivot=a.pivot, cap=a.cap, fallback=dr.fallback,
               births=len(rec['x']), T1=T1, scratch=scratch, measures=meas, rec=rec, seconds=round(time.time() - t0, 1))
    json.dump(out, open(a.out, 'w'))


if __name__ == '__main__':
    main()
