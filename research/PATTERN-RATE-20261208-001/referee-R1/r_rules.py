"""Referee R1, own code: the local-intrusion condition (R1) of proof section 4 for four rules for the old third.

For a stage with P held pairs, the intrusion of a name x under rule R is Pr(R names x | old branch) * P / deg(x);
(R1) asks it to be at most a constant C on every stage. Rules: the walk (s = 1/2), a third uniform within r = 1 or 2
steps of the drawn pair (the pair's names excluded, as in grow_local.near), and law A (uniform over all names).
Part 1: the largest intrusion on stored stages (prefixes of the stored histories of each rule).
Part 2: a stage family reachable under both local rules (a fan of knots (0, i, i+1), then old writes (0, i, j) with a
third one step from the pair, then a fresh pendant x on (0, 1)); every prefix is checked faithful by enumerating its
solutions (to 13 names) and the intrusion of x is computed for growing size.
Run: prlimit --as=8589934592 -- .venv/bin/python -B research/PATTERN-RATE-20261208-001/referee-R1/r_rules.py
"""
from collections import deque
from itertools import combinations
from pathlib import Path
import json
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r_census as rc  # own code
import r_ratio as rr  # own code


def ball(nb, pair, r):
    dist = {v: 0 for v in pair}
    dq = deque(pair)
    while dq:
        v = dq.popleft()
        if dist[v] == r:
            continue
        for w in nb[v]:
            if w not in dist:
                dist[w] = dist[v] + 1
                dq.append(w)
    return [v for v in dist if v not in pair]


def intrusion(st, rule):
    """Array over names of Pr(third = x | old) * P / deg(x)."""
    n, P = st.n, len(st.pairs)
    pr = np.zeros(n)
    if rule == 'walk':
        for p, q in st.pairs:
            pr += (st.row(p) + st.row(q)) / 2
        pr /= P
    elif rule == 'lawA':
        pr[:] = 1.0 / n
    else:
        r = int(rule[1])
        for pair in st.pairs:
            bl = ball(st.nb, pair, r)
            if bl:
                pr[bl] += 1.0 / len(bl) / P
    deg = np.array([st.deg(x) for x in range(n)], dtype=float)
    return pr * P / deg


def part1():
    out = {}
    for arm, rule in (('walk_c0.5', 'walk'), ('L1_c0.5', 'L1'), ('L2_c0.5', 'L2'), ('lawA_c0.5', 'lawA')):
        worst, where = 0.0, None
        for p in rc.ARMS[arm][:6]:
            ks = rc.load(p)
            if ks is None:
                continue
            for j in (25, 50, 100, 200, 400, len(ks)):
                if j > len(ks):
                    continue
                st = rr.Stage(ks[:j])
                v = intrusion(st, rule)
                x = int(v.argmax())
                if v[x] > worst:
                    worst, where = float(v[x]), (p.name, j, x, st.deg(x), st.n, len(st.pairs))
        out[arm] = {'rule': rule, 'max_intrusion': worst, 'at (history, knots, name, deg, names, P)': where}
        print(arm, out[arm], flush=True)
    return out


def fan_family(m):
    """Fan (0,1,2),(0,2,3),...,(0,m-1,m); then old writes (0,i,j), j >= i + 2; then fresh pendant x = m + 1 on (0, 1)."""
    ks = [(0, i, i + 1) for i in range(1, m)]
    ks += [(0, i, j) for i in range(1, m + 1) for j in range(i + 2, m + 1)]
    ks.append((0, 1, m + 1))
    return ks


def part2():
    out = {'faithful_every_prefix': {}, 'pays_held_pair_and_one_step': {}, 'intrusion_of_pendant': {}}
    for m in range(4, 13):
        ks = fan_family(m)
        ok_f, ok_p = True, True
        for t in range(1, len(ks) + 1):
            st = rr.Stage(ks[:t])
            g = rr.Gate(st)
            sols = g.sols
            if not rr.Gate.faithful(sols, st.n, st.written):
                ok_f = False
            if t > 1:
                prev = rr.Stage(ks[:t - 1])
                k = ks[t - 1]
                new = [v for v in k if v >= prev.n]
                held = [pr for pr in combinations(k, 2) if pr in set(prev.pairs)]
                if not held:
                    ok_p = False
                if not new:  # old write: third one step from some held pair of it
                    if not any(any(w in prev.nb[a] or w in prev.nb[b] for w in k if w not in (a, b))
                               for a, b in held):
                        ok_p = False
        out['faithful_every_prefix'][m] = ok_f
        out['pays_held_pair_and_one_step'][m] = ok_p
    for m in (5, 10, 20, 40, 80):
        st = rr.Stage(fan_family(m))
        x = m + 1
        out['intrusion_of_pendant'][m] = {'deg_x': st.deg(x), 'P': len(st.pairs),
                                          'L1': float(intrusion(st, 'L1')[x]), 'L2': float(intrusion(st, 'L2')[x]),
                                          'walk': float(intrusion(st, 'walk')[x])}
    print(json.dumps(out, indent=1), flush=True)
    return out


if __name__ == '__main__':
    res = {'stored': part1(), 'family': part2()}
    (Path(__file__).resolve().parent / 'r_rules.json').write_text(json.dumps(res, indent=1, default=str) + '\n')
