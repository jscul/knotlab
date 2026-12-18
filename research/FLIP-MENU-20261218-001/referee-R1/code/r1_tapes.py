"""Referee R1: claim 3 recomputed with engine.py (own code).
Flip tapes: the named draw on rule S (spans) from the seed, seeds 1..16, 100 births, caps 3 and 4; compared birth for
birth with the study's tapes; the exact flip menu (count engine, rule O) checked against S through EXACT births; d and
the short share.  Blind tapes: the blind draw replayed, d recomputed, compared with THIRD-KNOT's tapes.
usage: python -B r1_tapes.py EXACT OUT.json [CAP ...]
"""
import sys, os, json, time, random
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import *
from engine import _chi

ROOT = '/home/jscul/p-vs-np-contact-first/research'
O = {1, 3, 5, 7}
EXACT = int(sys.argv[1])
t0 = time.time()


def s_adj(s):
    sp = Span(s)
    cls = defaultdict(list)
    for n in sorted(s.live):
        k = sp.canon(_chi(s.holders[n]))
        if k:
            cls[k].append(n)
    adj = {n: [] for n in s.live}
    for g in cls.values():
        for n in g:
            adj[n] = [m for m in g if m != n]
    return adj


def exact_adj(s):
    t = Table(s, O)
    m, _ = t.flip_menu()
    av = s.classes(True)
    adj = {n: set() for n in s.live}
    for (i, j), (f, _) in m.items():
        if f:
            for x in av[i][1]:
                for y in av[j][1]:
                    if x != y:
                        adj[x].add(y); adj[y].add(x)
    return adj


def load(p):
    return [json.loads(l) for l in open(p) if not json.loads(l).get('summary')]


res = {}
CAPS = [int(a) for a in sys.argv[3:]] or [3, 4]
for cap in CAPS:
    rows = []
    for seed in range(1, 17):
        rng = random.Random(seed)
        s = St(cap)
        ds = []; pairs = []; exact_ok = 0; far_legal_states = 0
        for k in range(100):
            adj = s_adj(s)
            g = knot_graph(s)
            if k < EXACT:
                ex = exact_adj(s)
                exact_ok += all(set(adj[n]) == ex[n] for n in s.live)
            far_legal_states += any(dist(g, s.holders[x], s.holders[y]) >= 1 for x in s.live for y in adj[x])
            elig = [n for n in sorted(s.live) if adj[n]]
            x = rng.choice(elig)
            y = rng.choice(sorted(adj[x]))
            ds.append(dist(g, s.holders[x], s.holders[y]))
            pairs.append([x, y])
            s.birth(x, y)
        theirs = load(f'{ROOT}/FLIP-MENU-20261218-001/bench/out/grow/cap{cap}_flip_s{seed}.jsonl')
        same = [r['pair'] for r in theirs] == pairs and [r['d'] for r in theirs] == ds
        # blind
        rng = random.Random(seed)
        b = St(cap)
        bds = []; bpairs = []
        for k in range(100):
            live = sorted(b.live)
            x = rng.choice(live)
            y = rng.choice([v for v in live if v != x])
            bds.append(dist(knot_graph(b), b.holders[x], b.holders[y]))
            bpairs.append([x, y])
            b.birth(x, y)
        bt = load(f'{ROOT}/THIRD-KNOT-20261218-001/bench/out/grow/cap{cap}_blind_s{seed}.jsonl')
        bsame = [r['pair'] for r in bt] == bpairs
        short = lambda d_: sum(1 for v in d_ if v in (1, 2)) / len(d_)
        rows.append(dict(seed=seed, flip_matches_study=same, exact_states_checked=min(EXACT, 100), exact_states_F_eq_S=exact_ok,
                         states_with_legal_pair_d_ge1=far_legal_states, flip_d=dict(Counter(ds)),
                         flip_short=short(ds), blind_matches_third_knot=bsame, blind_short=short(bds),
                         blind_linked=sum(1 for v in bds if v == 1) / 100,
                         above=short(ds) > short(bds)))
        print(cap, rows[-1], round(time.time() - t0, 1), flush=True)
    res[f'cap {cap}'] = dict(tapes=rows, above_blind=sum(r['above'] for r in rows),
                             all_flip_d0=all(set(r['flip_d']) == {0} for r in rows),
                             blind_short_range=[min(r['blind_short'] for r in rows), max(r['blind_short'] for r in rows)],
                             flip_match=sum(r['flip_matches_study'] for r in rows),
                             blind_match=sum(r['blind_matches_third_knot'] for r in rows))
res['seconds'] = round(time.time() - t0, 1)
json.dump(res, open(sys.argv[2], 'w'), indent=1)
print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != 'tapes'} if isinstance(v, dict) else v for k, v in res.items()}, indent=1))
