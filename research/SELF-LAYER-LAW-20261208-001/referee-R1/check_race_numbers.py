"""How small is one protected attempt? Numbers for the finding's "about 10^(-725)".

On the study's control exterior (seed 1, b = 9/10, s = 1/2, 300 births; launch on (11, 104)) with the exterior frozen,
plant the depth-two pattern (module 0 of depth3.json in the rooted order, then its ten upper births: 64 writes) and the
depth-three pattern (132 writes). For each race, with D the pattern names so far:
  m(t)  = P times the raw mass of the next pattern write t (fresh: 1-b; old: b/2 times the walk-end chances over each
          held pair of t, computed by a float linear solve on the whole stage);
  lower = m(t) / ((1 + b/2) * sum of deg over D)               (Lemma 2 with the exact mass: a valid lower bound);
  upper = m(t) / (m(t) + (1 - b) * F)                         (F = admitted fresh offers on held pairs touching D other
          than t itself; each is admitted throughout the race and touches D, so it competes: a valid upper bound).
The proof's own constant a_H for depth two is also evaluated from its formula (section 4) with the actual N, L, |H|.
Run from the repository root:
  prlimit --as=8589934592 -- .venv/bin/python -B research/SELF-LAYER-LAW-20261208-001/referee-R1/check_race_numbers.py
"""
from collections import defaultdict
from itertools import combinations
from math import log10
from pathlib import Path
import json
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rlib  # noqa: E402
from check_planted import build_pattern, load_history, pattern_checks  # noqa: E402

B, S = 0.9, 0.5


def walk_end_rows(knots, n, rows):
    nb = rlib.partners(knots)
    M = np.zeros((n, n))
    for v in range(n):
        ps = sorted(nb[v])
        M[v, ps] = 1.0 / len(ps)
    N = np.linalg.inv(np.eye(n) - (1 - S) * M)
    return {v: S * (M[v] @ N) for v in rows}


def races(exterior, pattern, launch=(11, 104), y_local=4, z_local=33):
    stage = [tuple(sorted(k)) for k in exterior]
    n = max(max(k) for k in stage) + 1
    a, c = launch
    y, z = n, n + 1
    stage += [tuple(sorted((a, c, y))), tuple(sorted((a, y, z)))]
    n += 2
    names = {y_local: y, z_local: z}
    D = {y, z}
    lo_sum, up_sum, out = 0.0, 0.0, []
    for k in pattern:
        new = [v for v in k if v not in names]
        for v in new:
            names[v] = n
            n += 1
        t = tuple(sorted(names[v] for v in k))
        fresh = bool(new)
        nb = rlib.partners(stage)
        held = defaultdict(int)
        holders = defaultdict(set)
        for kk in stage:
            for p in combinations(kk, 2):
                held[p] += 1
            u, v, w = kk
            holders[u].add((v, w)); holders[v].add((u, w)); holders[w].add((u, v))
        sum_deg = sum(len(nb[x]) for x in D)
        if fresh:
            (pi,) = [p for p in combinations(t, 2) if p in held]
            m = 1 - B
        else:
            hp = [p for p in combinations(t, 2) if p in held]
            E = walk_end_rows(stage, n, {v for p in hp for v in p})
            m = 0.0
            for p in hp:
                zz = next(v for v in t if v not in p)
                m += B * 0.5 * sum(E[v][zz] for v in p)
        F = 0
        for p in held:
            if (p[0] in D or p[1] in D) and not (holders[p[0]] & holders[p[1]]):
                if fresh and p == pi:
                    continue
                F += 1
        lower = m / ((1 + B / 2) * sum_deg)
        upper = m / (m + (1 - B) * F)
        lo_sum += log10(lower)
        up_sum += log10(upper)
        out.append({'knot': t, 'fresh': fresh, 'mass_times_P': m, 'sum_deg_D': sum_deg, 'fresh_competitors': F,
                    'lower': lower, 'upper': upper})
        stage.append(t)
        D.update(t)
    launch_lower = log10((1 - B) / (1 + B / 2))
    return {'writes': len(pattern), 'log10_lower_product': lo_sum + launch_lower, 'log10_upper_product': up_sum,
            'races': out}


def a_H(H_len, N, L):
    c = min(1 - B, B / 2 * S * (1 - S) ** (L - 1) * (N + 2) ** (-L)) / ((1 + B / 2) * 6 * (H_len + 2))
    return log10((1 - B) / (1 + B / 2)) + H_len * log10(c)


def main():
    d, seq, upper, _, _ = build_pattern('depth3.json')
    ext = load_history('W0.5_c0.9_s1_b1600.json.gz', 300)
    two = seq[:54] + upper[:10]
    three = seq + upper
    res = {}
    for label, pat in (('depth_two', two), ('depth_three', three)):
        r = races(ext, pat)
        names = len({v for k in pat for v in k})
        routes = rlib  # noqa
        res[label] = {k: v for k, v in r.items() if k != 'races'}
        res[label]['pattern_names'] = names
        res[label]['races'] = r['races']
        print(label, {k: v for k, v in res[label].items() if k != 'races'}, flush=True)
    # the proof's a_H for depth two: |H| = 64, N = pattern names, L = longest route (from check_planted: depth two <= 6)
    pc = pattern_checks(two, [], check_faith=False)
    L = max(pc['old_route_lengths'])
    res['depth_two_route_lengths'] = pc['old_route_lengths']
    res['proof_a_H_depth_two'] = {'H': len(two), 'N': res['depth_two']['pattern_names'], 'L': L,
                                  'log10_a_H': a_H(len(two), res['depth_two']['pattern_names'], L)}
    print({k: v for k, v in res.items() if k.startswith('proof')})
    (HERE / 'check_race_numbers.json').write_text(json.dumps(res, indent=1, default=list) + '\n')


if __name__ == '__main__':
    main()
