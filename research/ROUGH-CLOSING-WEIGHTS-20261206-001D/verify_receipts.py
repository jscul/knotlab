"""Read every published native failure from the named pairs, using an independent matrix."""
import gzip
import json
from collections import Counter
from hashlib import sha256
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import shortest_path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ID = 'ROUGH-CLOSING-WEIGHTS-20261206-001D'
FAMILY = ID + '-E001_cross_routes'
OUT = ROOT / 'artifacts' / ID / FAMILY
PREV = HERE.parent / 'ROUGH-JOINS-AND-CLOSINGS-20261206-001D' / 'native'


def read(path):
    with (gzip.open(path, 'rt') if path.suffix == '.gz' else path.open()) as file:
        return json.load(file)


def file_sha(path):
    return sha256(path.read_bytes()).hexdigest()


def independent_matrix(base):
    """Read the seed and births in chronological order; reverse costs are physical arcs."""
    color = dict(zip(sorted(base[0]), range(3)))
    adjacency = np.zeros((80, 80), dtype=np.int16)
    for row in base:
        unknown = [i for i in row if i not in color]
        if unknown:
            assert len(unknown) == 1
            color[unknown[0]] = 3 - sum(color[i] for i in row if i in color)
        assert {color[i] for i in row} == {0, 1, 2}
        for a, b in combinations(row, 2):
            adjacency[a, b] = (color[b] - color[a]) % 3
            adjacency[b, a] = (color[a] - color[b]) % 3
    return [color[i] for i in range(80)], csr_matrix(adjacency)


def inspect(tape):
    receipt = read(OUT / f'tape_{tape:02d}.json.gz')
    pair_path, bank_path = (PREV / f'{tag}_{tape:02d}.json.gz' for tag in ('pairs', 'bank'))
    assert (file_sha(pair_path), file_sha(bank_path)) == (receipt['prior_pairs_sha256'], receipt['prior_role_sha256'])
    old, bank = read(pair_path), read(bank_path)
    colors, graph = independent_matrix(bank['base'])
    assert colors == receipt['colors_by_physical_name']
    dist = shortest_path(graph, directed=True, method='FW')
    matrices = {}
    panels = list(map(set, receipt['parent_panels']))
    split = receipt['panels_in_ordered_splits_and_shared_name_and_directed_failures']
    counts = Counter()
    for a, b, x, fails in split:
        left, right = panels[a], panels[b]
        assert left & right == {x}
        if x not in matrices:
            keep = [i for i in range(80) if i != x]
            avoiding = np.full((80, 80), np.inf)
            avoiding[np.ix_(keep, keep)] = shortest_path(graph[keep, :][:, keep], directed=True, method='FW')
            matrices[x] = avoiding
        for i, failure in enumerate(fails):
            assert failure is not None
            u, v, d, through = failure
            first, second = (left, right) if i % 2 == 0 else (right, left)
            assert u != x and v != x and u in first and v in second
            assert d == dist[u, v] and through == dist[u, x] + dist[x, v]
            if i < 2:
                assert d < through
            else:
                assert matrices[x][u, v] == d
            counts['recorded_directed_failure_witnesses'] += 1
    for pins, cycle, cost in receipt['signed_cores']:
        assert len(set(cycle)) == len(cycle) and set(cycle) <= {i for i, _ in pins}
        assert sum(dist[u, v] for u, v in zip(cycle, [*cycle[1:], cycle[0]])) == cost <= 3 * (len(cycle) - 2)
    identities = {tuple(p): {v for v, _ in item['proof']['signed_original_pins']}
                  for label in ('old_roles', 'new_roles') for item in bank.pop(label) for p in [item['proof']['physical_variant_indices']]}
    for r, old_r in zip(receipt['physical_rows'], old['eligible_rows'], strict=True):
        rank, left, right, ix, i, c, aligned, _ = r
        assert (rank, left, right, ix, aligned) == (old_r[0], old_r[2], old_r[3], old_r[5], old_r[7])
        a,b,x,_ = split[i]
        assert identities[tuple(left)] == panels[a] and identities[tuple(right)] == panels[b] and x == old_r[4]
        assert old['projection_results'][ix]['forbidden_pins'] == receipt['signed_cores'][c][0]
        counts['ordered_physical_receipts_bound'] += 1
    return counts


if __name__ == '__main__':
    audit = {tape: inspect(tape) for tape in range(4)}
    totals = {}
    individual = [read(OUT / f'summary_{tape:02d}.json') for tape in range(4)]
    for name, value in individual[0].items():
        if type(value) == int and name != 'tape':
            totals[name] = sum(r[name] for r in individual)
    hashes = {str(p.relative_to(ROOT)): file_sha(p) for p in
              sorted([OUT/'controls.json', *OUT.glob('tape_??.json.gz'), *OUT.glob('summary_??.json')])}
    result = {'independent_check': 'Reconstruct classes from births. Recompute intact and deleted directed costs by Floyd-Warshall. Read every published counterexample, cycle and original signed record.',
              'cells': audit, 'sums_within_roster_identities': totals, 'receipts_sha256': hashes}
    (OUT / 'checks.json').write_text(json.dumps(result, indent=2, sort_keys=True) + '\n')
    print('physical rows',sum(c['ordered_physical_receipts_bound'] for c in audit.values()),
          'directed failure certificates',sum(c['recorded_directed_failure_witnesses'] for c in audit.values()))
