"""Names held by original pins on a simulated A461 upper.

At a checkpoint rebuild the stage (lower plus the first k accepted upper knots). Draw complete
original inputs U from allowed states of the whole stage (random-phase Glucose solutions, repeats blocked), and for
each U find every grown name whose value is the same in all allowed states extending U (the
backbone at U). A name counts as pinned if it is pinned at some sampled U, so the count is a lower
bound on the names pinned at some complete original. Also count held pairs touching pinned names.
"""
from argparse import ArgumentParser
from pathlib import Path
import json
import random

from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent


def clauses(knots):
    out = []
    for a, b, c in knots:
        out.append([a + 1, b + 1, c + 1])
        out.append([-(a + 1), -(b + 1), -(c + 1)])
    return out


def checkpoint(base, accepted, k, V, samples, rng):
    knots = list(base) + accepted[:k]
    n = max(max(t) for t in knots) + 1
    pinned = set()
    per_sample = []
    inputs = []
    with Solver(name='g4', bootstrap_with=clauses(knots)) as g:
        # Glucose honours random phases; CaDiCaL ignores them and repeats one input.
        # A repeated input is blocked and redrawn, so the 24 inputs are distinct (the referee found
        # one checkpoint where Glucose returned the same input 24 times).
        while len(inputs) < samples:
            g.set_phases([(v + 1) if rng.random() < 0.5 else -(v + 1) for v in range(n)])
            assert g.solve()
            U = [x for x in g.get_model()[:V]]
            if U in inputs:
                g.add_clause([-x for x in U])
                continue
            inputs.append(U)
    distinct = len({tuple(U) for U in inputs})
    with Solver(name='cd19', bootstrap_with=clauses(knots)) as s:
        for U in inputs:
            assert s.solve(assumptions=U)
            ref = s.get_model()[:n]
            free = set()
            here = 0
            for z in range(V, n):
                if z in free:
                    continue
                if s.solve(assumptions=U + [-ref[z]]):
                    mm = s.get_model()
                    free |= {v for v in range(V, n) if mm[v] != ref[v]}
                else:
                    pinned.add(z)
                    here += 1
            per_sample.append(here)
    pairs = set()
    for a, b, c in knots:
        pairs |= {(a, b), (a, c), (b, c)}
    region = pinned | set(range(V))
    touching = sum(1 for a, b in pairs if a in pinned or b in pinned)
    touching_region = sum(1 for a, b in pairs if a in region or b in region)
    return {'births': k, 'n': n, 'P': len(pairs), 'pinned_grown': len(pinned),
            'pinned_per_sample_mean': round(sum(per_sample) / len(per_sample), 2), 'grown': n - V,
            'distinct_inputs': distinct, 'pinned_per_sample_min': min(per_sample), 'pinned_per_sample_max': max(per_sample),
            'pairs_touching_pinned_grown': touching, 'pairs_touching_originals_or_pinned': touching_region}


def main():
    p = ArgumentParser()
    p.add_argument('run')
    p.add_argument('--samples', type=int, default=24)
    p.add_argument('--at', type=int, nargs='+', default=[250, 500, 1000, 2000, 3000])
    a = p.parse_args()
    d = json.loads(Path(a.run).read_text())
    V = d['lower']
    sys_path_lower = __import__('sim').lower
    base = sys_path_lower(V)
    accepted = [tuple(t) for t, _ in d['accepted']]
    rng = random.Random(7)
    rows = [checkpoint(base, accepted, k, V, a.samples, rng) for k in a.at if k <= len(accepted)]
    out = Path(a.run).with_name(Path(a.run).stem + '_pins.json')
    out.write_text(json.dumps({'run': Path(a.run).name, 'samples': a.samples, 'rows': rows}, indent=1) + '\n')
    for r in rows:
        print(r)


if __name__ == '__main__':
    main()
