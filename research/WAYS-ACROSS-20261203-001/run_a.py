"""run_a.py: Part A, Hinton's count on the grown rosters.  WAYS-ACROSS-20261203-001 (README.md, P1-P7).

For each start, law and round read: grow with the reach study's engine (unchanged), check P1 on every knot (holder
steps from the set of start knots against the round it was born), take every part of the round's roster, and in the
largest part read the count at exactly k steps from three sources (each extra member, each pure sum, the most
balanced member = the graph centre of the part, ties to the least name) under witnessed steps, and from each extra
member under holder steps in the history.  Near count N(e), far count F(e) (within e of the source's greatest steps)
and the widest window of e + 1 distances.  Writes a.json.gz."""
import sys, json, gzip, time, collections
from math import comb
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ways as W

ROW1 = [19, 164, 172, 214, 1350, 2086, 2216, 2772, 3075]
ROW2 = [177, 218, 3195, 3288]
ROW3 = [178, 179, 219, 1382, 2218, 2231, 2694, 3077]
ROW4 = [1964, 2236]
LAWS = ('L0', 'L9', 'L11', 'L6', 'L1')


def near_far(p):
    D = len(p) - 1
    return [[e, sum(p[:e + 1]), sum(p[max(0, D - e):]), max(sum(p[i:i + e + 1]) for i in range(len(p) - e))]
            for e in range(D + 1)]


def P2(m, s, e):
    return 1 + comb(e + m - 2, m - 1), comb(s + m - 1, m - 1) - comb(s - e + m - 1, m - 1) + m - 1


def parts_with_adj(G, t):
    S = G.S; members = G.members[t]; upto = G.n_knots[t]
    ms = W.kwr.met_sets(S, members, upto)
    adj = {u: set() for u in members}
    for w, M in ms.items():
        for a in M:
            adj[a] |= M - {a}
    parts = W.kwr.parts_of(S, members, upto, ms)
    return [{u: adj[u] & set(P) for u in P} for P in parts], upto


def centre(adj):
    best = None
    for u in sorted(adj):
        ecc = max(W.bfs(adj, u).values())
        if best is None or ecc < best[0]:
            best = (ecc, u)
    return best[1]


def p1_check(G, t, n0, hadj):
    dist = {u: 0 for u in range(n0)}; q = collections.deque(range(n0))
    upto = G.n_knots[t]
    while q:
        u = q.popleft()
        for v in hadj[u]:
            if v < upto and v not in dist:
                dist[v] = dist[u] + 1; q.append(v)
    bad = 0; first = None
    for r in range(1, t + 1):
        for u in range(G.n_knots[r - 1], G.n_knots[r]):
            if dist.get(u) != r:
                bad += 1
                if first is None:
                    first = {'knot': u, 'born': r, 'holder steps': dist.get(u)}
    return {'knots': upto, 'knots whose holder steps differ from their round': bad, 'first': first}


def read(G, t, n0, m):
    parts, upto = parts_with_adj(G, t)
    hadj = W.holder_adj(G, upto)
    rec = {'round': t, 'p1': p1_check(G, t, n0, hadj), 'parts': len(parts),
           'part sizes': sorted((len(P) for P in parts), reverse=True)[:6]}
    big = max(parts, key=len)
    poles = W.poles_of(big)
    rec['members in the largest part'] = len(big); rec['extra members'] = len(poles)
    src = {}
    for p in poles:
        src[f'extra {p}'] = ('witnessed', W.bfs(big, p))
        full = W.bfs({u: hadj[u] for u in range(upto)}, p)
        src[f'extra {p}, holder steps'] = ('holder', {u: full[u] for u in big})
        (q0,) = big[p]
        src[f'pure sum {q0}'] = ('witnessed', W.bfs(big, q0))
    if len(big) <= 4000:
        c = centre(big); src[f'balanced {c}'] = ('witnessed', W.bfs(big, c))
    out = {}
    for nm, (kind, dd) in src.items():
        pr = W.profile(dd)
        out[nm] = {'profile': pr, 'near, far, widest by e': near_far(pr)}
    # P5: holder against witnessed, pairs (w, h) from each extra
    p5 = collections.Counter()
    for p in poles:
        dw = src[f'extra {p}'][1]; dh = src[f'extra {p}, holder steps'][1]
        for u in big:
            p5[(dw[u], dh[u] - 2 * dw[u])] += 1
    rec['P5 holder minus twice witnessed, by witnessed steps'] = {f'{w}:{d}': n for (w, d), n in sorted(p5.items())}
    rec['sources'] = out
    if m is not None and poles:
        s = t - 1
        ok = all(out[f'extra {p}']['near, far, widest by e'][e][1:3] == list(P2(m, s, e)) for p in poles for e in range(1, s + 2))
        rec['P2 every extra member, every e'] = ok
    # P6: every part of 2r + 1 counts, from its members with one member within a step
    p6 = []
    for P in parts:
        ends = W.poles_of(P)
        for p in ends[:2]:
            nf = near_far(W.profile(W.bfs(P, p)))
            p6.append(all(n == f == e + 1 for e, n, f, _ in nf))
    rec['P6 parts read from an end: near = far = e + 1'] = [sum(p6), len(p6)]
    return rec


def main():
    plan = []
    for law in LAWS:
        plan += [(f'census:{i}', law, (10, 20, 40, 66), 3, 'row 1') for i in ROW1]
        plan += [(f'census:{i}', law, (8, 14, 20, 26), 4, 'row 2') for i in ROW2]
        plan += [(f'census:{i}', law, (10, 20), None, 'row 3') for i in ROW3]
        plan += [(f'census:{i}', law, (10, 20), None, 'row 4') for i in ROW4]
        plan.append(('touching-5', law, (6, 9, 12), 5, 'five mutually sharing'))
    out = []
    for key, law, rounds, m, row in plan:
        t0 = time.time()
        G = W.grow(key, law, max(rounds))
        n0 = len(W.kwr.census_stars(int(key.split(':')[1]))) if key.startswith('census') else int(key.split('-')[1])
        for t in rounds:
            if t >= len(G.members):
                out.append({'start': key, 'law': law, 'row': row, 'round': t, 'not reached': G.stop or G.ended})
                print(key, law, 'round', t, 'not reached', G.stop, G.ended, flush=True); continue
            r = read(G, t, n0, m)
            r.update({'start': key, 'law': law, 'row': row, 'm': m})
            out.append(r)
            print(key, law, row, 'round', t, 'P1 bad', r['p1']['knots whose holder steps differ from their round'],
                  'parts', r['parts'], r['part sizes'], 'extras', r['extra members'], 'P2', r.get('P2 every extra member, every e'),
                  'P6', r['P6 parts read from an end: near = far = e + 1'], round(time.time() - t0, 1), 's', flush=True)
    json.dump(out, gzip.open(HERE / 'a.json.gz', 'wt'))


if __name__ == '__main__':
    main()
