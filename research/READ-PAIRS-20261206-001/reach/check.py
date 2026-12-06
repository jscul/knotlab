"""Check a local payer interchange, its whole-state obstruction and its two unlabelled fresh continuations."""
from argparse import ArgumentParser
from collections import Counter, defaultdict, deque
from itertools import combinations
from hashlib import sha256
import json
from pathlib import Path
import sys
from time import perf_counter
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
NINE = HERE.parents[2] / 'research/WEAVE-MEMORY-20261206-001/nine_labels'
sys.path.insert(0, str(NINE))
import bootstrap
import replay


def get_stage(written, uniform):
    labels = dict.fromkeys((0, 1, 2), replay.ORIGIN)
    if not uniform:
        labels.update({1: replay.EAST, 2: replay.DIAGONAL})
    rows = {frozenset(labels)}
    table = replay.head_table()
    for count in range(1, written + 1):
        if uniform:
            offers, inc, roster = bootstrap.menu(labels, rows, table)
        else:
            inc = bootstrap.Incidences(labels, rows)
            roster = replay.Roster(labels, rows)
            offers, _, _ = roster.offers(table)
        if uniform and count <= 2:
            assert len(offers) == (3 if count == 1 else 2)
            chosen_payer = frozenset((0, 2) if count == 1 else (1, 2))
            move, = (action for action in offers if action.payer == chosen_payer)
        else:
            move, = offers
        if count == written:
            assert count == len(rows) == len(roster.rows)
            return labels, roster.labels, rows, move
        labels, rows, _ = bootstrap.write(move, labels, rows, inc)


def incidence(rows):
    counts = Counter()
    name_knots = Counter()
    graph = defaultdict(set)
    for knot in rows:
        name_knots.update(knot)
        for a, b in combinations(knot, 2):
            graph[a].add(b)
            graph[b].add(a)
            counts[frozenset((a, b))] += 1
    return graph, name_knots, counts


def drawing(graph, effective):
    steps = [replay.EAST, replay.NORTH, replay.DIAGONAL]
    steps += [replay.negative(step) for step in steps]
    lift = {replay.mod3(step): step for step in steps}
    assert len(lift) == 6
    point = {0: (0, 0)}
    todo = deque([0])
    while todo:
        u = todo.popleft()
        for v in graph[u]:
            difference = replay.mod3(replay.add(effective[v], replay.negative(effective[u])))
            found = replay.add(point[u], lift[difference])
            if v in point:
                assert point[v] == found
            else:
                point[v] = found
                todo.append(v)
    assert set(point) == set(graph) and len(set(point.values())) == len(point)
    return point


def local(rows, graph, payer, radius):
    depth = dict.fromkeys(payer, 0)
    todo = deque(payer)
    while todo:
        u = todo.popleft()
        if depth[u] == radius:
            continue
        for v in graph[u] - depth.keys():
            depth[v] = depth[u] + 1
            todo.append(v)
    return depth, {t for t in rows if t <= depth.keys()}


def boundary_walk(payer, degrees, pair_counts):
    boundary = defaultdict(set)
    for pair, held in pair_counts.items():
        if held == 1:
            u, v = pair
            boundary[u].add(v)
            boundary[v].add(u)
    assert all(len(options) == 2 for options in boundary.values())
    start, = (u for u in payer if degrees[u] == 2)
    second, = payer - {start}
    assert degrees[second] == 3
    trail = [start, second]
    while degrees[trail[-1]] == 3:
        other, = boundary[trail[-1]] - {trail[-2]}
        assert other not in trail
        trail.append(other)
    return trail


def physical_structure(rows, payer=()):
    names = sorted(set().union(*rows))
    assert names == list(range(len(names)))
    graph = [set() for _ in range(len(names) + len(rows))]
    colors = [1 if v in payer else 0 for v in names] + [2] * len(rows)
    for i, row in enumerate(sorted(tuple(sorted(t)) for t in rows), len(names)):
        for v in row:
            graph[i].add(v)
            graph[v].add(i)
    return graph, colors


