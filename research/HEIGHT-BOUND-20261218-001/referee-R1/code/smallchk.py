"""Referee R1: small-size checks of Propositions N (i)-(iv), the advisor's history and Lemma H's form.

usage: python -B smallchk.py OUT.json
Everything uses the referee's engine (reng.py) or direct brute force; nothing from the study's bench/.
"""
import sys, os, json, math, random, itertools, time
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reng import Eng  # noqa: E402

OUT = {}


def clone(e):
    import copy
    return copy.deepcopy(e)


# ---------------------------------------------------------------- (i) the flip menu F on its own histories
def f_state_ok(e):
    """N_p = L, every class nonzero, every class's names have one holder set, every legal pair shares a holder."""
    L = len(e.live)
    Np = sum(len(s) for k, s in e.cls.items() if k != 0 and len(s) >= 2)
    same = all(len({tuple(e.holders[x]) for x in s}) == 1 for s in e.cls.values())
    return Np == L, same, (0 not in e.cls)


def exhaust_F(cap, depth):
    stats = dict(states=0, bad_Np=0, bad_same=0, zero=0)
    front = [Eng(cap)]
    for d in range(depth):
        nxt = []
        for e in front:
            for k, s in list(e.cls.items()):
                if k == 0 or len(s) < 2:
                    continue
                x, y = sorted(s)[:2]
                f = clone(e)
                f.birth(x, y)
                nxt.append(f)
        front = nxt
        for e in front:
            a, b, c = f_state_ok(e)
            stats['states'] += 1
            stats['bad_Np'] += (not a)
            stats['bad_same'] += (not b)
            stats['zero'] += (not c)
        stats[f'states_at_{d + 1}'] = len(front)
    return stats


def random_F(cap, births, mode, seed):
    rng = random.Random(seed)
    e = Eng(cap)
    bad = 0
    for n in range(births):
        cl = [(k, s) for k, s in e.cls.items() if k != 0 and len(s) >= 2]
        if mode == 'newest':      # two names of the newest knot that has a legal pair
            best = max(cl, key=lambda t: max(e.origin[z] for z in t[1]))
            x, y = sorted(best[1], key=lambda z: -e.origin[z])[:2]
        elif mode == 'oldest':
            best = min(cl, key=lambda t: min(e.origin[z] for z in t[1]))
            x, y = sorted(best[1])[:2]
        elif mode == 'pair':
            w = [len(s) * (len(s) - 1) for k, s in cl]
            k, s = rng.choices(cl, weights=w)[0]
            x, y = rng.sample(sorted(s), 2)
        else:                       # named: a uniform name with a partner, then a uniform partner
            while True:
                x = rng.choice(e.live)
                s = e.cls[e.key[x]]
                if e.key[x] != 0 and len(s) >= 2:
                    break
                bad += 1
            y = rng.choice(sorted(s - {x}))
        e.birth(x, y)
        a, b, c = f_state_ok(e)
        bad += (not a) or (not b) or (not c)
    return bad


# ---------------------------------------------------------------- (ii) F or T: N_p >= 3n + 7 - Z
def np_FT(e, menu='FT'):
    keys = list(e.cls.keys())
    ks = set(keys)
    nz = [k for k in keys if k != 0]
    act = {}
    for a in nz:
        act[a] = any((b != a and (a ^ b) in ks) for b in nz)
    Np = 0
    for k in nz:
        s = e.cls[k]
        if menu == 'FT':
            if len(s) >= 2 or act[k]:
                Np += len(s)
        else:
            if act[k]:
                Np += len(s)
    Tempty = not any(act.values())
    if menu == 'TF' and Tempty:
        Np = sum(len(e.cls[k]) for k in nz if len(e.cls[k]) >= 2)
    return Np, Tempty


