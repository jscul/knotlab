"""Literal directed-route and Boolean all-word replay of the four issued rough dockets."""

import argparse
from collections import Counter
import gzip
from hashlib import sha256
from itertools import product, permutations
import json
from pathlib import Path

import numpy as np
from pysat.solvers import Minisat22

from small_controls import physical


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PREVIOUS = ROOT / 'research/ROUGH-JOINS-AND-CLOSINGS-20261206-001D/native'
TAPES = ROOT / 'research/ROUGH-WEAVE-20261206-001A/samples'
RESULTS = next((ROOT / 'artifacts/ROUGH-CLOSING-WEIGHTS-20261206-001D').glob('*E001*'))


def read(path):
    return json.loads(gzip.decompress(path.read_bytes()))


def costs(rows, colors):
    n = len(colors)
    matrix = np.full((n, n), 10_000, dtype=np.int16)
    for t in rows:
        for u, v in permutations(t, 2):
            matrix[u, v] = (colors[v] - colors[u]) % 3
    np.fill_diagonal(matrix, 0)
    return matrix


def floyd(initial, forbidden=None):
    d = initial.copy()
    for k in range(len(d)):
        if k != forbidden:
            np.minimum(d, d[:, k, None] + d[None, k, :], out=d)
    return d


def check(t):
    previous = read(PREVIOUS / f'pairs_{t:02d}.json.gz')
    source = read(PREVIOUS / f'bank_{t:02d}.json.gz')
    casefile = RESULTS / f'tape_{t:02d}.json.gz'
    target = read(casefile)
    whole = read(TAPES / f'seed_{t:02d}.json.gz')['knots']
    cut = next(i + 1 for i, row in enumerate(whole) if 79 in row)
    rows = whole[:cut]
    assert source.pop('base') == rows
    used = {tuple(k) for r in previous['eligible_rows'] for k in r[2:4]}
    role_axes = {}
    for group in ('old_roles', 'new_roles'):
        for rr in source.pop(group):
            proof = rr['proof']
            key = tuple(proof['physical_variant_indices'])
            if key in used:
                axes = tuple(v for v, _ in proof['signed_original_pins'])
                cuts = frozenset(f['lower_index'] for p in proof['parents'] for j in p['first_joins'] for f in j['feeds'])
                assert axes == tuple(sorted(set(axes))) and len(cuts) == 8
                role_axes[key] = (axes, cuts)
    del source, whole
    panels = [tuple(p) for p in target['parent_panels']]
    assert {q for q, _ in role_axes.values()} == set(panels) and len(panels) == len(set(panels))
    colors, _ = physical(tuple(map(tuple, rows)))
    assert [colors[i] for i in range(80)] == target['colors_by_physical_name']
    arcs = costs(rows, colors)
    d = floyd(arcs)
    sides = target['panels_in_ordered_splits_and_shared_name_and_directed_failures']
    without = {x: floyd(arcs, forbidden=x) for _, _, x, _ in sides}
    labels = ('weak_LR', 'weak_RL', 'strict_LR', 'strict_RL')
    bin_counts = Counter()
    individual = Counter()
    for li, ri, x, witnesses in sides:
        left, right = set(panels[li]), set(panels[ri])
        assert left & right == {x}
        left, right = sorted(left - {x}), sorted(right - {x})
        la, ra = np.ix_(left, right)
        via = d[:,x,None] + d[None,x,:]
        bits = []
        for endpoints, strictness, fail, label in zip(((la,ra),(ra,la),(la,ra),(ra,la)),
                (False, False, True, True), witnesses, labels, strict=True):
            out = without[x][endpoints] > d[endpoints] if strictness else d[endpoints] == via[endpoints]
            all_ok = bool(out.all())
            bits.append(all_ok)
            assert all_ok == (fail is None)
            individual[label + '_passes'] += int(out.sum())
            individual[label + '_tested'] += out.size
            if fail:
                u, v, direct, indirect = fail
                assert d[u,v] == direct and via[u,v] == indirect
                assert without[x][u,v] == direct if strictness else direct < indirect
        bin_counts[tuple(bits)] += 1
    clauses = [[s * (v+1) for v in row] for row in rows for s in (1,-1)]
    by_parent = 0
    with Minisat22(bootstrap_with=clauses) as solver:
        for p in panels:
            for signs in product((-1,1), repeat=len(p)):
                assert solver.solve(assumptions=[s*(v+1) for s,v in zip(signs,p,strict=True)])
                by_parent += 1
        for pins, cycle, reported in target['signed_cores']:
            assert set(cycle) == {v for v,_ in pins} and len(set(cycle)) == len(cycle)
            total = sum(d[a,b] for a,b in zip(cycle, cycle[1:]+cycle[:1], strict=True))
            assert total == reported and total <= 3*(len(cycle)-2)
            for flip in (0,1):
                assert not solver.solve(assumptions=[(v+1)*(1 if b^flip else -1) for v,b in pins])
    reasons = Counter()
    for old, issued in zip(previous['eligible_rows'], target['physical_rows'], strict=True):
        rank, _, a, b, x, pi = old[:6]
        rank2, aa, bb, pi2, index, core_id = issued[:6]
        assert (rank,a,b,pi) == (rank2,aa,bb,pi2)
        u, ca = role_axes[tuple(a)]
        v, cb = role_axes[tuple(b)]
        li, ri, xx, tests = sides[index]
        assert not ca & cb and (u,v,x) == (panels[li],panels[ri],xx)
        p = previous['projection_results'][pi]
        assert set(p['axes']) == set(u) | set(v) and p['forbidden_pins'] == target['signed_cores'][core_id][0]
        reasons[p['cause']] += 1
        assert all(fail is not None for fail in tests)
    assert all(n == 0 for n in target['summary']['directed_tests'].values())
    return {'tape':t, 'issued_sha256':sha256(casefile.read_bytes()).hexdigest(), 'parent_panels':len(panels),
            'full_parent_words_SAT_checked':by_parent,'signed_cores':len(target['signed_cores']),
            'physical_pairs':sum(reasons.values()),'exclusions':reasons,'distinct_ordered_splits':len(sides),
            'all_four_predicates_fail_on_all_splits':bin_counts == {(False,False,False,False):len(sides)},
            'individual_directed_private_comparisons_per_distinct_ordered_split':individual}


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--tape', type=int, action='append')
    options=parser.parse_args()
    print(json.dumps([check(t) for t in (options.tape or range(4))], indent=2))