def distinguish(one, two):
    """Give the first incidence-refinement iteration with different exact multiplicities."""
    graphs, colors = zip(one, two, strict=True)
    colors = list(colors)
    for iteration in range(1, len(graphs[0]) + 1):
        signatures = [[(old[i], tuple(sorted(old[j] for j in g[i]))) for i in range(len(g))]
                      for g, old in zip(graphs, colors, strict=True)]
        palette = {s: i for i, s in enumerate(sorted(set(signatures[0]) | set(signatures[1])))}
        colors = [[palette[s] for s in sig] for sig in signatures]
        left, right = map(Counter, colors)
        if left != right:
            c = min(c for c in left.keys() | right.keys() if left[c] != right[c])
            return {'first_unequal_iteration': iteration, 'signature_id': c,
                    'multiplicities': [left[c], right[c]]}
    raise AssertionError('No certified inequality from this incidence refinement')


def recover_added(rows):
    graph, degree, _ = incidence(rows)
    four, = (v for v, d in degree.items() if d == 4)
    new, = (v for v in graph[four] if degree[v] == 1)
    row, = (row for row in rows if new in row)
    return four, new, row - {new}



def unlabelled_link_check(rows):
    owners = defaultdict(list)
    for t in rows:
        for p in combinations(t, 2):
            owners[frozenset(p)].append(t)
    basis = SimpleNamespace(labels=set().union(*rows), rows=rows, pairs=owners)
    return replay.check_links(basis)


def all_fresh_successors(rows, payer, idle, point, name, new, pair_count):
    half_turn = {v: name[2 - x, 1 - y] for v, (x, y) in point.items()}
    def image(s):
        return frozenset(half_turn[v] for v in s)
    assert {image(t) for t in rows} == rows
    good = {payer, image(payer)}
    bad_same_view = {idle, image(idle)}
    assert len(good | bad_same_view) == 4
    _, degree, _ = incidence(rows)
    holders = {p for p, multiplicity in pair_count.items() if multiplicity == 1}
    assert {p for p in holders if sorted(degree[v] for v in p) == [2, 3]} == good | bad_same_view

    target = rows | {payer | {new}}
    _, target_degree, _ = incidence(target)
    deletion = []
    for v, count in sorted(target_degree.items()):
        if count != 1:
            continue
        old = {t for t in target if v not in t}
        _, old_degrees, _ = incidence(old)
        surviving_fours = sorted(u for u in old_degrees if old_degrees[u] == 4)
        assert (not surviving_fours) == (v == new)
        if v == new:
            assert old == rows
        deletion.append({'one_knot_name': v, 'four_knot_names_after_its_deletion': surviving_fours})
    assert len(deletion) == 3 and 4 not in degree.values()
    target_structure = physical_structure(target)
    # The two positive isomorphisms are literal: identity and the checked half-turn, each extended by new->new.
    rounds = Counter()
    hold_count = unlabelled_link_check(rows)
    for p in holders:
        candidate = rows | {p | {new}}
        assert unlabelled_link_check(candidate) == hold_count
        if p in good:
            continue
        proof = distinguish(target_structure, physical_structure(candidate))
        rounds[proof['first_unequal_iteration']] += 1
    assert sum(rounds.values()) == len(holders) - len(good)
    return {'singly_held_payers': len(holders), 'original_names_in_four_knots': [],
            'all_possible_deletions_of_a_one_knot_name_in_the_reference_child': deletion,
            'same_unlabelled_next_roster': sorted(sorted(pair) for pair in good),
            'other_payers_of_that_local_type': sorted(sorted(pair) for pair in bad_same_view),
            'other_fresh_successors_proved_different': sum(rounds.values()),
            'first_distinguishing_iterations_of_rejected_candidates': sorted(rounds.items()),
            'every_counterfactual_passing_link_cap_and_twofold_checks': True,
            'older_names_closed_at_six_before_and_after_each_fresh_write': hold_count}

