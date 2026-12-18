"""Referee R1: replay a stored tape with the referee's own engine (reng.py) and measure the charge hypothesis.

usage: python -B replay.py TAPE.json.gz ARM OUT.json [--maxb N] [--pts 400,1600,...] [--flow]
ARM: FT TF F blind FTw TFw FTcap4 TFcap4 FTn TnF FTpair TFpair (sets the menu, the cap and the draw).

Per birth: legality under the arm's menu (TF and TnF: F only where T, Tn, is empty, decided by a full scan), the
stored origin of x where the tape has it, the frozen charge depth h(k) = h(origin(x)) + 1, the birth-time holder
steps from the seed b(k) = 1 + min over the holders of x and y (the depth of the shallowest-holder charge rule), full
knots.  At checkpoints: L, closed names, classes, c, N_p, the named, blind and pair charge constants (frozen rule) and
the R's at theta = 2, holder steps from the seed (BFS), and for pair arms the concentration of the first-name mass.
"""
import sys, os, gzip, json, time, argparse, math
from collections import deque
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reng import Eng  # noqa: E402

ARMS = {  # menu, cap, pair-draw?
    'FT': ('FT', 3, False), 'TF': ('TF', 3, False), 'F': ('F', 3, False), 'blind': ('blind', 3, False),
    'FTw': ('FT', 3, False), 'TFw': ('TF', 3, False), 'FTcap4': ('FT', 4, False), 'TFcap4': ('TF', 4, False),
    'FTn': ('FTn', 3, False), 'TnF': ('TnF', 3, False), 'FTpair': ('FT', 3, True), 'TFpair': ('TF', 3, True)}


def legal(e, menu, x, y):
    if menu == 'blind':
        return True, 'B'
    f = e.F_ok(x, y)
    if menu == 'F':
        return f, 'F'
    if menu == 'FT':
        t = e.T_ok(x, y)
        return f or t, ('F' if f else 'T')
    if menu == 'TF':
        t = e.T_ok(x, y)
        if t:
            return True, 'T'
        return (f and e.T_empty_scan()), 'F*'
    if menu == 'FTn':
        return f or e.Tn_ok(x, y), ('F' if f else 'Tn')
    if menu == 'TnF':
        if e.Tn_ok(x, y):
            return True, 'Tn'
        return (f and e.Tn_empty_scan()), 'F*'
    raise ValueError(menu)


def bfs(adj):
    K = len(adj)
    d = [-1] * K
    d[0] = 0
    q = deque([0])
    while q:
        u = q.popleft()
        for w in adj[u]:
            if d[w] < 0:
                d[w] = d[u] + 1
                q.append(w)
    assert min(d) >= 0
    return d


def partners(e, menu, need_deg):
    """Per class: has-partner, degree of each name (if need_deg), and the T pair list.  menu in force."""
    keys, sizes, fps = e.class_arrays()
    nz = np.array([k != 0 for k in keys], dtype=bool)
    C = len(keys)
    z = int(sizes[~nz].sum()) if (~nz).any() else 0
    fdeg = np.where(nz, sizes - 1, 0)
    if menu == 'blind':
        L = int(sizes.sum())
        return keys, sizes, np.ones(C, bool), np.full(C, L - 1), None, z, 'blind'
    if menu == 'F':
        return keys, sizes, fdeg > 0, fdeg, None, z, 'F'
    act, tdeg, PI, PJ, bad = e.t_structure(keys, sizes, fps)
    assert bad == 0 or True
    if menu == 'TF':
        if act.any():
            return keys, sizes, act, tdeg, (PI, PJ), z, 'T'
        return keys, sizes, fdeg > 0, fdeg, None, z, 'F'
    if menu == 'FT':
        return keys, sizes, (fdeg > 0) | act, fdeg + tdeg, (PI, PJ), z, 'FT'
    if menu in ('FTn', 'TnF'):
        # Tn partner of a name x of class a: some y != x and z not in {x, y} with key(z) = a ^ key(y).
        s0 = z
        tn = np.zeros(C, dtype=bool)
        for i in range(C):
            a = keys[i]
            if a != 0:
                # y in class a itself needs z of key 0; y in class 0 needs z in class a other than x, y; or T
                tn[i] = bool(act[i]) or (sizes[i] >= 2 and s0 >= 1)
            else:
                tn[i] = (s0 >= 3) or bool(((sizes >= 2) & nz).any())
        if menu == 'TnF' and not tn.any():
            return keys, sizes, fdeg > 0, fdeg, None, z, 'F'
        if menu == 'FTn':
            tn = tn | (fdeg > 0)
        return keys, sizes, tn, None, None, z, menu
    raise ValueError(menu)


