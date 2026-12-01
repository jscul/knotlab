"""controls.py OUT.json: the readers on built stages.  OUTSIDE-TAKE-20261201-001.
- G5 and C6: one layer, every law needed, carriers bound alone; no two-layer candidate.
- Gap A (TWO-STACK): six strict bound triples, each carried by its first four laws alone.
- the 36-knot ('six') and 24-knot ('four') two-layer stages of TWO-STACK-20261130-001: the exact check on their own
  grouping must find a hit with every law needed; the screen is run on 'six' (on 'four' it does not finish: 28,606
  triples, recorded from the earlier run of this file).
- the advisor's bare chain under the newest choice: laws (f_{t-1}, f_{t-3}, f_t), t = 3 .. 32, read once."""
import sys, json, time
from pathlib import Path
sys.argv, out = sys.argv[:1], sys.argv[1]
import outside_take as OT
UP = [(0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 3, 7), (1, 4, 8), (2, 5, 6)]
def component(u, v, w):
    U, V, W = [[3 * b + j for j in range(3)] for b in (u, v, w)]
    return [(U[0], V[0], W[0]), (U[1], V[1], W[1]), (U[2], V[2], W[2]), (U[0], V[0], W[1]), (U[1], V[1], W[2]), (U[2], V[2], W[0])]
def four_cover(u, v, w, use):
    P, Q, R = [[3 * b + j for j in ((0, 1) if use[b] == 0 else (1, 2))] for b in (u, v, w)]
    for b in (u, v, w): use[b] += 1
    return [(P[0], Q[0], R[0]), (P[0], Q[1], R[1]), (P[1], Q[0], R[1]), (P[1], Q[1], R[0])]
use = [0] * 9
stages = {'G5': ((1, 4, 7), (2, 5, 8), (0, 4, 8), (0, 5, 7), (0, 3, 6)),
          'C6': ((0, 3, 6), (1, 3, 6), (1, 4, 8), (1, 5, 7), (2, 4, 8), (2, 5, 7)),
          'gap A': ((0, 1, 2), (0, 3, 4), (1, 3, 5), (2, 4, 5), (6, 7, 8)),
          'chain 30': tuple((t - 1, t - 3, t) for t in range(3, 33)),
          'six': tuple(k for up in UP for k in component(*up)),
          'four': tuple(k for up in UP for k in four_cover(*up, use))}
res = {}
for name, st in stages.items():
    if name == 'four':
        continue
    t0 = time.time(); r = OT.read(st, 0, secs=600); r['seconds'] = round(time.time() - t0, 2); res[name] = r
    print(name, {k: r.get(k) for k in ('strict bound triples', 'with every law needed', 'carriers',
                                       'carriers bound alone, a birth in N', 'full carriers', 'two-layer screen')},
          [(c['check'].get('hit'), c['check'].get('every law needed')) for c in r.get('two-layer checks', [])][:3],
          r['seconds'], flush=True)
for name in ('six', 'four'):
    g = {'upper blocks': [[[3 * b + j for j in range(3)] for b in range(3 * c, 3 * c + 3)] for c in range(3)]}
    t0 = time.time(); res[name + ' own grouping'] = r = OT.two_layer_check(stages[name], 0, g)
    print(name, 'own grouping', r['hit'], r['every law needed'], r['top words'], round(time.time() - t0, 1), flush=True)
res['four screen (earlier run)'] = {'strict bound triples': 28606, 'screen finished': False, 'covering candidates': 0,
                                    'seconds': 1358.8}
Path(out).write_text(json.dumps(res, indent=1, default=list))
