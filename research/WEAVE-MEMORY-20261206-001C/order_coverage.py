"""Check the ring-40 translation argument, local action stabilizers, and the source order separately."""
from argparse import ArgumentParser
from collections import Counter
from itertools import combinations
import json
from pathlib import Path

import networkx as nx
from networkx.algorithms.isomorphism import GraphMatcher, categorical_node_match

from spiral import neighborhood_offsets, spiral_cells

HERE = Path(__file__).resolve().parent
BASE_RING = 40
MARGIN = 16
WINDOW = 7


def rank(p):
    x, y = p
    ring = max(abs(x), abs(y))
    if ring == 0:
        return 0, 0, 0
    if x == ring and y > -ring:
        return ring, 0, y
    if y == ring:
        return ring, 1, -x
    if x == -ring:
        return ring, 2, -y
    return ring, 3, x


def representative(h):
    x, y = h
    ring = max(abs(x), abs(y))
    if ring - min(abs(x), abs(y)) < MARGIN:
        shrink = ring - BASE_RING
        return (x - (shrink if x > 0 else -shrink), y - (shrink if y > 0 else -shrink)), 'near corner'
    if abs(x) == ring:
        return ((BASE_RING if x > 0 else -BASE_RING), 0), 'side interior'
    return (0, (BASE_RING if y > 0 else -BASE_RING)), 'side interior'


def verify_ring(ring, cells):
    assert ring > BASE_RING
    used = set()
    kinds = Counter()
    translates = []
    offsets = neighborhood_offsets(WINDOW)
    for h in cells[(2 * ring - 1) ** 2:(2 * ring + 1) ** 2]:
        a, region = representative(h)
        assert rank(a)[0] == BASE_RING
        used.add(a)
        kinds[region] += 1
        def order_at(head):
            return sorted(offsets, key=lambda q: rank((head[0] + q[0], head[1] + q[1])))
        assert order_at(a) == order_at(h)
        translates.append(a)
    assert len(translates) == 8 * ring
    return {'source_ring': ring, 'heads_checked': len(translates), 'region_counts': kinds,
            'distinct_ring_40_representatives': len(used)}


def graph_of(row):
    graph = nx.Graph()
    for x, y, tag in row['view']:
        graph.add_node((x, y), tag=tag, root=(x, y) == (0, 0))
    for x, y in graph:
        for dx, dy in ((1, 0), (0, 1)):
            if (x + dx, y + dy) in graph:
                graph.add_edge((x, y), (x + dx, y + dy))
    return graph


def check_table(rows):
    same = categorical_node_match(['tag', 'root'], [None, None])
    graphs = [graph_of(row) for row in rows]
    for one, two in combinations(graphs, 2):
        assert not GraphMatcher(one, two, node_match=same).is_isomorphic()
    stabilizers = []
    for row, graph in zip(rows, graphs):
        extra = row['extra_target']
        assert row['birth_label'] == 1 + (extra is not None)
        count = 0
        for bijection in GraphMatcher(graph, graph, node_match=same).isomorphisms_iter():
            assert bijection[(0, 0)] == (0, 0)
            if extra is not None:
                assert bijection[tuple(extra)] == tuple(extra)
            count += 1
        assert count >= 1
        stabilizers.append(count)
    return {'distinct_rows': len(rows), 'rows_with_an_extra_old_target': sum(row['extra_target'] is not None for row in rows),
            'automorphisms_checked_over_all_rows': sum(stabilizers),
            'maximum_automorphisms_in_a_row': max(stabilizers), 'all_required_targets_fixed': True}


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    rings = [41, 80]
    cells = spiral_cells(max(rings) + WINDOW + 1)
    assert sorted(cells, key=rank) == cells and len(set(cells)) == len(cells)
    table = json.loads((HERE / 'structural.json').read_text())['local_actions']
    result = {'representative_ring': BASE_RING, 'near_corner_margin': MARGIN,
              'comparison_radius_from_newest_site': WINDOW, 'archive_order_rings_checked': max(rings) + WINDOW + 1,
              'ring_checks': [verify_ring(r, cells) for r in rings], 'independent_table_check': check_table(table)}
    if args.output:
        args.output.write_text(json.dumps(result, indent=2) + '\n')
    print(result)
