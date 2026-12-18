"""HEIGHT-BOUND-20261218-001: the law's own samples (W_0, L1, cap three, the named draw) extended past 100 births.

THIRD-KNOT-20261218-001 grew 16 samples of the law's menu to 100 births (bench/out/growB/cap3_menu_s*.jsonl, its
grow2.py: the menu certified complete by its Lemma A, two full knots, or Lemma B, two independent checks on rich knots,
and the exact menu otherwise).  At a certified state the menu is complete, so the named draw is a uniform name and a
uniform other name (the paper's Corollary 5.5).  This script replays the 100 stored births and continues each sample
with that draw for as long as every state is certified, to MAXBIRTHS; at the first uncertified state the sample stops
('not run' beyond).  Lemma B is computed only at states with fewer than two full knots.
usage: python -B law_extend.py STORED.jsonl SEED MAXBIRTHS OUT.json
"""
import sys, json, random
from collections import deque


def rank_sparse(vectors):
    piv = {}
    r = 0
    for v in vectors:
        while v:
            p = v.bit_length() - 1
            w = piv.get(p)
            if w is None:
                piv[p] = v
                r += 1
                break
            v ^= w
    return r


def main():
    src, seed, maxb, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    stored = [json.loads(l) for l in open(src) if l.strip()]
    pairs = [r['pair'] for r in stored if 'pair' in r and 'birth' in r]
    cap = 3
    holders = {n: [0] for n in range(1, 9)}
    origin = {n: 0 for n in range(1, 9)}
    knot_names = [list(range(1, 9))]
    live = list(range(1, 9))
    pos = {n: i for i, n in enumerate(live)}
    adj = [set()]
    spent_in = [0]
    full = 1
    dep = [0]
    hmax = 0
    rng = random.Random(1_000_003 * seed + 17)
    sizes = sorted({m * 2 ** j for j in range(12) for m in (100, 150) if m * 2 ** j <= maxb} | {maxb})
    res = []
    lemmaB_states = 0
    lt2_states = []
    stop = None

    def remove_live(v):
        i = pos.pop(v)
        last = live.pop()
        if last != v:
            live[i] = last
            pos[last] = i

    def rich_check_dim():
        own = {}
        for nm in live:
            h = holders[nm]
            if len(h) == 1:
                own[h[0]] = own.get(h[0], 0) + 1
        R = [v for v, o in own.items() if o >= 5]
        idx = {v: i for i, v in enumerate(R)}
        vecs = []
        for nm, h in holders.items():
            if len(h) >= cap:
                m = 0
                for v in h:
                    i = idx.get(v)
                    if i is not None:
                        m ^= 1 << i
                if m:
                    vecs.append(m)
        return len(R) - rank_sparse(vecs)

    for k in range(1, maxb + 1):
        # certification of the state before birth k
        if full < 2 and k > 1:
            lt2_states.append(k - 1)
            if k > len(pairs):
                if rich_check_dim() >= 2:
                    lemmaB_states += 1
                else:
                    stop = f'state after {k - 1} births not certified: not run beyond'
                    break
        if k <= len(pairs):
            x, y = pairs[k - 1]
        else:
            x = live[rng.randrange(len(live))]
            y = x
            while y == x:
                y = live[rng.randrange(len(live))]
        ox = origin[x]
        newly = []
        adj.append(set())
        for v in (x, y):
            for h in holders[v]:
                adj[k].add(h)
                adj[h].add(k)
            holders[v].append(k)
            if len(holders[v]) >= cap:
                newly.append(v)
        for v in newly:
            remove_live(v)
        fresh = list(range(9 + 6 * (k - 1), 9 + 6 * k))
        for f in fresh:
            holders[f] = [k]
            origin[f] = k
            pos[f] = len(live)
            live.append(f)
        knot_names.append([x, y] + fresh)
        spent_in.append(0)
        full += 1
        for v in newly:
            for h in holders[v]:
                if spent_in[h] == 0:
                    full -= 1
                spent_in[h] += 1
        dep.append(dep[ox] + 1)
        hmax = max(hmax, dep[-1])
        if k in sizes:
            K = k + 1
            dist = [-1] * K
            dist[0] = 0
            dq = deque([0])
            while dq:
                u = dq.popleft()
                for w in adj[u]:
                    if dist[w] < 0:
                        dist[w] = dist[u] + 1
                        dq.append(w)
            cnt = {}
            for nm in live:
                cnt[origin[nm]] = cnt.get(origin[nm], 0) + 1
            C = (k + 1) * max(cnt.values()) / len(live)
            res.append(dict(n=k, L=len(live), full=full, C=round(C, 5), maxdep=hmax, ecc_seed=max(dist)))
    json.dump(dict(source=src.split('/')[-1], seed=seed, births=len(dep) - 1, stored_births=len(pairs), stop=stop,
                   states_with_fewer_than_two_full=lt2_states[:50], n_states_lt2=len(lt2_states),
                   lemmaB_states_beyond_stored=lemmaB_states, sizes=res), open(out, 'w'))
    print(src.split('/')[-1], len(dep) - 1, stop, len(lt2_states), lt2_states[:10], res[-1])


if __name__ == '__main__':
    main()
