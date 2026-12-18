"""THREE-FLIP-20261218-001: one tape of growth with its measures.

usage: python -B grow3.py ARM SEED MAXBIRTHS OUT.json [--cap C] [--draw named|pair] [--mode reject|exact]
ARM: FT (F or T), TF (T alone, F when T is empty), F, blind, FTn, TnF (minimality dropped).

Per birth: the taken pair, its source (F or T), d before the birth, the names' origins (the knot each was fresh for) and
holder counts, how many names it spent, rank increases, class merges (all, and merges of two classes that each held
names other than the birth's own), names closed (moved to the zero class), and checks of the advisor's hand account.
At sizes 100 * 2^j <= MAXBIRTHS: mean steps apart over all knot pairs and the largest, mean ball sizes |B(r)| over all
centres for r = 0..7, the groups left when the knots within 2 or 3 steps of the seed are removed, own names by age, and
the class counts.
"""
import sys, os, json, time, argparse
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import shortest_path, connected_components

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from engine3 import Engine, Drawer, steps


def graph_csr(adj):
    K = len(adj)
    rows, cols = [], []
    for u, nb in enumerate(adj):
        for w in nb:
            rows.append(u)
            cols.append(w)
    data = np.ones(len(rows), dtype=np.int8)
    return csr_matrix((data, (rows, cols)), shape=(K, K))


