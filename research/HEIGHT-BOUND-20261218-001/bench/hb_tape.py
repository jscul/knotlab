"""HEIGHT-BOUND-20261218-001: replay one stored tape and measure the charge bound's hypothesis and the charge tree.

usage: python -B hb_tape.py TAPE.json[.gz] OUT.json [--arm NAME]

The tape is THREE-FLIP-20261218-001's (bench/out/grow/*.json.gz) or one regrown by regrow.py: its births (x, y) are
replayed through THREE-FLIP's engine (imported read-only), and the stored origin of every first name is checked.

The charge rule: birth k is charged to the origin (first holder) of its first name x (the name the named draw picks
first; for the pair and blind draws x is a uniformly random end of the drawn pair).  Depth h(k) = h(origin(x)) + 1.

Per birth: the charge-tree depth (and the alternative rule, the origin of y); full knots (no spent name) and names held
exactly twice.  At checkpoints: L (available names), own names, closed names (class 0), N_p (names with a partner under
the arm's menu), the largest number n_v of partnered names with one origin v, the named-draw charge constant
C_n = (n + 1) max_v n_v / N_p, the knot graph's holder steps from the seed (largest and mean), and for pair-draw arms the
exact random-end charge chance max_v sum_{x in A_v} deg(x) / (2M) and the touching share, each times n + 1, and the
constants of two post-hoc rules (the end of smaller degree; the least-touched holder).
The fields R2_mindeg and R2_leastload are hybrids (those rules' charges weighted by the first-name tree's depths, the
advisor's finding): they are not the lemma's R for those rules and are not reported.
"""
import sys, os, gzip, json, time, argparse
from collections import deque
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TF_BENCH = os.path.normpath(os.path.join(HERE, '..', '..', 'THREE-FLIP-20261218-001', 'bench'))
sys.path.insert(0, TF_BENCH)
sys.path.insert(0, HERE)
from engine3 import Engine  # noqa: E402
import hbmeas  # noqa: E402

MENU = {'FT': 'FT', 'FTw': 'FT', 'FTpair': 'FT', 'FTcap4': 'FT', 'TF': 'T', 'TFw': 'T', 'TFpair': 'T', 'TFcap4': 'T',
        'F': 'F', 'blind': 'blind', 'FTn': 'FTn', 'TnF': 'Tn'}
FALLBACK = {'T': 'F', 'Tn': 'F'}


def checkpoints(maxb):
    pts = set()
    for j in range(12):
        for m in (100, 150):
            v = m * 2 ** j
            if v <= maxb:
                pts.add(v)
    pts.add(maxb)
    return sorted(pts)


def bfs_seed(adj):
    K = len(adj)
    dist = [-1] * K
    dist[0] = 0
    dq = deque([0])
    while dq:
        u = dq.popleft()
        du = dist[u] + 1
        for w in adj[u]:
            if dist[w] < 0:
                dist[w] = du
                dq.append(w)
    if min(dist) < 0:
        raise RuntimeError('knot graph not connected')
    return dist


def least_loaded(e, cl, deg, pairs, menu_used, K):
    touch = np.zeros(K, dtype=np.float64)
    cdeg = {}
    for i, c in enumerate(cl):
        dg = float(deg[i])
        for x in c.names:
            cdeg[x] = dg
            for h in e.holders[x]:
                touch[h] += dg
    load = np.zeros(K, dtype=np.float64)

    def charge(x, y):
        best = None
        bt = None
        for w in e.holders[x]:
            if bt is None or touch[w] < bt or (touch[w] == bt and w < best):
                best, bt = w, touch[w]
        for w in e.holders[y]:
            if touch[w] < bt or (touch[w] == bt and w < best):
                best, bt = w, touch[w]
        load[best] += 1.0
    if menu_used in ('FT', 'F'):
        for c in cl:
            if c.key != 0 and len(c.names) >= 2:
                nm = list(c.names)
                for i in range(len(nm)):
                    for j in range(i + 1, len(nm)):
                        charge(nm[i], nm[j])
    if pairs is not None and menu_used in ('FT', 'T'):
        pa, pb = pairs
        for a, b in zip(pa.tolist(), pb.tolist()):
            if a < b:
                for x in cl[a].names:
                    for y in cl[b].names:
                        charge(x, y)
    return load


