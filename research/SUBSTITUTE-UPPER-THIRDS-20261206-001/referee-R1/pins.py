"""Claim 4: names held by original pins on the author's saved A461 runs, recomputed with own code.

Complete original inputs U are drawn by a random greedy assignment: visit the originals in a random
order, try a random value for each and keep it if the stage stays satisfiable, else the other value.
This honours the random choices whatever the solver's phase handling. For comparison a second
sampler uses Minisat with random phases (set_phases). At each U every upper-born name is tested
for both values by SAT; a name is held at U when only one value is possible.
Run from the repository root under a memory cap:
  prlimit --as=8589934592 -- .venv/bin/python -B research/SUBSTITUTE-UPPER-THIRDS-20261206-001/referee-R1/pins.py RUN.json --at 1000 3000
"""
from argparse import ArgumentParser
from pathlib import Path
from time import perf_counter
import json
import random

from pysat.solvers import Solver

import nae


def greedy_input(s, V, rng):
    order = list(range(V))
    rng.shuffle(order)
    fixed = []
    for v in order:
        lit = (v + 1) if rng.random() < 0.5 else -(v + 1)
        if s.solve(assumptions=fixed + [lit]):
            fixed.append(lit)
        else:
            fixed.append(-lit)
    assert s.solve(assumptions=fixed)
    return sorted(fixed, key=abs)


def phase_input(s, V, n, rng):
    s.set_phases([(v + 1) if rng.random() < 0.5 else -(v + 1) for v in range(n)])
    assert s.solve()
    return s.get_model()[:V]


def held_at(s, U, V, n):
    assert s.solve(assumptions=U)
    ref = s.get_model()
    free = set()
    held = set()
    for z in range(V, n):
        if z in free:
            continue
        if s.solve(assumptions=U + [-ref[z]]):
            m = s.get_model()
            free |= {v for v in range(V, n) if m[v] != ref[v]}
        else:
            held.add(z)
    return held


def count_inputs(knots, V, cap):
    """Distinct complete original inputs, enumerated with blocking clauses up to cap."""
    with Solver(name='g4', bootstrap_with=nae.clauses(knots)) as s:
        k = 0
        while k < cap and s.solve():
            m = s.get_model()[:V]
            s.add_clause([-l for l in m])
            k += 1
    return k


def checkpoint(base, accepted, k, V, samples, seed):
    knots = list(base) + accepted[:k]
    n = max(max(t) for t in knots) + 1
    t0 = perf_counter()
    rng = random.Random(seed * 1000 + k)
    res = {'births': k, 'n': n, 'grown': n - V}
    for label, sampler in (('greedy', 'greedy'), ('minisat_phases', 'phase')):
        with Solver(name='m22', bootstrap_with=nae.clauses(knots)) as s:
            inputs = [greedy_input(s, V, rng) if sampler == 'greedy' else phase_input(s, V, n, rng) for _ in range(samples)]
        with Solver(name='g4', bootstrap_with=nae.clauses(knots)) as s:
            per = [held_at(s, U, V, n) for U in inputs]
        union = set().union(*per)
        counts = [len(h) for h in per]
        res[label] = {'distinct_inputs': len({tuple(U) for U in inputs}),
                      'held_per_input_mean_share': round(sum(counts) / len(counts) / (n - V), 4),
                      'held_per_input_min': min(counts), 'held_per_input_max': max(counts),
                      'held_at_some_input': len(union), 'held_at_some_input_share': round(len(union) / (n - V), 4),
                      'held_at_best_single_input_share': round(max(counts) / (n - V), 4)}
    res['distinct_complete_inputs_up_to_64'] = count_inputs(knots, V, 64)
    res['seconds'] = round(perf_counter() - t0, 1)
    return res


def main():
    p = ArgumentParser()
    p.add_argument('run')
    p.add_argument('--at', type=int, nargs='+', required=True)
    p.add_argument('--samples', type=int, default=24)
    a = p.parse_args()
    d = json.loads(Path(a.run).read_text())
    V = d['lower']
    base47, _, base139, _ = nae.lowers()
    base = [tuple(sorted(k)) for k in (base47 if V == 47 else base139)]
    accepted = [tuple(t) for t, _ in d['accepted']]
    rows = []
    for k in a.at:
        r = checkpoint(base, accepted, k, V, a.samples, d['seed'])
        print(json.dumps(r), flush=True)
        rows.append(r)
    out = nae.HERE / f"pins_{Path(a.run).stem}.json"
    out.write_text(json.dumps({'run': a.run, 'samples': a.samples, 'rows': rows}, indent=1) + '\n')


if __name__ == '__main__':
    main()
