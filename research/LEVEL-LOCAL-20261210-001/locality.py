"""Is hidden information local in bond distance?

Bond distance: two names are one step apart when they share a knot; the distance is the fewest steps (breadth-first).
Part B1 (the emergent five-name facts): for every relation the late-kinds study found under a held pin at 600 and 1,200
names (one member set each: its least-name member when that is a kind, else its first kind set), the largest and the summed
bond distance among its five names, against 20 matched sets: the same pin, and each of the other three names replaced by a
uniform name of the same birth band (band = floor(log2(name + 1))), distinct and outside the set (seeded per history).
Part B2 (the fixed sets): for the first 16 names and names 100 to 115 at 600 and 1,200 names, the bits the set hides when
every knot whose names all lie farther than r steps from the set is deleted, for r = 1, 2, ...; the least r at which the set's
words equal the full stage's, the radius at which no knot is deleted, and the share of the stage's knots kept at each r;
beside the radius-1 deletion, 5 random deletions of as many knots; and the bits with every knot on a name below 10 deleted,
beside 5 random deletions of as many knots. B1 also matches on knots per name within the band (degree-matched sets).
Run from the repository root:
  .venv/bin/python -B research/LEVEL-LOCAL-20261210-001/locality.py HISTORY.json.gz READ_BIG.json OUT.json
"""
from collections import deque
from itertools import combinations
from math import log2
from pathlib import Path
import gzip
import json
import random
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'research/EMERGENT-RATE-20261210-001'))
import windows as WN   # noqa: E402

SIZES = (600, 1200)
B2_SETS = {'first 16': list(range(16)), 'from 100': list(range(100, 116))}
MATCHED = 20


def graph(knots):
    adj = {}
    for k in knots:
        for a, b in combinations(k, 2):
            adj.setdefault(a, set()).add(b); adj.setdefault(b, set()).add(a)
    return adj


def bfs(adj, sources):
    d = {v: 0 for v in sources}
    q = deque(sources)
    while q:
        u = q.popleft()
        for w in adj.get(u, ()):
            if w not in d:
                d[w] = d[u] + 1; q.append(w)
    return d


def spread(adj, S, cache):
    ds = []
    for a, b in combinations(S, 2):
        if a not in cache:
            cache[a] = bfs(adj, [a])
        ds.append(cache[a].get(b, 10 ** 6))
    return max(ds), sum(ds)


def band(v):
    return (v + 1).bit_length() - 1


def main():
    hp, rp, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    h = json.loads(gzip.open(hp).read())
    rd = json.loads(Path(rp).read_text())
    start = [tuple(sorted(k)) for k in h['start']]
    acc = [tuple(sorted(k)) for k in h['accepted']]
    rng = random.Random(h['seed'])
    t0 = time.time()
    rec = {'arm': h['arm'], 'seed': h['seed'], 'reads': {}}
    for N in SIZES:
        kn, births = WN.prefix(start, acc, N)
        r_lk = rd['reads'].get(str(N))
        if kn is None or not r_lk:
            rec['reads'][str(N)] = None
            continue
        adj = graph(kn)
        names = sorted(adj)
        by_band = {}
        for v in names:
            by_band.setdefault(band(v), []).append(v)
        cache = {}
        # B1
        kinds = [k for k in r_lk['kinds'] if k.get('family') == 'held']
        sets = {tuple(k['set']) for k in kinds}
        rels = {}
        for k in kinds:
            rels.setdefault(tuple(k['event']), []).append(tuple(k['set']))
        b1 = []
        for ev, members in rels.items():
            least = tuple(sorted(ev[:2] + ev[3:]))
            S = least if least in sets else sorted(members)[0]
            pin = list(ev[:2]); rest = [v for v in S if v not in pin]
            dmax, dsum = spread(adj, S, cache)
            mm, md = [], []
            for _ in range(MATCHED):
                pick, pickd = [], []
                for v in rest:
                    pool = [u for u in by_band[band(v)] if u not in S and u not in pick and u not in pin]
                    near = [u for u in pool if u not in pickd and abs(len(adj[u]) - len(adj[v])) <= max(1, len(adj[v]) // 4)]
                    if pool:
                        pick.append(rng.choice(pool))
                    if near:
                        pickd.append(rng.choice(near))
                if len(pick) == 3:
                    mm.append(spread(adj, pin + pick, cache))
                if len(pickd) == 3:
                    md.append(spread(adj, pin + pickd, cache))
            b1.append({'relation': list(ev), 'set': list(S), 'max_distance': dmax, 'sum_distance': dsum,
                       'matched_max': [x for x, _ in mm], 'matched_sum': [y for _, y in mm],
                       'degree_matched_sum': [y for _, y in md]})
        # B2
        b2 = {}
        for name, W in B2_SETS.items():
            dW = bfs(adj, W)
            ecc = max(dW.values())
            full = WN.words_on(kn, W)
            curve = []
            r = 0
            while True:
                r += 1
                keep = [k for k in kn if min(dW.get(v, 10 ** 6) for v in k) <= r]
                R = WN.words_on(keep, W) if keep else None
                nw = len(R) if R is not None else 1 << len(W)
                curve.append({'r': r, 'knots_kept': len(keep), 'share_kept': round(len(keep) / len(kn), 4),
                              'bits': round(len(W) - log2(nw), 4)})
                if nw == len(full) or r >= ecc:
                    break
            r_all = max(min(dW.get(v, 10 ** 6) for v in k) for k in kn)     # the radius at which no knot is deleted
            n1 = len(kn) - curve[0]['knots_kept']
            bits = lambda keep: round(len(W) - log2(len(WN.words_on(keep, W))), 4) if keep else 0.0
            rand1 = [bits(rng.sample(kn, len(kn) - n1)) for _ in range(5)]
            first = [k for k in kn if min(k) >= 10]
            randf = [bits(rng.sample(kn, len(first))) for _ in range(5)]
            b2[name] = {'eccentricity': ecc, 'radius_keeping_every_knot': r_all, 'bits_full': round(len(W) - log2(len(full)), 4),
                        'least_r': curve[-1]['r'], 'share_kept_at_least_r': curve[-1]['share_kept'], 'curve': curve,
                        'random_deletion_matching_radius_1': rand1,
                        'without_knots_on_names_below_10': bits(first), 'share_kept_without_names_below_10': round(len(first) / len(kn), 4),
                        'random_deletion_matching_names_below_10': randf}
        rec['reads'][str(N)] = {'names': len(names), 'knots': len(kn), 'relations': b1, 'fixed_sets': b2}
    rec['seconds'] = round(time.time() - t0, 1)
    Path(outp).write_text(json.dumps(rec) + '\n')
    print(h['arm'], h['seed'], rec['seconds'], flush=True)


if __name__ == '__main__':
    main()