def state_measures(e, menu, n, pair, dep):
    K = e.K
    cl, has, deg, info, pairs, sizes = hbmeas.partner_classes_full(e, menu, need_degree=pair)
    fb = None
    if menu in FALLBACK and not has.any():
        fb = FALLBACK[menu]
        cl, has, deg, info, pairs, sizes = hbmeas.partner_classes_full(e, fb, need_degree=pair)
    menu_used = fb or menu
    L = len(e.live)
    nv = np.zeros(K, dtype=np.int64)
    Np = 0
    own = 0
    one_own = np.zeros(K, dtype=np.int64)
    NF = 0
    for i, c in enumerate(cl):
        h = bool(has[i])
        sz = len(c.names)
        if c.key != 0 and sz >= 2:
            NF += sz
        for x in c.names:
            hx = e.holders[x]
            if len(hx) == 1:
                own += 1
                one_own[hx[0]] += 1
            if h:
                Np += 1
                nv[e.origin[x]] += 1
    knots_one_own = int(np.count_nonzero(one_own == 1))
    vmax = int(np.argmax(nv))
    out = dict(n=n, K=K, L=L, own=own, closed=info['closed'], classes=info['classes'], NF=NF, Np=Np,
               knots_one_own=knots_one_own, nv_max=int(nv[vmax]), nv_max_knot=vmax,
               nv_max_born=int(nv[1:].max()) if K > 1 else 0,
               C_named=round((n + 1) * float(nv[vmax]) / max(1, Np), 5), false_hits=info['false_hits'], fallback=fb)
    h = np.array(dep[:K], dtype=np.float64)
    hmax = h.max()
    w2 = np.exp2(h - hmax)
    we = np.exp(h - hmax)
    if not pair:
        if menu == 'blind':
            pv = np.zeros(K)
            for x in e.live:
                pv[e.origin[x]] += 1.0
            pv /= max(1, L)
        else:
            pv = nv / max(1, Np)
        out['R2'] = round((n + 1) * float((pv * w2).sum() / w2.sum()), 5)
        out['Re'] = round((n + 1) * float((pv * we).sum() / we.sum()), 5)
    if pair:
        D = np.zeros(K, dtype=np.int64)
        tot = 0
        for i, c in enumerate(cl):
            dg = int(deg[i])
            if dg <= 0:
                continue
            for x in c.names:
                D[e.origin[x]] += dg
                tot += dg
        M = tot // 2
        out['M'] = int(M)
        vm = int(np.argmax(D))
        out['C_pair_randomend'] = round((n + 1) * float(D[vm]) / max(1, tot), 5)
        out['C_pair_knot'] = vm
        pv = D / max(1, tot)
        out['R2'] = round((n + 1) * float((pv * w2).sum() / w2.sum()), 5)
        out['Re'] = round((n + 1) * float((pv * we).sum() / we.sum()), 5)
        out['C_pair_knot_depth'] = int(dep[vm])
        out['deg_max'] = int(deg.max())
        # the same pairs charged to their end of smaller degree (ties split): a different charge rule
        keys = [c_.key for c_ in cl]
        cm = hbmeas.min_degree_charge(menu_used, deg, pairs, sizes, keys)
        Dm = np.zeros(K, dtype=np.float64)
        for i, c_ in enumerate(cl):
            if cm[i] <= 0:
                continue
            for x in c_.names:
                Dm[e.origin[x]] += cm[i]
        out['M_check'] = round(float(Dm.sum()), 2)
        vmm = int(np.argmax(Dm))
        out['C_pair_mindeg'] = round((n + 1) * float(Dm[vmm]) / max(1, M), 5)
        out['C_pair_mindeg_knot'] = vmm
        pvm = Dm / max(1, M)
        out['R2_mindeg'] = round((n + 1) * float((pvm * w2).sum() / w2.sum()), 5)
        # a third rule: charge each pair to the least-touched knot among all holders of its two names, where a knot's
        # touch is the sum of the degrees of the available names it holds (ties: the lowest knot)
        ll = least_loaded(e, cl, deg, pairs, menu_used, K)
        out['C_pair_leastload'] = round((n + 1) * float(ll.max()) / max(1, M), 5)
        out['C_pair_leastload_knot'] = int(np.argmax(ll))
        pvl = ll / max(1, M)
        out['R2_leastload'] = round((n + 1) * float((pvl * w2).sum() / w2.sum()), 5)
        # touching share for the 20 knots with the largest D: pairs with at least one end among the knot's names
        cand = np.argsort(-D)[:20]
        best = 0.0
        best_v = -1
        # names by origin among the candidates
        cs = set(cand.tolist())
        byv = {v: [] for v in cs}
        for x in e.live:
            o = e.origin[x]
            if o in byv:
                byv[o].append(x)
        for v in cs:
            A = byv[v]
            inner = 0
            for i in range(len(A)):
                for j in range(i + 1, len(A)):
                    ka = e.cls_of[A[i]].key
                    kb = e.cls_of[A[j]].key
                    ok = False
                    if menu_used in ('FT', 'F') and ka != 0 and ka == kb:
                        ok = True
                    if menu_used in ('FT', 'T') and ka != 0 and kb != 0 and ka != kb and (ka ^ kb) in e.cls:
                        ok = True
                    inner += ok
            touch = D[v] - inner
            sh = (n + 1) * float(touch) / max(1, M)
            if sh > best:
                best = sh
                best_v = v
        out['C_pair_touch'] = round(best, 5)
        out['C_pair_touch_knot'] = best_v
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('tape')
    ap.add_argument('out')
    ap.add_argument('--arm', default=None)
    ap.add_argument('--maxb', type=int, default=0)
    a = ap.parse_args()
    op = gzip.open if a.tape.endswith('.gz') else open
    d = json.load(op(a.tape, 'rt'))
    arm = a.arm or os.path.basename(a.tape).split('_s')[0]
    menu = MENU[arm]
    pair = d.get('draw') == 'pair'
    cap = d['cap']
    rx, ry, rox = d['rec']['x'], d['rec']['y'], d['rec']['ox']
    N = len(rx) if not a.maxb else min(a.maxb, len(rx))
    pts = set(checkpoints(N))
    t0 = time.time()
    e = Engine(cap)
    dep = [0]
    depy = [0]
    maxdep = 0
    maxdepy = 0
    held = {}            # name -> holder count (mirrors e.holders lengths, for the cheap counters)
    for nm in range(1, 9):
        held[nm] = 1
    spent_in = [0]       # spent names held by each knot
    two = 0              # available names held exactly twice
    full = 1             # knots holding no spent name
    every = dict(n=[], maxdep=[], maxdep_y=[], meandep=[], full=[], two=[])
    sumdep = 0
    cps = []
    law = dict(births_no_full=0, births_one_full=0, births_two_lt2=0, min_full_from_100=None, min_two_from_100=None)
    for k in range(1, N + 1):
        # the state before birth k (after k - 1 births): full knots and names held twice
        if full == 0:
            law['births_no_full'] += 1
        elif full == 1:
            law['births_one_full'] += 1
        if two < 2:
            law['births_two_lt2'] += 1
        if k - 1 >= 100:
            law['min_full_from_100'] = full if law['min_full_from_100'] is None else min(law['min_full_from_100'], full)
            law['min_two_from_100'] = two if law['min_two_from_100'] is None else min(law['min_two_from_100'], two)
        x, y = rx[k - 1], ry[k - 1]
        ox, oy = e.origin[x], e.origin[y]
        if ox != rox[k - 1]:
            raise RuntimeError(f'origin mismatch at birth {k}')
        newly_spent = []
        for v in (x, y):
            h = held[v] + 1
            held[v] = h
            if h - 1 == 2:
                two -= 1
            if h == 2 and h < cap:
                two += 1
            if h == cap:
                newly_spent.append(v)
        old_holders = {v: list(e.holders[v]) for v in newly_spent}
        e.birth(x, y)
        spent_in.append(0)
        full += 1
        for nm in range(e.next_name - 6, e.next_name):
            held[nm] = 1
        for v in newly_spent:
            for hk in old_holders[v] + [k]:
                if spent_in[hk] == 0:
                    full -= 1
                spent_in[hk] += 1
        h = dep[ox] + 1
        dep.append(h)
        sumdep += h
        maxdep = max(maxdep, h)
        hy = depy[oy] + 1
        depy.append(hy)
        maxdepy = max(maxdepy, hy)
        if k % 100 == 0:
            every['n'].append(k)
            every['maxdep'].append(maxdep)
            every['maxdep_y'].append(maxdepy)
            every['meandep'].append(round(sumdep / (k + 1), 4))
            every['full'].append(full)
            every['two'].append(two)
        if k in pts:
            m = state_measures(e, menu, k, pair, dep)
            dist = bfs_seed(e.adj)
            m['ecc_seed'] = max(dist)
            m['mean_to_seed'] = round(sum(dist) / (len(dist) - 1), 4)
            m['maxdep'] = maxdep
            m['maxdep_y'] = maxdepy
            m['meandep'] = round(sumdep / (k + 1), 4)
            m['full'] = full
            m['two'] = two
            m['max_knot_degree'] = max(len(s) for s in e.adj)
            m['sec'] = round(time.time() - t0, 1)
            cps.append(m)
            print(arm, d.get('seed'), k, m['Np'], round(m['Np'] / k, 3), m['C_named'], m.get('C_pair_randomend'),
                  m.get('C_pair_mindeg'), m.get('C_pair_leastload'), m['R2'], m['maxdep'], m['ecc_seed'], m['sec'], flush=True)
    # consistency with THREE-FLIP's stored columns (names with a partner, summed over age deciles)
    colcheck = {}
    for s in ('400', '1600', '6400'):
        mm = d.get('measures', {}).get(s, {})
        if 'columns' in mm:
            stored = sum(r[2] for r in mm['columns'])
            mine = next((c['Np'] for c in cps if c['n'] == int(s)), None)
            colcheck[s] = dict(stored=stored, replay=mine)
    out = dict(tape=os.path.basename(a.tape), arm=arm, menu=menu, cap=cap, draw=d.get('draw'), seed=d.get('seed'),
               births=N, checkpoints=cps, every=every, colcheck=colcheck, law_states=law, seconds=round(time.time() - t0, 1))
    tmp = a.out + '.tmp'
    json.dump(out, open(tmp, 'w'))
    os.replace(tmp, a.out)


if __name__ == '__main__':
    main()
