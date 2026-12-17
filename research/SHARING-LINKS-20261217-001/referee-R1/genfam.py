"""BEYOND-EIGHT's family beyond the law: random connected systems of O and E rules of even arities 4..12.
H computed by brute force (all assignments of all names, projected), with no use of BEYOND-EIGHT.  Then:
(1) BEYOND-EIGHT's local tables vs H; (2) the referee's glued Pfaffian matrix vs H (every word);
(3) the exchange property of H checked directly (every pair of missing words, tree-free)."""
import sys, json, random, time
import numpy as np
from rlib import Net, coupled, schur_all, pf_all_vec, P1


def gen(rng, maxT=22, maxE=12):
    while True:
        R = rng.randint(2, 5)
        ar = [rng.choice([4, 4, 6, 6, 8, 10, 12]) for _ in range(R)]
        ty = [rng.choice('OOE') for _ in range(R)]
        links = []
        deg = [0] * R
        order = list(range(R)); rng.shuffle(order)
        ok = True
        for i in range(1, R):
            a, b = order[i], order[rng.randrange(i)]
            links.append((a, b)); deg[a] += 1; deg[b] += 1
        for _ in range(rng.randint(0, 2 * R)):
            a, b = rng.sample(range(R), 2)
            links.append((a, b)); deg[a] += 1; deg[b] += 1
        if any(deg[v] > ar[v] for v in range(R)):
            continue
        E = sum(ar[v] - deg[v] for v in range(R))
        T = E + len(links)
        if T > maxT or E > maxE or E < 2:
            continue
        return R, ar, ty, links


def brute(R, ar, ty, links):
    exp_count = [ar[v] - sum(1 for l in links if v in l) for v in range(R)]
    # variables: exposed names first (index 0..E-1), then one per link
    names_of = [[] for _ in range(R)]
    ext = []
    k = 0
    exposed = [[] for _ in range(R)]
    for v in range(R):
        for _ in range(exp_count[v]):
            names_of[v].append(k); exposed[v].append('e%d' % k); ext.append(k); k += 1
    E = k
    for (a, b) in links:
        names_of[a].append(k); names_of[b].append(k); k += 1
    T = k
    W = np.arange(1 << T, dtype=np.int64)
    ok = np.ones(1 << T, dtype=bool)
    for v in range(R):
        m = sum(1 << j for j in names_of[v])
        wt = np.bitwise_count((W & m).astype(np.uint64)).astype(np.int64)
        if ty[v] == 'O':
            ok &= (wt % 2 == 1) | (wt == 0) | (wt == ar[v])
        else:
            ok &= (wt % 2 == 0)
    allowed = np.zeros(1 << E, dtype=bool)
    allowed[(W[ok] & ((1 << E) - 1))] = True
    H = ~allowed
    net = Net(R, ty, [(a, b, 'l%d' % i) for i, (a, b) in enumerate(links)], exposed)
    return net, H, E


def exchange_violations(H, E):
    Hs = np.nonzero(H)[0].astype(np.int64)
    viol = 0
    for X in Hs:
        N = np.zeros(E, dtype=np.int64)
        for i in range(E):
            for j in range(E):
                if j != i and H[X ^ (1 << i) ^ (1 << j)]:
                    N[i] |= 1 << j
        D = Hs ^ X
        for i in range(E):
            viol += int((((D >> i) & 1).astype(bool) & ((D & N[i]) == 0)).sum())
    return viol


if __name__ == '__main__':
    seed = int(sys.argv[1]); count = int(sys.argv[2])
    rng = random.Random(seed)
    tally = dict(systems=0, empty=0, tables_equal=0, pf_equal=0, exch_checked=0, exch_ok=0, maxplaces=0, with_E=0)
    t0 = time.time()
    while tally['systems'] < count:
        R, ar, ty, links = gen(rng)
        net, H, E = brute(R, ar, ty, links)
        if not H.any():
            tally['empty'] += 1
            continue
        tally['systems'] += 1
        tally['with_E'] += ('E' in ty)
        ext = net.ext
        # (1) tables
        tb = np.array([net.table({x: (w >> int(x[1:])) & 1 for x in ext}) for w in range(1 << E)])
        teq = bool((tb == H).all())
        tally['tables_equal'] += teq
        # (2) Pfaffian
        w0i = int(np.nonzero(H)[0][rng.randrange(int(H.sum()))])
        word0 = {x: (w0i >> int(x[1:])) & 1 for x in ext}
        M, extp, internal = coupled(net, word0, rng, P1)
        C = schur_all(M, extp, internal, P1)
        order = [ext.index('e%d' % k) for k in range(E)]
        C = C[np.ix_(order, order)]
        pf = pf_all_vec(C, E, P1)
        sup = np.zeros(1 << E, dtype=bool); sup[np.nonzero(pf)[0] ^ w0i] = True
        peq = bool((sup == H).all())
        tally['pf_equal'] += peq
        places = max([len(net.exposed[v]) + len(net.inc_rule[v]) for v in range(R)])
        tally['maxplaces'] = max(tally['maxplaces'], places)
        if not (teq and peq):
            print('MISMATCH', json.dumps(dict(R=R, ar=ar, ty=ty, links=links, teq=teq, peq=peq)), flush=True)
        # (3) exchange, tree-free (small E only)
        if E <= 10:
            tally['exch_checked'] += 1
            tally['exch_ok'] += (exchange_violations(H, E) == 0)
    tally['seconds'] = round(time.time() - t0, 1)
    print(json.dumps(tally), flush=True)
