"""Referee: B1 with my own reader. For each relation found under a held pin (late-kinds read), one member set (its least-name
member when that is a kind set, else its first kind set), the summed steps apart over its ten pairs, against 20 sets keeping
the pin and drawing the other three names from the same birth band (band-matched), or also within a quarter in knots per
name (degree-matched; the authors' code matches co-knotted names, their text says knots: both are read). Share of matched sets farther (ties half), per history, over relations with both kinds of match.
Also checks the per-relation summed steps apart against the authors' stored out/b_*.json.
Usage: b1.py TAG ...
"""
import sys, json, random, statistics
from collections import defaultdict, Counter, deque
from itertools import combinations
sys.path.insert(0, 'research/LEVEL-LOCAL-20261210-001/referee-R1')
import rr

for tag in sys.argv[1:]:
    start, acc = rr.load(tag)
    rd = json.load(open(f'research/LATE-KINDS-20261209-001/out/read_big_{tag}.json'))
    theirs = json.load(open(f'research/LEVEL-LOCAL-20261210-001/out/b_{tag}.json'))
    rng = random.Random(777 + sum(map(ord, tag)))
    for N in (600, 1200):
        kn, _ = rr.stage(start, acc, N)
        r = rd['reads'].get(str(N))
        if not r:
            continue
        adj = defaultdict(set); deg = Counter()
        for k in kn:
            for v in k:
                adj[v].update(u for u in k if u != v); deg[v] += 1
        dist = {}

        def sd(S):
            t = 0
            for a, b in combinations(S, 2):
                if a not in dist:
                    d = {a: 0}; q = deque([a])
                    while q:
                        u = q.popleft()
                        for w in adj[u]:
                            if w not in d:
                                d[w] = d[u] + 1; q.append(w)
                    dist[a] = d
                t += dist[a][b]
            return t
        band = lambda v: (v + 1).bit_length() - 1
        byb = defaultdict(list)
        for v in adj:
            byb[band(v)].append(v)
        kinds = [k for k in r['kinds'] if k.get('family') == 'held']
        sets = {tuple(k['set']) for k in kinds}
        rel = defaultdict(list)
        for k in kinds:
            rel[tuple(k['event'])].append(tuple(k['set']))
        their = {tuple(y['relation']): y['sum_distance'] for y in theirs['reads'][str(N)]['relations']}
        agree = 0; sb, sdg, skn = [], [], []
        for ev, mem in rel.items():
            least = tuple(sorted(ev[:2] + ev[3:]))
            S = least if least in sets else sorted(mem)[0]
            pin = list(ev[:2]); rest = [v for v in S if v not in pin]
            own = sd(S)
            agree += their.get(ev) == own
            mb, md, mk = [], [], []
            for _ in range(20):
                pb, pd, pk = [], [], []
                for v in rest:
                    pool = [u for u in byb[band(v)] if u not in S and u not in pin and u not in pb]
                    if pool:
                        pb.append(rng.choice(pool))
                    pool2 = [u for u in byb[band(v)] if u not in S and u not in pin and u not in pd
                             and abs(len(adj[u]) - len(adj[v])) <= max(1, len(adj[v]) // 4)]
                    if pool2:
                        pd.append(rng.choice(pool2))
                    pool3 = [u for u in byb[band(v)] if u not in S and u not in pin and u not in pk
                             and abs(deg[u] - deg[v]) <= max(1, deg[v] // 4)]
                    if pool3:
                        pk.append(rng.choice(pool3))
                if len(pb) == 3:
                    mb.append(sd(pin + pb))
                if len(pd) == 3:
                    md.append(sd(pin + pd))
                if len(pk) == 3:
                    mk.append(sd(pin + pk))
            if mb and md:
                f = lambda ms: (sum(m > own for m in ms) + 0.5 * sum(m == own for m in ms)) / len(ms)
                sb.append(f(mb)); sdg.append(f(md))
                if mk:
                    skn.append(f(mk))
        print(json.dumps({'tag': tag, 'N': N, 'relations': len(rel), 'sum_distance_agrees': agree, 'with_both': len(sb),
                          'band_share': round(statistics.mean(sb), 4) if sb else None,
                          'neighbour_matched_share (their code)': round(statistics.mean(sdg), 4) if sdg else None,
                          'knot_matched_share (their words)': round(statistics.mean(skn), 4) if skn else None}), flush=True)
