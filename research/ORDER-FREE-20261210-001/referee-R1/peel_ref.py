"""Referee R1, own code: search for a faithful, pair-joined stage with no self-implying set and still no single-write
order (each knot after the first holding a pair held before it, none implied by those before it).

Any such order's last knot is one the rest does not imply and whose removal keeps the rest pair-joined. So peel a
grown stage T (which has the law's order, hence no self-implying set, and so neither has any part of it): repeatedly
remove such a knot. Each part reached is faithful (Lemma 2's argument) and pair-joined; if the peeling gets stuck at a
part U with two or more knots, U is the counterexample (no order at all, no self-implying set).
Peelings: uniform (as the study's random peeling), and adversarial: every knot the others imply, with a least set of
knots implying it, is kept until nothing else can be removed (to leave the implied knots as the only removable ends).
Usage: peel_ref.py NAME SIZE RUNS OUT.json
"""
from collections import defaultdict
from pathlib import Path
import json
import random
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from loc_ref import load, prefix  # noqa: E402
from pysat.solvers import Solver  # noqa: E402


def pairs_of(k):
    a, b, c = k
    return ((a, b), (a, c), (b, c))


class Sel:
    """One solver, a selector per knot: knot j holds when its selector is false."""

    def __init__(self, knots):
        self.knots = knots
        n = max(v for k in knots for v in k) + 1
        self.s = Solver(name='glucose4')
        self.x = {}
        for j, (a, b, c) in enumerate(knots):
            x = n + 1 + j
            self.x[j] = x
            self.s.add_clause([a + 1, b + 1, c + 1, x]); self.s.add_clause([-(a + 1), -(b + 1), -(c + 1), x])

    def implies(self, on, j):
        """Do the knots `on` (indices) imply knot j?"""
        a, b, c = self.knots[j]
        on = set(on)
        ass = [(-x if i in on else x) for i, x in self.x.items()] + [-(a + 1), -(b + 1), -(c + 1)]
        return not self.s.solve(assumptions=ass)


def cut_knots(U, knots):
    """Knots of U whose removal disconnects the pair graph on U (articulation points), iterative Tarjan."""
    by_pair = defaultdict(list)
    for j in U:
        for p in pairs_of(knots[j]):
            by_pair[p].append(j)
    adj = {j: set() for j in U}
    for p, js in by_pair.items():
        for i in js:
            for j in js:
                if i != j:
                    adj[i].add(j)
    disc, low, cut = {}, {}, set()
    t = 0
    for root in U:
        if root in disc:
            continue
        disc[root] = low[root] = t; t += 1
        children = 0
        stack = [(root, None, iter(adj[root]))]
        while stack:
            v, parent, it = stack[-1]
            nxt = next(it, None)
            if nxt is None:
                stack.pop()
                if parent is not None:
                    low[parent] = min(low[parent], low[v])
                    if stack[-1][1] is not None and low[v] >= disc[parent]:
                        cut.add(parent)
                continue
            if nxt == parent:
                continue
            if nxt in disc:
                low[v] = min(low[v], disc[nxt])
            else:
                disc[nxt] = low[nxt] = t; t += 1
                if v == root:
                    children += 1
                stack.append((nxt, v, iter(adj[nxt])))
        if children > 1:
            cut.add(root)
    return cut, len(disc) == len(U) or True


def joined(U, knots):
    U = list(U)
    by_pair = defaultdict(list)
    for j in U:
        for p in pairs_of(knots[j]):
            by_pair[p].append(j)
    seen = {U[0]}; stack = [U[0]]
    while stack:
        i = stack.pop()
        for p in pairs_of(knots[i]):
            for j in by_pair[p]:
                if j not in seen:
                    seen.add(j); stack.append(j)
    return len(seen) == len(U)


def least_implying(S, j, all_idx, rng):
    D = [i for i in all_idx if i != j]
    order = D[:]
    rng.shuffle(order)
    Dset = set(D)
    for i in order:
        Dset.discard(i)
        if not S.implies(Dset, j):
            Dset.add(i)
    return Dset


def peel(S, knots, red0, rng, protect=frozenset()):
    U = set(range(len(knots)))
    red = set(red0)
    steps = 0
    while len(U) > 1:
        cut, _ = cut_knots(sorted(U), knots)
        cands = [j for j in U if j not in red and j not in cut]
        if not cands:
            return sorted(U), steps
        free = [j for j in cands if j not in protect]
        pick = rng.choice(free if free else cands)
        U.discard(pick)
        steps += 1
        red = {r for r in red if r in U and S.implies(U - {r}, r)}
    return sorted(U), steps


def main():
    name, size, runs, outp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    knots = prefix(load(name), size)
    S = Sel(knots)
    idx = list(range(len(knots)))
    t0 = time.time()
    red = [j for j in idx if S.implies(set(idx) - {j}, j)]
    rng = random.Random(size * 1000 + int(name.split('_')[1]) % 1000)
    D = {r: least_implying(S, r, idx, rng) for r in red}
    protect = frozenset(red) | frozenset(i for d in D.values() for i in d)
    rec = {'name': name, 'size': size, 'knots': len(knots), 'redundant': len(red),
           'least_implying_sizes': sorted(len(d) for d in D.values()), 'protected': len(protect), 'runs': []}
    for r in range(runs):
        kind = 'uniform' if r % 2 == 0 else 'adversarial'
        U, steps = peel(S, knots, red, rng, protect if kind == 'adversarial' else frozenset())
        rec['runs'].append({'kind': kind, 'stuck_at': len(U), 'steps': steps,
                            'stuck_knots': [knots[j] for j in U] if len(U) > 1 else None})
        print(name, kind, 'stuck_at', len(U), round(time.time() - t0, 1), flush=True)
    rec['seconds'] = round(time.time() - t0, 1)
    Path(outp).write_text(json.dumps(rec) + '\n')


if __name__ == '__main__':
    main()
