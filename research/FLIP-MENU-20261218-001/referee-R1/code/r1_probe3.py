"""Referee R1: exploratory probe of the untested three-name flip (NOT a test of the study's claims; no frozen design).
Under the odd rule, flipping x, y, z keeps the table iff s(x) + s(y) + s(z) = 0 (F1's argument).  T: x, y may meet when
s(x), s(y) are nonzero and different and some other available name z has s(z) = s(x) + s(y) (so no smaller flip inside
{x, y, z} keeps the table).  Menus probed: T alone (from the seed), and F or T (union).  Named draw, cap 3, seeds 1..16,
100 births; d and the short share against the blind draw (replayed here, as r1_tapes.py).
usage: python -B r1_probe3.py OUT.json
"""
import sys, os, json, time, random
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import *
from engine import _chi


def menus(s):
    sp = Span(s)
    cls = defaultdict(list)
    for n in sorted(s.live):
        k = sp.canon(_chi(s.holders[n]))
        cls[k].append(n)
    keys = [k for k in cls if k]
    F = {n: set() for n in s.live}
    T = {n: set() for n in s.live}
    for k in keys:
        for n in cls[k]:
            F[n] = set(cls[k]) - {n}
    for a in range(len(keys)):
        for b in range(a + 1, len(keys)):
            ka, kb = keys[a], keys[b]
            if (ka ^ kb) in cls and (ka ^ kb) != 0:
                for x in cls[ka]:
                    T[x] |= set(cls[kb])
                for y in cls[kb]:
                    T[y] |= set(cls[ka])
    return F, T


def tape(seed, mode, P=100, cap=3):
    rng = random.Random(seed)
    s = St(cap)
    ds = []
    for k in range(P):
        F, T = menus(s)
        adj = {n: (T[n] if mode == 'T' else F[n] | T[n]) for n in s.live}
        elig = [n for n in sorted(s.live) if adj[n]]
        if not elig:
            return ds, f'menu empty at birth {k + 1}'
        x = rng.choice(elig)
        y = rng.choice(sorted(adj[x]))
        ds.append(dist(knot_graph(s), s.holders[x], s.holders[y]))
        s.birth(x, y)
    return ds, None


def blind(seed, P=100, cap=3):
    rng = random.Random(seed)
    b = St(cap)
    ds = []
    for k in range(P):
        live = sorted(b.live)
        x = rng.choice(live)
        y = rng.choice([v for v in live if v != x])
        ds.append(dist(knot_graph(b), b.holders[x], b.holders[y]))
        b.birth(x, y)
    return ds


if __name__ == '__main__':
    t0 = time.time()
    short = lambda d: sum(1 for v in d if v in (1, 2)) / len(d) if d else None
    res = {}
    ds, stop = tape(1, 'T')
    res['T alone from the seed'] = dict(births=len(ds), stop=stop)
    rows = []
    for seed in range(1, 17):
        ds, stop = tape(seed, 'FT')
        bd = blind(seed)
        rows.append(dict(seed=seed, stop=stop, d=dict(sorted(Counter(ds).items())), short=short(ds),
                         linked=sum(1 for v in ds if v == 1) / len(ds), blind_short=short(bd), above=short(ds) > short(bd)))
        print(rows[-1], round(time.time() - t0, 1), flush=True)
    res['F or T'] = dict(tapes=rows, above_blind=sum(r['above'] for r in rows),
                         short_range=[min(r['short'] for r in rows), max(r['short'] for r in rows)],
                         blind_short_range=[min(r['blind_short'] for r in rows), max(r['blind_short'] for r in rows)])
    res['seconds'] = round(time.time() - t0, 1)
    json.dump(res, open(sys.argv[1], 'w'), indent=1)
    print(json.dumps({k: (v if k != 'F or T' else {kk: vv for kk, vv in v.items() if kk != 'tapes'}) for k, v in res.items()}, indent=1))
