"""(E1) and (J): THIRD-KNOT's 2,112 states (listed by gen_hist4.py under W0) replayed under the odd rule.
Run with KNOT_W=1,3,5,7.  At every state:
  engine check: the diagram's missing-word count equals 2^L - |coset| and 64 sampled words (one random.Random(1) for the
                run) agree with the linear-algebra test;
  E1: the exact flip menu F (diagram, name for name) against the syndrome rule S;
  J:  F's legal pairs by d; groups of equal labelled hank data (THIRD-KNOT's reading 'hank1' and the referee's reading 2
      'hank2', from ../../THIRD-KNOT-20261218-001/referee-R1/out/hist4.jsonl) whose F differ name for name.
usage: KNOT_W=1,3,5,7 python -B equiv_odd.py STATES.jsonl > out/equiv_odd.jsonl
"""
import sys, os, json, time, random
from collections import defaultdict, Counter
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import flip as F
vt = F.vt
assert sorted(vt.W) == [1, 3, 5, 7], 'run with KNOT_W=1,3,5,7'

states = [json.loads(l) for l in open(sys.argv[1]) if not json.loads(l).get('summary')]
REF = os.path.join(F.TK, '..', 'referee-R1', 'out', 'hist4.jsonl')
norm = lambda ps: tuple(tuple(sorted(p)) for p in ps)
ref = {}
for l in open(REF):
    r = json.loads(l)
    ref[norm(r['pairs_hist'])] = (r['hank1'], r['hank2'])

rng = random.Random(1)
t0 = time.time()
tab = Counter()
dist_legal = Counter()
dist_diff = Counter()
groups = {1: defaultdict(lambda: defaultdict(list)), 2: defaultdict(lambda: defaultdict(list))}
worked = {}
WORKED = [norm([(1, 2), (3, 4), (1, 3), (2, 4)]), norm([(1, 2), (3, 1), (4, 2), (3, 4)])]
viol = []
for st in states:
    vt.reset()                 # a fresh diagram store per state (memory stays bounded)
    s = vt.State(cap=3)
    for x, y in st['pairs']:
        s.birth(x, y)
    R = s.births + 1
    live = sorted(s.live)
    L = len(live)
    code = F.Code(R, s.holders, s.live)
    # engine check
    cnt = vt.count_words(s.h, s.live)
    ok_count = cnt == (1 << L) - code.allowed_count()
    ok_words = True
    for _ in range(64):
        w = {x: rng.randrange(2) for x in live}
        if bool(F.evaluate(s.h, w)) != code.is_missing(w):
            ok_words = False
    tab['states'] += 1
    tab['engine count ok'] += ok_count
    tab['engine words ok'] += ok_words
    tab['consistent'] += code.consistent
    # E1
    ex, dep = F.exact_menu(s.h, live)
    sy = code.menu()
    bad = [(x, y) for i, x in enumerate(live) for y in live[i + 1:] if (y in ex[x]) != (y in sy[x])]
    tab['pairs'] += L * (L - 1) // 2
    tab['pairs F != S'] += len(bad)
    tab['states F != S'] += bool(bad)
    if bad and len(viol) < 10:
        viol.append(dict(pairs=st['pairs'], bad=bad[:10]))
    legal = sorted((x, y) for x in live for y in ex[x] if x < y)
    tab['F legal pairs'] += len(legal)
    # d of each legal pair
    kadj = F.knot_adj(s.holders, R)
    ds = Counter(F.pair_d(kadj, s.holders[x], s.holders[y]) for x, y in legal)
    for d, n in ds.items():
        dist_legal[d] += n
    far = sum(n for d, n in ds.items() if d >= 1)
    diff = Counter(F.pair_d(kadj, s.holders[x], s.holders[y]) for x, y in legal
                   if tuple(s.holders[x]) != tuple(s.holders[y]))
    for d, n in diff.items():
        dist_diff[d] += n
    tab['states with an F pair of different holder sets'] += sum(diff.values()) > 0
    tab['states with an F pair at d >= 1'] += far > 0
    tab[f'states with an F pair at d >= 1, births {s.births}'] += far > 0
    i1, i2 = F.invariants(code, s.holders)
    tab['I1 and I2 hold'] += i1 and i2
    sig = tuple(legal)
    key = norm(st['pairs'])
    h1, h2 = ref[key]
    groups[1][(s.births, h1)][sig].append(st['pairs'])
    groups[2][(s.births, h2)][sig].append(st['pairs'])
    if key in WORKED:
        names_by_knot = defaultdict(list)
        for n, hs in s.holders.items():
            if n in s.live and len(hs) == 1:
                names_by_knot[hs[0]].append(n)
        own = {v: tuple(sorted(ns)) for v, ns in names_by_knot.items()}
        knot_pairs = sorted({tuple(sorted((s.holders[x][0], s.holders[y][0]))) for x, y in legal
                             if len(s.holders[x]) == 1 and len(s.holders[y]) == 1 and s.holders[x][0] != s.holders[y][0]})
        worked[str(st['pairs'])] = dict(c=code.c, e=code.e, knot_pairs_across=knot_pairs,
                                        d_across=[F.pair_d(kadj, [a], [b]) for a, b in knot_pairs],
                                        F_pairs=len(legal), own_names=own, missing_words=cnt)
    print(json.dumps(dict(births=s.births, pairs=st['pairs'], names=L, c=code.c, consistent=code.consistent,
                          engine_ok=ok_count and ok_words, F_pairs=len(legal), F_ne_S=len(bad),
                          F_pairs_by_d={str(k): v for k, v in sorted(ds.items())},
                          F_pairs_different_holders_by_d={str(k): v for k, v in sorted(diff.items())}, I1=i1, I2=i2)),
          flush=True)

sep = {}
for rd in (1, 2):
    for b in range(5):
        gs = [g for (bb, _), g in groups[rd].items() if bb == b]
        multi = [g for g in gs if sum(len(v) for v in g.values()) >= 2]
        msep = [g for g in multi if len(g) >= 2]
        ex = None
        if msep:
            g = msep[0]
            ex = [v[0] for v in list(g.values())[:2]]
        sep[f'reading {rd}, {b} births'] = dict(groups=len(gs), groups_of_two_or_more=len(multi),
                                                histories_in_them=sum(sum(len(v) for v in g.values()) for g in multi),
                                                F_separating=len(msep), example=ex)
print(json.dumps(dict(summary=True, seconds=round(time.time() - t0, 1), table=dict(tab),
                      F_legal_pairs_by_d={str(k): v for k, v in sorted(dist_legal.items())},
                      F_legal_pairs_different_holders_by_d={str(k): v for k, v in sorted(dist_diff.items())},
                      separation=sep, worked_case=worked, violations=viol)), flush=True)
