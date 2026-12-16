"""Claim 5: rebuild the entrance from the original eight and the joint-payment comparison,
with every competitor, using the decision-diagram engine (my own code).
Global names: seed 1..8, payment k issues 9+6k..14+6k. Local name x <-> global x+38."""
from fractions import Fraction as Q
from math import comb, prod
import json
import sys
import time
import mdd

OFF = 38
ENTRANCE = [(1, 2), (3, 9), (4, 10), (5, 11), (6, 12), (7, 8)]
ORDERS = {'0123': (31, 37, 43, 49), '1023': (37, 31, 43, 49), '0132': (31, 37, 49, 43),
          '1032': (37, 31, 49, 43), '0321': (31, 49, 43, 37)}


def local_path(order):
    path = [(1, 2), (3, 7), (4, 8), (5, 6), (13, 19), (14, 20), (15, 21), (16, 22)]
    path += [(g, g + 1) for g in order]
    # singles: older pairs of each group in increasing order, then 55, 67; outside donor
    # is 9 for the first, then the first slot of the issue just made
    for x in [33, 34, 39, 40, 45, 46, 51, 52, 55, 67]:
        k = len(path)
        donor = 9 if k == 12 else 7 + 6 * (k - 1)
        path.append((x, donor))
    return path


def info(st, x, y, family):
    L, deg, e = st.menu()
    A, B = st.where[x], st.where[y]
    legal = L[A, B]
    offers = 0
    gs = sorted(st.groups)
    for i, G in enumerate(gs):
        for H in gs[i:]:
            if L[G, H]:
                offers += comb(st.size(G), 2) if G == H else st.size(G) * st.size(H)
    fam_groups = [G for G in gs if set(st.groups[G]) <= family]
    assert all(set(st.groups[G]) <= family or not (set(st.groups[G]) & family) for G in gs)
    T = sum(st.size(G) for G in fam_groups if deg[G] > 0)
    mult = comb(st.size(A), 2) if A == B else st.size(A) * st.size(B)
    if legal:
        named_g = Q(1, e) * (Q(1, deg[A]) + Q(1, deg[B]))
        named_l = Q(1, T) * (Q(1, deg[A]) + Q(1, deg[B]))
    else:
        named_g = named_l = Q(0)
    parts = st.parts(L)
    # local parts: those inside the family; check no part straddles the family boundary
    for p in parts:
        assert set(p) <= family or not (set(p) & family)
    lparts = sorted(len(p) for p in parts if set(p) <= family)
    # completeness of every part: all pairs inside a part legal
    for p in parts:
        ps = {st.where[v] for v in p}
        for G in ps:
            for H in ps:
                if G != H or st.size(G) >= 2:
                    assert L[G, H], 'part not complete'
    return dict(pair=(x, y), legal=bool(legal), e=e, T=T, deg=(deg[A], deg[B]), offers=offers,
                named_global=named_g, named_local=named_l, mult=mult,
                origin_global=named_g * mult, origin_local=named_l * mult, local_parts=lparts)


def run(orders=ORDERS):
    out = {}
    t0 = time.time()
    mg = mdd.M()
    st = mdd.seed_state(mg, 8, {2, 4, 6}, 6)
    ent = []
    for x, y in ENTRANCE:
        r = info(st, x, y, set(range(1, 10 ** 6)))
        ent.append(r)
        st = st.pay(x, y)
    E = st.where[39]
    assert st.groups[E] == tuple(range(39, 45))
    ws, same = st.separate(E)
    out['entrance'] = dict(named=prod(r['named_global'] for r in ent), origins=prod(r['origin_global'] for r in ent),
                           last=ent[-1], E_weights=ws, E_separate=same,
                           parts=sorted(len(p) for p in st.parts()))
    base = st
    results = {}
    for key, order in orders.items():
        st = base
        family = set(range(39, 45))
        rows = []
        for (x, y) in local_path(order):
            gx, gy = x + OFF, y + OFF
            r = info(st, gx, gy, family)
            assert r['legal'], (key, x, y)
            rows.append(r)
            st = st.pay(gx, gy)
            family |= set(range(st.nxt - 6, st.nxt))
        pre = st
        res = dict(prefix=rows)
        for label, (x, y) in [('joint', (41, 53)), ('instead', (80, 86))]:
            r = info(pre, x + OFF, y + OFF, family)
            res[label] = r
            if r['legal']:
                after = pre.pay(x + OFF, y + OFF)
                fam2 = family | set(range(after.nxt - 6, after.nxt))
                res[label + '_after'] = after
                rel = {}
                for g in (61, 67, 73, 139):
                    A = after.where.get(g + OFF)
                    if A is not None:
                        rel[g] = after.separate(A)
                res[label + '_released'] = rel
                if label == 'instead':
                    r2 = info(after, 41 + OFF, 53 + OFF, fam2)
                    res['joint_after_instead'] = r2
        res['pre'] = pre
        results[key] = res
        print(key, 'done', f'{time.time() - t0:.1f}s', flush=True)
    return out, results


def fmt(r):
    return {k: (str(v) if isinstance(v, Q) else v) for k, v in r.items()}


if __name__ == '__main__':
    out, results = run()
    e = out['entrance']
    print('entrance named', e['named'], 'origins', e['origins'], 'last', fmt(e['last']))
    print('E weights', e['E_weights'], 'separate', e['E_separate'], 'parts', e['parts'])
    for key, res in results.items():
        rows = res['prefix']
        print(f'--- order {key}')
        print('  first four local origin product', prod(r['origin_local'] for r in rows[:4]))
        print('  prefix (22) local named', prod(r['named_local'] for r in rows), ' local origin', prod(r['origin_local'] for r in rows))
        print('  local parts before trial', rows[-1]['local_parts'], '-> trial cut parts computed below')
        for label in ('joint', 'instead', 'joint_after_instead'):
            if label in res:
                print('  ', label, fmt(res[label]))
        for label in ('joint_released', 'instead_released'):
            if label in res:
                print('  ', label, res[label])
        if res['joint']['legal']:
            tot = prod(r['origin_local'] for r in rows) * res['joint']['origin_local']
            print('  full 23-payment local origin record', tot)
            glob = out['entrance']['origins'] * prod(r['origin_global'] for r in rows) * res['joint']['origin_global']
            print('  from-eight consecutive global origin record', glob)
    # swap control
    a, b = results['0123'], results['0321']
    print('pre-joint tables identical (0123 vs 0321):', a['pre'].H == b['pre'].H)
    print('post-joint tables identical (0123 vs 0321):', a['joint_after'].H == b['joint_after'].H,
          ' same groups:', a['joint_after'].groups == b['joint_after'].groups)
    pres = {k: r['pre'].H for k, r in results.items()}
    print('distinct pre-trial tables over five orders:', len(set(pres.values())))
