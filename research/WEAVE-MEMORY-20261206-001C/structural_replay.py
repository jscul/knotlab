"""Check every enabled move and publish a finite local table for the two-valued square surrogate."""
import argparse
from functools import lru_cache
import json
from pathlib import Path
from time import perf_counter

import networkx as nx

from spiral import Catalogue, OFFSETS, isomorphism, local_view, neighborhood_offsets, spiral_cells


def neighbors(p):
    x, y = p
    return {(x + dx, y + dy) for dx, dy in OFFSETS}


def stages(turns):
    cells = spiral_cells(turns + 1)
    board = set()
    tags = {}
    for i, head in enumerate(cells[:(2 * turns + 1) ** 2]):
        tags[head] = len(neighbors(head) & board) if board else 2
        board.add(head)
        child = cells[i + 1]
        targets = neighbors(child) & board
        assert head in targets and len(targets) in (1, 2)
        extra = next(iter(targets - {head}), None)
        yield i + 1, board, tags, head, child, extra, len(targets)


def rooted_table(turns):
    catalog = Catalogue()
    for count, board, tags, head, child, extra, birth_label in stages(turns):
        view = local_view(head, board, tags, 3)
        target = (extra[0] - head[0], extra[1] - head[1]) if extra is not None else None
        catalog.read(view, count, head, True, target, birth_label)
    assert not catalog.ambiguous and all(len(marks) == 1 for marks in catalog.head_actions.values())
    return catalog


def marked_extension(board, tags, site, extra, child_tag):
    """Preserve action site, any second target and the new vertex as well as all old colors."""
    graph = nx.Graph()
    for p in board:
        graph.add_node(p, kind=(tags[p], int(p == site), int(p == extra), 0))
        for q in neighbors(p) & board:
            graph.add_edge(p, q)
    graph.add_node('newborn', kind=(child_tag, 0, 0, 1))
    graph.add_edge('newborn', site)
    if extra is not None:
        graph.add_edge('newborn', extra)
    return graph


def replay(turns):
    catalog = rooted_table(turns)
    # The published rows are abstract rooted graphs. Relative coordinates only encode adjacency here.
    forms = [dict(view=row['view'], extra_target=row['additional_old_target'], birth_label=row['new_label'])
             for row in catalog.heads.values()]

    @lru_cache(maxsize=None)
    def act(view):
        cls = catalog.classify(view)
        if cls not in catalog.heads:
            return None
        row = catalog.heads[cls]
        extra = row['additional_old_target']
        if extra is not None:
            match = isomorphism(row['view'], view)
            extra = match[extra]
        return extra, row['new_label']

    enabled = {}
    extra_moves = []
    site_count = {}
    for count, board, tags, head, child, required_extra, child_tag in stages(turns):
        # Every site whose readout can change lies in this finite set. Initially there are no sites.
        for dx, dy in neighborhood_offsets(3):
            site = (head[0] + dx, head[1] + dy)
            if site not in board:
                continue
            action = act(local_view(site, board, tags, 3))
            if action is None:
                enabled.pop(site, None)
            else:
                offset, label = action
                extra = None if offset is None else (site[0] + offset[0], site[1] + offset[1])
                enabled[site] = (extra, label)
        assert enabled[head] == (required_extra, child_tag)
        site_count[len(enabled)] = site_count.get(len(enabled), 0) + 1
        for site, (extra, tag) in enabled.items():
            if site == head:
                continue
            actual = marked_extension(board, tags, site, extra, tag)
            required = marked_extension(board, tags, head, required_extra, child_tag)
            bijection = nx.vf2pp_isomorphism(actual, required, node_label='kind')
            assert bijection is not None
            extra_moves.append({'prefix_places': count, 'site': site, 'historical_head': head,
                                'extra_target': extra, 'birth_label': tag,
                                'whole_prefix_bijection': [[p, bijection[p]] for p in sorted(board)]})
    assert site_count == {1: (2 * turns + 1) ** 2 - 1, 2: 1}
    assert len(extra_moves) == 1 and extra_moves[0]['prefix_places'] == 4
    return {'seed': 2, 'radius': 3, 'prefixes': (2 * turns + 1) ** 2,
            'prefix_counts_by_number_of_enabled_sites': site_count, 'extra_moves': extra_moves,
            'local_action_classes': len(forms), 'local_actions': forms}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--turns', type=int, default=40)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    start = perf_counter()
    result = replay(args.turns)
    result['seconds'] = round(perf_counter() - start, 4)
    if args.output:
        args.output.write_text(json.dumps(result, separators=(',', ':')) + '\n')
    print({key: value for key, value in result.items() if key != 'local_actions'})