def graph_measures(adj, chunk=512, rmax=7):
    """Steps apart over all pairs, ball sizes about every centre, and the groups left once the knots within 2 or 3
    steps of knot 0 are removed."""
    K = len(adj)
    G = graph_csr(adj)
    tot = 0.0
    mx = 0
    balls = np.zeros(rmax + 1)
    dist0 = None
    for s in range(0, K, chunk):
        idx = np.arange(s, min(K, s + chunk))
        D = shortest_path(G, method='D', directed=False, unweighted=True, indices=idx)
        if np.isinf(D).any():
            raise RuntimeError('knot graph not connected')
        tot += D.sum()
        mx = max(mx, int(D.max()))
        for r in range(rmax + 1):
            balls[r] += np.count_nonzero(D <= r)
        if s == 0:
            dist0 = D[0].copy()
    mean_apart = tot / (K * (K - 1))
    balls /= K
    ratios = [balls[r + 1] / balls[r] for r in range(1, rmax)]
    # groups once the seed's neighbourhood is removed
    groups = {}
    for R in (2, 3):
        keep = np.where(dist0 > R)[0]
        sub = G[keep][:, keep]
        nc, lab = connected_components(sub, directed=False)
        sizes = np.bincount(lab) if len(keep) else np.array([], dtype=int)
        sizes = sorted(sizes.tolist(), reverse=True)
        groups[str(R)] = dict(removed=int(K - len(keep)), n_groups=int(nc), large=int(sum(1 for z in sizes if z >= 0.01 * K)),
                              top=sizes[:6])
    to_seed_win = {}
    for lab, lo, hi in (('half', K // 2, K), ('quarter', K // 4, K // 2), ('eighth', K // 8, K // 4)):
        if hi > lo:
            to_seed_win[lab] = round(float(dist0[lo:hi].mean()), 4)
    return dict(K=K, mean_apart=round(float(mean_apart), 4), max_apart=mx, ecc_seed=int(dist0.max()),
                mean_to_seed=round(float(dist0.sum() / (K - 1)), 4), to_seed_by_birth_window=to_seed_win,
                balls=[round(float(b), 3) for b in balls], ratios=[round(float(x), 4) for x in ratios], groups=groups)


def columns(e, menu):
    """Available names by the age decile of their origin, in three columns: closed (class 0), nonzero without a
    partner, with a partner, under the menu ('FT', 'T' or 'F')."""
    K = e.K
    st = {}
    for key, c in e.cls.items():
        if key == 0:
            st[key] = 0
            continue
        ok = 'F' in menu and len(c.names) >= 2
        if not ok and 'T' in menu:
            ok = e.T_active(key)
        st[key] = 2 if ok else 1
    dec = [[0, 0, 0] for _ in range(10)]
    for n in e.live:
        q = min(9, e.origin[n] * 10 // K)
        dec[q][st[e.cls_of[n].key]] += 1
    return dec


def measures(e, chunk=512, rmax=7, menu=None, with_columns=False):
    out = graph_measures(e.adj, chunk, rmax)
    K = out['K']
    if with_columns and menu:
        out['columns'] = columns(e, menu)
    # own names (available, one holder) by the age of their knot
    own = np.zeros(K)
    for n in e.live:
        h = e.holders[n]
        if len(h) == 1:
            own[h[0]] += 1
    dec = []
    for q in range(10):
        lo, hi = int(K * q / 10), int(K * (q + 1) / 10)
        dec.append(round(float(own[lo:hi].mean()), 3) if hi > lo else None)
    older = own[:K // 2].sum() / max(1, own.sum())
    # zero-syndrome (closed) names by the age of their oldest holder
    zc = e.cls.get(0)
    zero_old = 0
    if zc is not None:
        zero_old = sum(1 for n in zc.names if e.origin[n] < K // 2)
    out.update(own_by_decile=dec, own_older_half_share=round(float(older), 4), L=len(e.live), c=e.c(), rank=e.rank,
               classes=e.n_classes(), zero_names=e.n_zero(), zero_names_older_half=zero_old)
    return out


COLMENU = {'FT': 'FT', 'TF': 'T', 'F': 'F'}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('arm')
    ap.add_argument('seed', type=int)
    ap.add_argument('maxb', type=int)
    ap.add_argument('out')
    ap.add_argument('--cap', type=int, default=3)
    ap.add_argument('--draw', default='named')
    ap.add_argument('--mode', default='reject')
    ap.add_argument('--sizes', default='')
    a = ap.parse_args()
    sizes = [int(s) for s in a.sizes.split(',')] if a.sizes else [100 * 2 ** j for j in range(12) if 100 * 2 ** j <= a.maxb]
    t0 = time.time()
    e = Engine(a.cap)
    dr = Drawer(e, a.arm, a.seed, mode=a.mode, draw=a.draw)
    rec = {k: [] for k in ('x', 'y', 'src', 'd', 'ox', 'oy', 'nx', 'ny', 'hx', 'hy', 'spent', 'rank_up', 'merges', 'merges_old',
                           'closed', 'same', 'zero_taken', 'fallback')}
    checks = dict(neither_dc1=0, neither_bad=0, one_dc0=0, one_bad=0, one_fresh_join_a=0, one_y_join_ab=0,
                  both_diff=0, both_diff_bad=0, z_closed=0, z_absent=0, both_same=0, both_same_bad=0,
                  old_merge_outside_both_diff=0, T_neither_triple=0, T_neither=0, merge_pairs_checked=0,
                  merge_pairs_bad=0)
    meas = {}
    seconds = {}
    for k in range(1, a.maxb + 1):
        fb0 = dr.fallback_F
        res = dr.next_pair()
        if res is None:
            meas['stopped'] = f'menu empty at birth {k}'
            break
        x, y, src = res
        d = steps(e.adj, e.holders[x], e.holders[y])
        ka, kb = e.key(x), e.key(y)
        snap = None
        if (k <= 6400 and ka != kb and len(e.holders[x]) + 1 >= a.cap and len(e.holders[y]) + 1 >= a.cap):
            snap = {n: e.key(n) for n in e.live if n != x and n != y}
        zc = e.cls.get(ka ^ kb) if ka != kb else None
        znames = [n for n in zc.names if n not in (x, y)] if zc is not None else []
        old_keys = None
        st = e.birth(x, y)
        fresh = range(e.next_name - 6, e.next_name)
        # the advisor's hand account (section B), checked at every birth
        dc = 1 - st['rank_up']
        if st['spent'] == 0:
            checks['neither_dc1'] += dc == 1
            checks['neither_bad'] += not (dc == 1 and st['merges'] == 0)
            if src == 'T' and ka != kb:
                checks['T_neither'] += 1
                checks['T_neither_triple'] += (e.key(x) ^ e.key(y)) in e.cls and e.T_ok(x, y)
        elif st['spent'] == 1:
            checks['one_dc0'] += dc == 0
            checks['one_bad'] += not (dc == 0 and st['merges_old'] == 0)
            sp_name, other, ksp = (x, y, ka) if len(e.holders[x]) >= a.cap else (y, x, kb)
            kother = kb if sp_name == x else ka
            checks['one_fresh_join_a'] += e.key(fresh[0]) == ksp
            checks['one_y_join_ab'] += e.key(other) == (ka ^ kb)
        else:
            if ka != kb:
                checks['both_diff'] += 1
                checks['both_diff_bad'] += dc != -1
                if znames:
                    checks['z_closed'] += all(e.key(n) == 0 for n in znames if n in e.cls_of)
                else:
                    checks['z_absent'] += 1
            else:
                checks['both_same'] += 1
                checks['both_same_bad'] += not (dc == 0 and st['merges_old'] == 0)
        if st['merges_old'] and not (st['spent'] == 2 and ka != kb):
            checks['old_merge_outside_both_diff'] += 1
        if snap is not None:
            # Lemma T1 case 3: every occupied pair of classes u, u + a + b merges, and nothing else does
            r = ka ^ kb
            p2n, n2p = {}, {}
            bad = False
            for n, u in snap.items():
                pl = min(u, u ^ r)
                nk = e.key(n)
                if p2n.setdefault(pl, nk) != nk or n2p.setdefault(nk, pl) != pl:
                    bad = True
                    break
                if pl == 0 and nk != 0:
                    bad = True
                    break
            checks['merge_pairs_checked'] += 1
            checks['merge_pairs_bad'] += bad
        for kk, v in (('x', x), ('y', y), ('src', src), ('d', d), ('ox', st['ox']), ('oy', st['oy']), ('nx', st['nx']),
                      ('ny', st['ny']), ('hx', st['hx']),
                      ('hy', st['hy']), ('spent', st['spent']), ('rank_up', st['rank_up']), ('merges', st['merges']),
                      ('merges_old', st['merges_old']), ('closed', st['closed']), ('same', int(st['same'])),
                      ('zero_taken', int(st['a_zero']) + int(st['b_zero'])), ('fallback', dr.fallback_F - fb0)):
            rec[kk].append(v)
        if k in sizes:
            seconds[str(k)] = round(time.time() - t0, 1)
            meas[str(k)] = measures(e, menu=COLMENU.get(a.arm), with_columns=(k in (400, 1600, 6400)))
            print(a.arm, a.seed, k, meas[str(k)]['mean_apart'], meas[str(k)]['groups']['2']['large'],
                  meas[str(k)]['groups']['3']['large'], round(time.time() - t0, 1), flush=True)
    out = dict(arm=a.arm, seed=a.seed, maxb=a.maxb, cap=a.cap, draw=a.draw, mode=a.mode, fallback_F=dr.fallback_F,
               births=len(rec['x']), measures=meas, seconds=seconds, checks=checks, rec=rec,
               total_seconds=round(time.time() - t0, 1))
    tmp = a.out + '.tmp'
    json.dump(out, open(tmp, 'w'))
    os.replace(tmp, a.out)


if __name__ == '__main__':
    main()