def check(radius):
    k = max(2, (radius + 3) // 2)
    width, height = 2 * k, 2 * k - 1
    assert height >= radius + 1
    n_written = 2 * width * height
    uniform = get_stage(n_written, True)
    distinct = get_stage(n_written, False)
    stored, effective, rows, move = uniform
    other_stored, other_effective, other_rows, other_move = distinct
    assert (effective, rows, move) == (other_effective, other_rows, other_move)
    assert all(stored[i] == (0, 0) for i in range(3))
    assert all(stored[v] == other_stored[v] for v in stored if v >= 3)
    graph, degree, pair_count = incidence(rows)
    point = drawing(graph, effective)
    name = {p: v for v, p in point.items()}

    expected_rows = set()
    for x in range(1 - k, k + 1):
        for y in range(1 - k, k):
            corners = [name[replay.add((x, y), delta)] for delta in replay.OFFSETS]
            expected_rows.update(frozenset(corners[i] for i in half) for half in replay.HALVES)
    assert rows == expected_rows and len(point) == (width + 1) * (height + 1)
    corner = (k + 1, k)
    payer = frozenset((name[corner], name[k, k]))
    idle = frozenset((name[corner], name[k + 1, k - 1]))
    assert move.phase == 'launch' and move.payer == payer and move.names.count(None) == 1
    assert move.fresh_label == replay.mod3((k + 1, k + 1)) and payer != idle
    assert pair_count[payer] == pair_count[idle] == 1

    left, left_rows = local(rows, graph, payer, radius)
    right, right_rows = local(rows, graph, idle, radius)
    switch = {v: name[point[v][1] + 1, point[v][0] - 1] for v in left}
    assert len(switch) == len(set(switch.values())) == len(right)
    assert set(switch.values()) == right.keys() and all(left[v] == right[switch[v]] for v in left)
    assert frozenset(switch[v] for v in payer) == idle
    assert {frozenset(switch[v] for v in t) for t in left_rows} == right_rows
    old_paths = [boundary_walk(pair, degree, pair_count) for pair in (payer, idle)]
    assert [len(path) - 1 for path in old_paths] == [width, height]
    assert [degree[path[-1]] for path in old_paths] == [1, 1]
    first_unequal_balls = [local(rows, graph, pair, height) for pair in (payer, idle)]
    first_unequal_counts = [[len(depth), len(knots)] for depth, knots in first_unequal_balls]
    assert first_unequal_counts == [[(width + 1)*(height + 1), 2*width*height],
                                  [(height + 1)**2, 2*height**2]]
    old_proof = distinguish(physical_structure(rows, payer), physical_structure(rows, idle))

    new = len(stored)
    outputs = [rows | {pair | {new}} for pair in (payer, idle)]
    recovered = [recover_added(result) for result in outputs]
    assert [part[1] for part in recovered] == [new, new] and [part[2] for part in recovered] == [payer, idle]
    new_proof = distinguish(*(physical_structure(result) for result in outputs))
    return {'radius': radius, 'ring': k, 'width_in_completed_pairs_of_knots': width,
            'height_in_completed_pairs_of_knots': height, 'written_knots': len(rows), 'names': len(graph),
            'source': 'All physical births replayed under both uniform and distinct seeds, same final roster and offer',
            'source_file_sha256': {f.name: sha256(f.read_bytes()).hexdigest() for f in
                                   (NINE / 'bootstrap.py', NINE / 'replay.py', replay.ROOT / replay.ARCHIVE)},
            'uniform_seed_first_two_payers': [[0, 2], [1, 2]], 'menu': list(sorted(payer)),
            'active': {'payer': sorted(payer), 'drawing': sorted(point[v] for v in payer),
                       'action': move.phase, 'third': 'fresh', 'new_residue': move.fresh_label},
            'idle': {'payer': sorted(idle), 'drawing': sorted(point[v] for v in idle), 'action': 'idle'},
            'local_view': {'names': len(left), 'written_knots': len(left_rows),
                           'literal_bijection': sorted(switch.items()), 'layers_by_nearest_payer_endpoint': sorted(Counter(left.values()).items())},
            'boundary_paths': [{'names': path, 'held_pairs_to_next_exceptional_name': len(path) - 1,
                                'endpoint_knot_counts': [degree[path[0]], degree[path[-1]]]} for path in old_paths],
            'first_distinguishing_radius_for_this_pair': {'radius': height, 'names_and_knots_in_actual_then_idle_view': first_unequal_counts},
            'rooted_whole_roster_inequality': old_proof,
            'fresh_children': [{'new_name': fresh, 'unique_four_knot_name': unique,
                                'unique_one_knot_neighbor_of_the_four_knot_name': fresh, 'recovered_payer': sorted(old)}
                               for unique, fresh, old in recovered],
            'unrooted_one_birth_inequality': new_proof,
            'all_single_fresh_writes': all_fresh_successors(rows, payer, idle, point, name, new, pair_count)}


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--radius', type=int, default=10)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    assert args.radius >= 1
    start = perf_counter()
    output = check(args.radius)
    output['seconds'] = round(perf_counter() - start, 4)
    if args.output:
        args.output.write_text(json.dumps(output, indent=2) + '\n')
    print({k: v for k, v in output.items() if k not in ('local_view', 'boundary_paths', 'source_file_sha256')})