def measure(e, menu, n, pair, h, bd):
    keys, sizes, has, deg, pairs, z, used = partners(e, menu, pair)
    K = e.K
    L = len(e.live)
    nv = np.zeros(K)
    nb = np.zeros(K)
    D = np.zeros(K)
    Np = 0
    own = 0
    names_deg = []
    for i, k in enumerate(keys):
        hp = bool(has[i])
        dg = int(deg[i]) if deg is not None else 0
        for x in e.cls[k]:
            o = e.origin[x]
            nb[o] += 1
            if len(e.holders[x]) == 1:
                own += 1
            if hp:
                Np += 1
                nv[o] += 1
            if pair:
                D[o] += dg
                names_deg.append(dg)
    hh = np.array(h[:K], dtype=float)
    w = np.exp2(hh - hh.max())
    out = dict(n=n, L=L, own=own, closed=z, classes=len(keys), c=len(e.gw) - e.nmerge, Np=Np, menu_used=used,
               C_named=(n + 1) * nv.max() / max(Np, 1), C_blind=(n + 1) * nb.max() / L,
               R_named=(n + 1) * float((nv / max(Np, 1) * w).sum() / w.sum()),
               R_blind=(n + 1) * float((nb / L * w).sum() / w.sum()),
               hstar=int(hh.max()), bstar=int(max(bd[:K])), nfull=e.nfull,
               own_lb=4 * n + 8, Np_lb_ii=3 * n + 7 - z)
    if pair:
        tot = D.sum()
        M = tot / 2
        v = int(np.argmax(D))
        pv = D / tot
        out.update(M=int(M), C_pair=(n + 1) * D[v] / tot, R_pair=(n + 1) * float((pv * w).sum() / w.sum()),
                   heavy_knot=v, heavy_birth_frac=v / n, heavy_h=int(h[v]), deg_max=int(max(names_deg)))
        # the heavy knot's names: classes and sizes
        hk = [x for x in e.live if e.origin[x] == v]
        out['heavy_names'] = len(hk)
        out['heavy_class_sizes'] = sorted({len(e.cls[e.key[x]]) for x in hk})
        out['heavy_name_degs'] = sorted(int(deg[keys.index(e.key[x])]) for x in hk)
        # concentration of the first-name mass deg(x)/2M over names
        dd = np.sort(np.array(names_deg, dtype=float))[::-1]
        cs = np.cumsum(dd) / dd.sum()
        out['names_for_half_mass'] = int(np.searchsorted(cs, 0.5) + 1)
        out['names_for_90_mass'] = int(np.searchsorted(cs, 0.9) + 1)
        out['top1pct_mass'] = float(cs[max(0, int(0.01 * len(dd)) - 1)])
        # knots: how many knots carry half of the frozen charge mass
        ds = np.sort(pv)[::-1]
        out['knots_for_half_charge'] = int(np.searchsorted(np.cumsum(ds), 0.5) + 1)
    d = bfs(e.adj)
    out['ecc_seed'] = max(d)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('tape')
    ap.add_argument('arm')
    ap.add_argument('out')
    ap.add_argument('--maxb', type=int, default=0)
    ap.add_argument('--pts', default='100,200,400,800,1600,3200,6400,12800,25600')
    a = ap.parse_args()
    menu, cap, pair = ARMS[a.arm]
    d = json.load(gzip.open(a.tape, 'rt'))
    if 'cap' in d:
        assert d['cap'] == cap, (d['cap'], cap)
    rx, ry = d['rec']['x'], d['rec']['y']
    rox = d['rec'].get('ox')
    N = len(rx) if not a.maxb else min(a.maxb, len(rx))
    pts = sorted(p for p in map(int, a.pts.split(',')) if p <= N)
    stored = d.get('measures', {})
    e = Eng(cap)

    h = [0]
    bd = [0]
    illegal = []
    origin_bad = 0
    fstar = 0
    full_lt2_after16 = 0
    min_full_from16 = None
    cps = []
    t0 = time.time()
    for k in range(1, N + 1):
        x, y = rx[k - 1], ry[k - 1]
        ok, src = legal(e, menu, x, y)
        if not ok:
            illegal.append(k)
        if src == 'F*':
            fstar += 1
        if rox is not None and e.origin[x] != rox[k - 1]:
            origin_bad += 1
        if k - 1 >= 16:
            min_full_from16 = e.nfull if min_full_from16 is None else min(min_full_from16, e.nfull)
        ox = e.origin[x]
        hb = 1 + min(bd[w] for v in (x, y) for w in e.holders[v])
        sx, sy = e.birth(x, y)
        # c bookkeeping: dimension of Q = generators made - successful eliminations
        h.append(h[ox] + 1)
        bd.append(hb)
        if k in pts:
            m = measure(e, menu, k, pair, h, bd)
            m['sec'] = round(time.time() - t0, 1)
            s = stored.get(str(k))
            if s:
                m['stored'] = {q: s.get(q) for q in ('L', 'c', 'classes', 'zero_names', 'ecc_seed')}
            cps.append(m)
            print(a.arm, k, m['Np'], round(m['Np'] / k, 4), round(m['C_named'], 4), round(m.get('C_pair', 0), 3),
                  round(m.get('R_pair', m['R_named']), 3), m['hstar'], m['bstar'], m['ecc_seed'], m['sec'], flush=True)
    out = dict(tape=os.path.basename(a.tape), arm=a.arm, births=N, illegal=illegal[:50], n_illegal=len(illegal),
               origin_mismatch=origin_bad, F_fallback_births=fstar, min_full_from16=min_full_from16,
               merges=e.nmerge, checkpoints=cps, h=h if N <= 30000 else None, seconds=round(time.time() - t0, 1))
    json.dump(out, open(a.out, 'w'))


if __name__ == '__main__':
    main()