def random_FT(births, mode, seed, menu='FT'):
    rng = random.Random(seed)
    e = Eng(3)
    worst = None
    viol = 0
    for n in range(1, births + 1):
        live = e.live
        cand = []
        tries = 0
        # draw a legal pair by rejection, with an adversarial preference when mode == 'close'
        while True:
            tries += 1
            x, y = rng.sample(live, 2)
            f = e.F_ok(x, y)
            t = e.T_ok(x, y)
            if menu == 'TF':
                ok = t or (f and np_FT(e, 'TF')[1])
            else:
                ok = f or t
            if ok:
                if mode == 'close':
                    # prefer births spending both names (they merge or close classes)
                    sc = (len(e.holders[x]) == 2) + (len(e.holders[y]) == 2)
                    cand.append((sc, x, y))
                    if sc == 2 or len(cand) >= 30:
                        cand.sort(reverse=True)
                        _, x, y = cand[0]
                        break
                else:
                    break
            if tries > 200000:
                return dict(stuck=n)
        e.birth(x, y)
        Np, _ = np_FT(e, menu)
        Z = len(e.cls.get(0, ()))
        lb = 3 * n + 7 - Z
        own = sum(1 for z in e.live if len(e.holders[z]) == 1)
        if menu == 'FT' and (Np < lb or own < 4 * n + 8):
            viol += 1
        r = Np / (n + 1)
        worst = r if worst is None else min(worst, r)
    Np, _ = np_FT(e, menu)
    return dict(viol=viol, worst_Np_over_n=worst, end_Np=Np, end_n=births, end_closed=len(e.cls.get(0, ())),
                end_L=len(e.live))


# ---------------------------------------------------------------- the advisor's history, rebuilt from its description
def advisor_history(R):
    e = Eng(3)
    log = []

    def legal(x, y):
        f = e.F_ok(x, y)
        t = e.T_ok(x, y)
        Np, Tempty = np_FT(e, 'FT')
        ok_ft = f or t
        ok_tf = t if not Tempty else f
        assert ok_ft and ok_tf, (e.K, x, y, f, t, Tempty)
        log.append('F' if f else 'T')

    def one_holder(key, avoid=()):
        for z in sorted(e.cls[key]):
            if len(e.holders[z]) == 1 and z not in avoid:
                return z
        return None

    legal(1, 2)
    e.birth(1, 2)
    m = 1
    i = 0
    while i < R or e.key[m] == e.key[2]:
        km = e.key[m]
        nzk = [k for k in e.cls if k != 0]
        assert len(nzk) == 3
        best, y = -1, None
        for o in nzk:
            if o != km and (km ^ o) in e.cls:
                c1 = sum(1 for z in e.cls[o] if len(e.holders[z]) == 1)
                if c1 > best:
                    best, y = c1, one_holder(o)
        legal(m, y)
        e.birth(m, y)
        m = y
        i += 1
    legal(2, m)
    e.birth(2, m)
    X = max((k for k in e.cls if k != 0), key=lambda k: len(e.cls[k]))
    u1 = one_holder(X)
    u2 = one_holder(X, (u1,))
    legal(u1, u2)
    e.birth(u1, u2)
    w = one_holder(X, (u1, u2))
    legal(u1, w)
    e.birth(u1, w)
    legal(u2, w)
    e.birth(u2, w)
    n = e.K - 1
    Np, Tempty = np_FT(e, 'FT')
    holders_of_partnered = sorted({e.holders[z][0] for k, s in e.cls.items() if k != 0 for z in s})
    return dict(R=R, n=n, L=len(e.live), closed=len(e.cls.get(0, ())), five_n_minus_10=5 * n - 10, Np=Np,
                T_empty=Tempty, c=len(e.gw) - e.nmerge, F_births=log.count('F'), T_births=log.count('T'),
                knots_holding_partnered=len(holders_of_partnered))


