"""Referee R1: the law's own samples (W0, L1, cap three, named draw) continued with the referee's own random calls.

THIRD-KNOT's 16 samples (bench/out/growB/cap3_menu_s*.jsonl) give the first 100 births.  At a state with two full
knots the menu is complete (Lemma 5.2), so the named draw is a uniform name and then a uniform other name; the
continuation uses that draw with the referee's own random stream and stops at the first state with fewer than two full
knots (none expected).  Records: full knots before every birth, states with < 2 full knots, the frozen charge
constant C_n = (n+1) max_v |A(v)| / L at checkpoints, h*, holder steps from the seed.

usage: python -B law_ext.py OUT.json MAXB
"""
import sys, json, random, glob, re
from collections import deque

SRC = '/home/jscul/p-vs-np-contact-first/research/THIRD-KNOT-20261218-001/bench/out/growB'


def run(path, seed, maxb):
    recs = [json.loads(l) for l in open(path) if l.strip()]
    pairs = [r['pair'] for r in recs if 'pair' in r and 'birth' in r]
    stored_full = [r.get('full_knots') for r in recs if 'birth' in r]
    cap = 3
    holders = {n: [0] for n in range(1, 9)}
    origin = {n: 0 for n in range(1, 9)}
    live = list(range(1, 9))
    pos = {n: i for i, n in enumerate(live)}
    spent_in = [0]
    full = 1
    adj = [set()]
    h = [0]
    nxt = 9
    rng = random.Random(7919 * seed + 3)
    lt2 = []
    full_mismatch = 0
    cps = {}
    pts = {100, 400, 1600, 6400, 25600}
    for k in range(1, maxb + 1):
        if k <= len(pairs):
            x, y = pairs[k - 1]
            if stored_full[k - 1] is not None and stored_full[k - 1] != full:
                full_mismatch += 1
        else:
            if full < 2:
                return dict(stop=k, lt2=lt2)
            i = rng.randrange(len(live))
            j = rng.randrange(len(live) - 1)
            if j >= i:
                j += 1
            x, y = live[i], live[j]
        if full < 2:
            lt2.append(k)        # state before birth k
        assert x in pos and y in pos and x != y
        adj.append(set())
        for v in (x, y):
            for w in holders[v]:
                adj[k].add(w)
                adj[w].add(k)
            holders[v].append(k)
        spent_in.append(0)
        full += 1
        for v in (x, y):
            if len(holders[v]) == cap:
                for w in holders[v]:
                    if spent_in[w] == 0:
                        full -= 1
                    spent_in[w] += 1
                ii = pos.pop(v)
                last = live.pop()
                if last != v:
                    live[ii] = last
                    pos[last] = ii
        h.append(h[origin[x]] + 1)
        for nm in range(nxt, nxt + 6):
            holders[nm] = [k]
            origin[nm] = k
            pos[nm] = len(live)
            live.append(nm)
        nxt += 6
        if k in pts:
            A = {}
            for nm in live:
                A[origin[nm]] = A.get(origin[nm], 0) + 1
            C = (k + 1) * max(A.values()) / len(live)
            d = [-1] * (k + 1)
            d[0] = 0
            q = deque([0])
            while q:
                u = q.popleft()
                for w in adj[u]:
                    if d[w] < 0:
                        d[w] = d[u] + 1
                        q.append(w)
            cps[k] = dict(L=len(live), full=full, C=round(C, 4), hstar=max(h), ecc=max(d))
    return dict(stop=None, lt2=lt2, full_mismatch=full_mismatch, cps=cps)


def main():
    out, maxb = sys.argv[1], int(sys.argv[2])
    res = {}
    for p in sorted(glob.glob(SRC + '/cap3_menu_s*.jsonl')):
        s = int(re.search(r'_s(\d+)\.jsonl', p).group(1))
        res[s] = run(p, s, maxb)
        r = res[s]
        print(s, r['stop'], r['lt2'], r.get('full_mismatch'), r.get('cps', {}).get(maxb), flush=True)
    json.dump(res, open(out, 'w'))


if __name__ == '__main__':
    main()
