"""Referee: Part B's deletions with my own reader, and controls that separate 'near' from simpler explanations.

For a set W on the stage at N names (steps apart: two names are one step apart when they share a knot):
- the distance profile (names and knots by their least distance from W), the eccentricity;
- the curve: bits kept when every knot whose names all lie farther than r steps is deleted;
- the radius-1 deletion (n1 knots deleted) against random deletions of n1 knots drawn from:
    'all'          every knot (the study's control);
    'not_own'      knots holding no name of W;
    'not_own_hub'  knots holding no name of W and no name below 10;
    'age'          every knot, as many from each tenth of the birth order as the radius-1 deletion takes there;
    'age_not_own_hub'  the same, among knots holding no name of W and no name below 10;
- the first-names deletion (every knot holding a name below 10) against:
    'all'          random deletions of as many knots (the study's control);
    'not_own'      random deletions of as many knots holding no name of W;
    the knots on names 10 to 19; the knots on the 10 names outside W and outside 0..9 with the most knots;
    the first-names deletion sparing the knots that hold a name of W.
Usage: b_controls.py OUT.json SEED TAG:N:W0 ...
"""
import sys, json, time, random
from collections import Counter, defaultdict
sys.path.insert(0, 'research/LEVEL-LOCAL-20261210-001/referee-R1')
import rr

outp, seed = sys.argv[1], int(sys.argv[2])
DRAWS = 4
res = []
for job in sys.argv[3:]:
    tag, N, w0 = job.split(':'); N = int(N); w0 = int(w0)
    W = list(range(w0, w0 + 16)); Ws = set(W)
    rng = random.Random(seed * 1000003 + N + w0 + sum(map(ord, tag)) % 997)
    t0 = time.time()
    start, acc = rr.load(tag)
    kn, b = rr.stage(start, acc, N)
    adj = defaultdict(set)
    deg = Counter()
    for k in kn:
        for v in k:
            adj[v].update(u for u in k if u != v); deg[v] += 1
    d = {v: 0 for v in W}; q = list(W)
    while q:
        nq = []
        for u in q:
            for x in adj[u]:
                if x not in d:
                    d[x] = d[u] + 1; nq.append(x)
        q = nq
    kd = [min(d[v] for v in k) for k in kn]
    names_by_d = Counter(d.values()); knots_by_d = Counter(kd)
    B = lambda keep: rr.bits(keep, W) if keep else 0.0
    full = B(kn)
    curve = []
    r = 0
    while True:
        r += 1
        keep = [k for k, x in zip(kn, kd) if x <= r]
        curve.append({'r': r, 'kept': len(keep), 'bits': B(keep)})
        if len(keep) == len(kn):
            break
    far = [i for i, x in enumerate(kd) if x >= 2]
    n1 = len(far)
    own = [any(v in Ws for v in k) for k in kn]
    hub = [min(k) < 10 for k in kn]
    tenth = [i * 10 // len(kn) for i in range(len(kn))]

    def drop(idx_del):
        s = set(idx_del)
        return B([k for i, k in enumerate(kn) if i not in s])

    def draw(pool, n):
        return rng.sample(pool, n)

    def draw_age(pool):
        byt = defaultdict(list)
        for i in pool:
            byt[tenth[i]].append(i)
        need = Counter(tenth[i] for i in far)
        out = []
        for t, c in need.items():
            out += rng.sample(byt[t], min(c, len(byt[t])))
        return out
    allp = list(range(len(kn)))
    p_not_own = [i for i in allp if not own[i]]
    p_noh = [i for i in allp if not own[i] and not hub[i]]
    r1 = {'n_deleted': n1, 'far_hold_own': sum(own[i] for i in far), 'far_hold_hub': sum(hub[i] for i in far),
          'far_by_tenth': dict(sorted(Counter(tenth[i] for i in far).items())),
          'bits_radius_1': curve[0]['bits']}
    for lab, fn in (('all', lambda: draw(allp, n1)), ('not_own', lambda: draw(p_not_own, n1)),
                    ('not_own_hub', lambda: draw(p_noh, n1)), ('age', lambda: draw_age(allp)),
                    ('age_not_own_hub', lambda: draw_age(p_noh))):
        r1[lab] = [drop(fn()) for _ in range(DRAWS)]
    first = [i for i in allp if hub[i]]
    nf = len(first)
    fn_ = {'n_deleted': nf, 'first_hold_own': sum(own[i] for i in first), 'bits_without_first': drop(first),
           'bits_without_first_sparing_own': drop([i for i in first if not own[i]]),
           'all': [drop(draw(allp, nf)) for _ in range(DRAWS)],
           'not_own': [drop(draw(p_not_own, nf)) for _ in range(DRAWS)]}
    on10 = [i for i, k in enumerate(kn) if any(10 <= v < 20 for v in k)]
    fn_['names_10_19'] = {'n_deleted': len(on10), 'bits': drop(on10)}
    top = [v for v, _ in deg.most_common() if v >= 10 and v not in Ws][:10]
    ontop = [i for i, k in enumerate(kn) if any(v in top for v in k)]
    fn_['top10_other'] = {'names': top, 'knots_per_name': [deg[v] for v in top], 'n_deleted': len(ontop), 'bits': drop(ontop)}
    fn_['knots_per_first_name'] = [deg[v] for v in range(10)]
    res.append({'tag': tag, 'N': N, 'set_from': w0, 'knots': len(kn), 'names': len(d), 'eccentricity': max(d.values()),
                'names_by_distance': dict(sorted(names_by_d.items())), 'knots_by_least_distance': dict(sorted(knots_by_d.items())),
                'own_knots': sum(own), 'own_knots_holding_first_name': sum(1 for i in allp if own[i] and hub[i]),
                'bits_full': full, 'curve': curve, 'radius_1': r1, 'first_names': fn_, 'seconds': round(time.time() - t0, 1)})
    print(job, round(time.time() - t0, 1), flush=True)
    json.dump(res, open(outp, 'w'))