# ---------------------------------------------------------------- (iii) odd rule, L1, by linear algebra
def odd_menu_Np(e):
    """Exact L1 under O: allowed words = affine image; codim and the direction space, then the coset logic."""
    K = e.K
    live = list(e.live)
    idx = {x: i for i, x in enumerate(live)}
    spent = [z for z in e.holders if z not in e.key]
    sidx = {z: i for i, z in enumerate(spent)}
    # rows: knots; columns: spent then available then constant.  Eliminate spent columns.
    rows = []
    knots = [[] for _ in range(K)]
    for z, hs in e.holders.items():
        for h in hs:
            knots[h].append(z)
    S = len(spent)
    for v in range(K):
        r = 0
        for z in knots[v]:
            if z in sidx:
                r |= 1 << sidx[z]
            else:
                r |= 1 << (S + idx[z])
        r |= 1 << (S + len(live))   # constant 1
        rows.append(r)
    # gaussian elimination on spent columns
    piv = []
    rem = []
    for r in rows:
        for p, pr in piv:
            if r >> p & 1:
                r ^= pr
        low = r & ((1 << S) - 1)
        if low:
            p = (low & -low).bit_length() - 1
            # reduce existing pivots
            piv = [(q, (qr ^ r) if (qr >> p & 1) else qr) for q, qr in piv]
            piv.append((p, r))
        else:
            rem.append(r >> S)
    # rem: constraints on available letters (bits 0..L-1) with constant bit L; reduce to independent ones
    cons = []
    for r in rem:
        for p, pr in cons:
            if r >> p & 1:
                r ^= pr
        lowmask = r & ((1 << len(live)) - 1)
        if lowmask:
            p = (lowmask & -lowmask).bit_length() - 1
            cons = [(q, (qr ^ r) if (qr >> p & 1) else qr) for q, qr in cons]
            cons.append((p, r))
        elif r:   # 0 = 1: no word allowed
            return dict(codim='empty', Np=len(live), L=len(live))
    codim = len(cons)
    L = len(live)
    if codim == 0:
        return dict(codim=0, Np=0, L=L)
    if codim >= 2:
        return dict(codim=codim, Np=L, L=L)
    # one constraint: x, y meet iff the constraint has equal coefficients at x and y
    r = cons[0][1]
    ones = sum((r >> i) & 1 for i in range(L))
    zeros = L - ones
    Np = (ones if ones >= 2 else 0) + (zeros if zeros >= 2 else 0)
    return dict(codim=1, Np=Np, L=L)


def random_hist(cap, births, seed, menu='blind'):
    rng = random.Random(seed)
    e = Eng(cap)
    for n in range(births):
        while True:
            x, y = rng.sample(e.live, 2)
            if menu == 'blind' or e.F_ok(x, y) or e.T_ok(x, y):
                break
        e.birth(x, y)
        yield e


# ---------------------------------------------------------------- (iv) W0 by brute force on small states
W0 = {0, 1, 3, 5, 7, 8}


def brute_table(e, rule):
    live = sorted(e.live)
    L = len(live)
    idx = {x: i for i, x in enumerate(live)}
    spent = sorted(z for z in e.holders if z not in e.key)
    sidx = {z: i for i, z in enumerate(spent)}
    K = e.K
    U = np.arange(1 << L, dtype=np.uint32)
    bits = [((U >> i) & 1).astype(np.uint8) for i in range(L)]
    knots = [[] for _ in range(K)]
    for z, hs in e.holders.items():
        for h in hs:
            knots[h].append(z)
    allowed = np.zeros(1 << L, dtype=bool)
    ok_counts = np.array([c in rule for c in range(9)])
    for sv in range(1 << len(spent)):
        good = np.ones(1 << L, dtype=bool)
        for v in range(K):
            cnt = np.zeros(1 << L, dtype=np.uint8)
            sc = 0
            for z in knots[v]:
                if z in sidx:
                    sc += (sv >> sidx[z]) & 1
                else:
                    cnt += bits[idx[z]]
            good &= ok_counts[cnt + sc]
        allowed |= good
    return live, allowed


def brute_Np(e, rule):
    live, allowed = brute_table(e, rule)
    L = len(live)
    miss = ~allowed
    U = np.arange(1 << L, dtype=np.uint32)
    has = np.zeros(L, dtype=bool)
    for i in range(L):
        for j in range(i + 1, L):
            m = (1 << i) | (1 << j)
            if np.any(miss & miss[U ^ m]):
                has[i] = has[j] = True
    full = sum(1 for v in range(e.K) if all(z in e.key for z in [z for z, hs in e.holders.items() if v in hs]))
    return int(has.sum()), L, full


def w0_states(max_births):
    """All states through max_births births, one per legal pair of holder classes of the lowest names (no menu)."""
    out = []
    front = [Eng(3)]
    for d in range(max_births):
        nxt = []
        for e in front:
            byh = {}
            for x in sorted(e.live):
                byh.setdefault(tuple(e.holders[x]), []).append(x)
            gs = sorted(byh.items())
            for a in range(len(gs)):
                for b in range(a, len(gs)):
                    if a == b:
                        if len(gs[a][1]) < 2:
                            continue
                        x, y = gs[a][1][:2]
                    else:
                        x, y = gs[a][1][0], gs[b][1][0]
                    f = clone(e)
                    f.birth(x, y)
                    nxt.append(f)
        front = nxt
        out.extend(front)
    return out


