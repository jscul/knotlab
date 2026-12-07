"""Full-assignment witnesses, independently solved projections and minimal supports."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, product
from math import comb
from pathlib import Path
from random import Random
import subprocess
import sys

import numpy as np
from pysat.solvers import Solver

from balls import Roster, distances, keyrank

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'experiments/BOND-METRIC-20261118-001B/BOND-METRIC-20261118-001B-E001_triangles'))
sys.path.insert(0, str(ROOT / 'tools'))
import metriclib
from knotlab.relations import Relation
from knotlab.space import bonds as canonical_bonds


def knotlab_receipt(knots=None, focus=(0,1,2)):
    import json, os
    rows = [(0,1,2)] if knots is None else knots
    vnames = {i:chr(65+i) for t in rows for i in t}
    clauses = [' '.join(prefix+vnames[i] for i in t) for t in rows for prefix in ('', '~')]
    a,b,c = (vnames[i] for i in focus)
    hidden = [vnames[i] for i in sorted(vnames) if i not in focus]
    cmd = [sys.executable, '-B', '-m', 'knotlab', 'check', '--cnf', ';'.join(clauses),
           '--loops', a, b, '--contact', c, '--witnesses', *hidden, '--json']
    p = subprocess.run(cmd, cwd=ROOT, env={**os.environ, 'PYTHONPATH': str(ROOT/'tools')},
                       check=True, capture_output=True, text=True)
    out = json.loads(p.stdout)
    written = tuple(sorted(focus)) in [tuple(t) for t in rows]
    assert out['is_knot'] == written and len(out['allowed']) == (6 if written else 8)
    return {'arguments': cmd[2:], 'output': out}


def clipped_bonds(roster, root):
    """True bond radii 0..3 from the whole roster via directed walks of length six."""
    colors, graph = roster.colors, roster.graph
    def halves(direction):
        by_end = defaultdict(list)
        def walk(path):
            if len(path) == 4:
                by_end[path[-1]].append(path)
                return
            v = path[-1]
            for w in graph[v]:
                if (colors[w]-colors[v]) % 3 == direction:
                    walk((*path, w))
        walk((root,))
        return by_end
    forwards = halves(1)
    backwards = halves(2)
    cycles = sum(len(half)*len(backwards[end]) for end, half in forwards.items())
    # The root is fixed. Repeat visits in the witnessing walk are permitted.
    # Each time subset selects four distinct support members in their cyclic order.
    supports = set()
    for end, paths in forwards.items():
        for first in paths:
            for other in backwards[end]:
                closed = first + other[-2:0:-1]
                candidates = sorted(set(closed) - {root})
                for triple in combinations(candidates, 3):
                    if triple in roster.written:
                        continue
                    if any(tuple(sorted((root, a, b))) in roster.written for a, b in combinations(triple, 2)):
                        continue
                    supports.add(tuple(sorted((*triple, root))))
    radius2 = graph[root] | {root}
    radius3 = set(radius2)
    for support in supports:
        radius3.update(support)
    step2 = set(radius2).union(*(graph[v] for v in graph[root]))
    return {'radius2': sorted(radius2), 'radius3': sorted(radius3), 'four_supports': sorted(supports),
            'bond3_outside_step2': sorted(radius3 - step2), 'step2_outside_bond3': sorted(step2 - radius3),
            'directed_closed_walks6': cycles}


def first_prefix(knots, target):
    names = set()
    for stop, row in enumerate(knots, 1):
        names.update(row)
        if len(names) == target:
            return knots[:stop]
    return None


def small_bonds(knots, n, crosscheck_canonical=False):
    roster = Roster(knots)
    assert len(roster.graph) == n
    states = metriclib.states(n, [(metriclib.NAE, t) for t in roster.knots])
    free = metriclib.free_table(n, states)
    masks = [int(m) for m in metriclib.bonds(n, free)]
    assert all(m.bit_count() >= 3 for m in masks)
    supports = sorted(tuple(i for i in range(n) if (m >> i)&1) for m in masks)
    if crosscheck_canonical:
        names = tuple(str(i) for i in range(n))
        rel = Relation(names, frozenset(tuple((int(state)>>i)&1 for i in range(n)) for state in states))
        check = sorted(tuple(sorted(map(int, s))) for s in canonical_bonds(rel))
        assert check == supports
    matrix = [[None]*n for _ in range(n)]
    for i in range(n):
        matrix[i][i] = 0
    for s in supports:
        for i, j in combinations(s, 2):
            if matrix[i][j] is None or matrix[i][j] > len(s)-1:
                matrix[i][j] = matrix[j][i] = len(s)-1
    true_words = []
    for i,j,k in combinations(range(n), 3):
        pat = ((states>>i)&1) | (((states>>j)&1)<<1) | (((states>>k)&1)<<2)
        mask = sum(1 << int(w) for w in np.unique(pat))
        assert mask == (126 if (i,j,k) in roster.written else 255)
        true_words.append(mask)
    profiles = []
    for i in range(n):
        clipped = clipped_bonds(roster, i)
        assert clipped['four_supports'] == [s for s in supports if len(s) == 4 and i in s]
        for radius in (2, 3):
            assert clipped[f'radius{radius}'] == [j for j,v in enumerate(matrix[i]) if v is not None and v <= radius]
        step = distances(roster.graph, [i])
        profiles.append({'root': i, 'step_balls': [sum(d <= r for d in step) for r in range(n)],
                         'bond_balls': [sum(d is not None and d <= r for d in matrix[i]) for r in range(n)],
                         'unbonded': matrix[i].count(None)})
    return {'knots': len(knots), 'names': n, 'truth_assignments_examined': 2**n,'allowed': len(states),
            'triple_order': 'lexicographic, bits for words 000..111 with the first member at bit 0',
            'ternary_word_masks': true_words, 'canonical_full_supports_match': crosscheck_canonical,
            'clipped_radius3_full_supports_match': True, 'minimal_supports': supports,
            'minimal_support_sizes': dict(sorted(Counter(map(len, supports)).items())),
            'bond_distance': matrix, 'balls_by_root': profiles}


def pressure_control():
    # Four cyclic knots at the central name. The all-radius theorem for six
    # or more closed holdings does not cover this simply connected input.
    knots = [(0,1,2),(0,2,3),(0,3,4),(0,4,1)]
    return small_bonds(knots, 5, True)


def choose_triples(roster, seed, size):
    rng = Random(int.from_bytes(keyrank(seed, 'nerve-words', size), 'big'))
    written = [roster.knots[i] for i in sorted(rng.sample(range(len(roster.knots)),12))]
    # Near means two co-knotted and one unheld pair (exactly a two-step wedge).
    # Deterministic rejection sample: middle uniform by name, the two ends
    # uniform among neighbours. This separately weighted class is labelled.
    near = set()
    n = len(roster.graph)
    for _ in range(10000):
        v = rng.randrange(n)
        a, b = rng.sample(sorted(roster.graph[v]), 2)
        if a not in roster.graph[b]:
            near.add(tuple(sorted((a, v, b))))
        if len(near) == 12:
            break
    assert len(near) == 12
    any_unwritten = set()
    while len(any_unwritten) < 12:
        t = tuple(sorted(rng.sample(range(n), 3)))
        if t not in roster.written:
            any_unwritten.add(t)
    return {'written': written, 'near_unwritten': sorted(near), 'uniform_unwritten': sorted(any_unwritten)}


def witness(roster, t, word):
    """An independent full assignment for each allowed ternary projection."""
    by_colour = defaultdict(list)
    for v, bit in zip(t, word):
        by_colour[roster.colors[v]].append((v, bit))
    if len(by_colour) < 3:
        free = max(by_colour, key=lambda c: len(by_colour[c]))
        fixed = sorted({0, 1, 2} - {free})
        present = next((c for c in fixed if c in by_colour), fixed[0])
        bit = by_colour[present][0][1] if present in by_colour else 0
        others = next(c for c in fixed if c != present)
        bases = {free: 0, present: bit, others: 1-bit}
        overrides = dict(by_colour[free])
    elif len(set(word)) > 1:
        bases = {c: values[0][1] for c,values in by_colour.items()}
        overrides = {}
    else:
        if t in roster.written:
            return None
        a,b = next((a,b) for a,b in combinations(t,2) if a not in roster.graph[b])
        target = word[0]
        bases = {c: int(target) if c not in (roster.colors[a],roster.colors[b]) else 1-int(target) for c in range(3)}
        overrides = {a:target,b:target}
    values = bytearray(bases[c] for c in roster.colors)
    for v,b in overrides.items():
        values[v] = b
    return values


def full_satisfies(knots_array, model, t, word):
    # Check each written row independently of the SAT solver and witness builder.
    values = np.frombuffer(model, dtype=np.uint8)
    a, b, c = (values[knots_array[:,i]] for i in range(3))
    return not np.any((a==b)&(a==c)) and tuple(model[i] for i in t) == word


def sampled_words(roster, seed, size):
    queries = choose_triples(roster, seed, size)
    checked = {}
    knots_array = np.array(roster.knots, dtype=np.int32)
    counts = Counter()
    with Solver(name='g4') as solver:
        for t in roster.knots:
            pos = [v+1 for v in t]
            solver.add_clause(pos)
            solver.add_clause([-v for v in pos])
        for group, triples in queries.items():
            for t in triples:
                record = {'triple': t, 'stratum': group, 'queries': []}
                for word in product(range(2), range(2), (0,)):
                    # A solved word and its pointwise complement have identical
                    # satisfiability by the global NAE symmetry.
                    assumptions = [(v+1)*(1 if b else -1) for v,b in zip(t,word)]
                    solver.conf_budget(5000)
                    answer = solver.solve_limited(assumptions=assumptions)
                    sat_sha = None
                    if answer:
                        model = bytearray(int(v>0) for v in solver.get_model())
                        assert full_satisfies(knots_array,model,t,word)
                        sat_sha = sha256(model).hexdigest()
                    built = witness(roster,t,word)
                    if built is not None:
                        assert full_satisfies(knots_array,built,t,word)
                    if answer is not None:
                        assert answer == (built is not None)
                    key = 'inconclusive' if answer is None else ('sat' if answer else 'unsat')
                    counts[group+'_'+key] += 1
                    record['queries'].append({'word': ''.join(map(str,word)), 'complement_also': True,
                                              'sat': key, 'sat_model_sha256': sat_sha,
                                              'constructive_model_sha256': sha256(built).hexdigest() if built is not None else None})
                checked.setdefault(group,[]).append(record)
    return {'solver': 'PySAT g4, 5000 conflicts/query, reused incremental solver per snapshot',
            'counts': dict(sorted(counts.items())), 'triples': checked}