# ---------------------------------------------------------------- Lemma H on known trees
def lemmaH_sim(C, n, seed, theta=math.e):
    rng = random.Random(seed)
    h = [0]
    S = 1.0
    logZ = 0.0
    lognorm = 0.0
    hstar = 0
    for j in range(n):
        m = max(1, int(round((j + 1) / C)))
        lo = j + 1 - m
        # p_j(v) = 1/m for v in [lo, j]
        v = rng.randrange(lo, j + 1)
        hv = h[v] + 1
        h.append(hv)
        S += theta ** hv
        hstar = max(hstar, hv)
    return hstar


def main():
    out = sys.argv[1]
    t0 = time.time()
    OUT['exhaust_F_cap3'] = exhaust_F(3, 6)
    OUT['exhaust_F_cap4'] = exhaust_F(4, 6)
    print('F exhaust', OUT['exhaust_F_cap3'], OUT['exhaust_F_cap4'], round(time.time() - t0, 1), flush=True)
    rf = {}
    for cap in (3, 4, 5):
        for mode in ('named', 'pair', 'newest', 'oldest'):
            rf[f'{cap}_{mode}'] = sum(random_F(cap, 600, mode, s) for s in range(3))
    OUT['random_F_bad_states'] = rf
    print('F random', rf, round(time.time() - t0, 1), flush=True)
    rft = {}
    for mode in ('named', 'close'):
        for s in range(3):
            rft[f'FT_{mode}_{s}'] = random_FT(400, mode, s, 'FT')
            rft[f'TF_{mode}_{s}'] = random_FT(400, mode, 100 + s, 'TF')
    OUT['random_FT'] = rft
    print('FT random', rft, round(time.time() - t0, 1), flush=True)
    OUT['advisor_history'] = [advisor_history(R) for R in (3, 20, 200, 1000)]
    print('advisor', OUT['advisor_history'], round(time.time() - t0, 1), flush=True)
    # (iii) odd rule L1
    res = dict(states=0, fail=0, min_codim=None, c_mismatch=0)
    for cap in (2, 3, 4):
        for seed in range(6):
            for menu in ('blind', 'FT') if cap >= 3 else ('blind',):
                for n, e in enumerate(random_hist(cap, 60, seed, menu), 1):
                    r = odd_menu_Np(e)
                    res['states'] += 1
                    if r['codim'] == 'empty' or r['Np'] < r['L'] - 2:
                        res['fail'] += 1
                    cd = r['codim'] if isinstance(r['codim'], int) else -1
                    res['min_codim'] = cd if res['min_codim'] is None else min(res['min_codim'], cd)
                    if cap >= 3 and cd != len(e.gw) - e.nmerge:
                        res['c_mismatch'] += 1
    OUT['odd_L1'] = res
    print('odd L1', res, round(time.time() - t0, 1), flush=True)
    # (iv) W0 brute force through 2 births (all states), and the 3-birth states with L <= 22
    sts = w0_states(2)
    rr = dict(states=0, with_full_L10=0, fail=0, details=[])
    for e in sts:
        Np, L, full = brute_Np(e, W0)
        rr['states'] += 1
        if full >= 1 and L >= 10:
            rr['with_full_L10'] += 1
            if Np != L:
                rr['fail'] += 1
        rr['details'].append((e.K - 1, L, full, Np))
    OUT['W0_brute_2births'] = rr
    print('W0 brute', {k: v for k, v in rr.items() if k != 'details'}, round(time.time() - t0, 1), flush=True)
    # Lemma H: heights against e C ln n and 2 C ln n
    lh = {}
    for C in (1, 2, 4, 8):
        hs = [lemmaH_sim(C, 20000, s) for s in range(4)]
        lh[str(C)] = dict(hstar=hs, eCln=C * math.e * math.log(20000), twoCln=2 * C * math.log(20000))
    OUT['lemmaH_window'] = lh
    print('lemma H', lh, round(time.time() - t0, 1), flush=True)
    json.dump(OUT, open(out, 'w'), indent=1)


if __name__ == '__main__':
    main()
