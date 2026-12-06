#!/usr/bin/env python3
"""Replay the nine-label rule on written NAE triples and score its finite prefix.

The offer code sees physical names, labels and written triples. Only the
reference scorer keeps integer positions or uses the old spiral order.
"""

import argparse
import json
import random
from collections import Counter, defaultdict, deque
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
ARCHIVE = Path('proofs/GROW-FACE-20261110-001A/GROW-FACE-20261110-001A-P001_accretion_needs_a_named_face/result.json')
ORIGIN, EAST, NORTH, WEST, SOUTH = (0, 0), (1, 0), (0, 1), (-1, 0), (0, -1)
DIAGONAL = (1, 1)
OFFSETS = (ORIGIN, EAST, NORTH, DIAGONAL)
HALVES = ((0, 1, 3), (0, 2, 3))
SIDES = {EAST: (1, 3), NORTH: (2, 3), WEST: (0, 2), SOUTH: (0, 1)}
SIDE_HALF = {side: next(k for k, half in enumerate(HALVES) if set(slots) <= set(half))
             for side, slots in SIDES.items()}
HORIZONTAL = (NORTH, SOUTH)
DIRECTIONS = {EAST: 'east', NORTH: 'north', WEST: 'west', SOUTH: 'south'}
TRUTH_LIMIT = 12
PERMUTATION_SEED = 20261206


def add(a, b):
    return a[0] + b[0], a[1] + b[1]


def negative(a):
    return -a[0], -a[1]


def mod3(a):
    return a[0] % 3, a[1] % 3


def head_table():
    archived = json.loads((ROOT / ARCHIVE).read_text())['P5_arrow_free']['radius_2']
    table = {(tuple(label), frozenset(map(tuple, shape))): tuple(direction)
             for label, shape, direction in archived['head_view_list']}
    assert len(table) == archived['head_views'] == 77
    return table


@dataclass(frozen=True)
class Birth:
    phase: str
    payer: frozenset
    names: tuple
    fresh_label: tuple | None

    def renamed(self, image):
        return Birth(self.phase, frozenset(image[n] for n in self.payer),
                     tuple(image[n] if n is not None else None for n in self.names), self.fresh_label)


class Roster:
    def __init__(self, labels, rows):
        self.labels = labels
        self.rows = rows
        self.pairs = defaultdict(list)
        self.partners = defaultdict(set)
        self.halves = defaultdict(dict)
        for row in rows:
            (kind, names), = self.orient(row)
            key = frozenset((names[0], names[2]))
            assert kind not in self.halves[key]
            self.halves[key][kind] = names
            for x, y in combinations(row, 2):
                self.pairs[frozenset((x, y))].append((key, kind, names))
                self.partners[x].add(y)
                self.partners[y].add(x)

        self.complete = {}
        for key, parts in self.halves.items():
            if len(parts) == 2:
                a, b, c = parts[0]
                other_a, d, other_c = parts[1]
                assert (a, c) == (other_a, other_c)
                self.complete[key] = (a, b, d, c)
        self.neighbors = {key: {} for key in self.complete}
        for key, corners in self.complete.items():
            for direction, (i, j) in SIDES.items():
                for other, _, _ in self.pairs[frozenset((corners[i], corners[j]))]:
                    if other != key and other in self.complete:
                        a, b = SIDES[negative(direction)]
                        assert (self.complete[other][a], self.complete[other][b]) == (corners[i], corners[j])
                        assert direction not in self.neighbors[key]
                        self.neighbors[key][direction] = other

    def orient(self, row):
        by_label = {self.labels[name]: name for name in row}
        for first in row:
            label = self.labels[first]
            for kind, (_, mid, last) in enumerate(HALVES):
                third = by_label.get(mod3(add(label, OFFSETS[mid])))
                diagonal_end = by_label.get(mod3(add(label, OFFSETS[last])))
                if third is not None and diagonal_end is not None:
                    yield kind, (first, third, diagonal_end)

    def view(self, root):
        """Depth-two displacements are along observed whole-pair incidences."""
        located = {ORIGIN: root}
        queue = deque([(root, ORIGIN, 0)])
        while queue:
            key, offset, depth = queue.popleft()
            if depth == 2:
                continue
            for step, other in self.neighbors[key].items():
                destination = add(offset, step)
                if destination in located:
                    assert located[destination] == other
                else:
                    located[destination] = other
                    queue.append((other, destination, depth + 1))
        assert len(set(located.values())) == len(located)
        return located

    def make_birth(self, phase, kind, known, payer):
        slots = HALVES[kind]
        names = tuple(known.get(slot) for slot in slots)
        assert names.count(None) <= 1
        fresh_label = None
        if None in names:
            missing = slots[names.index(None)]
            source = next(slot for slot in slots if slot in known)
            shift = add(OFFSETS[missing], negative(OFFSETS[source]))
            fresh_label = mod3(add(self.labels[known[source]], shift))
        return Birth(phase, frozenset(payer), names, fresh_label)

    def finish(self, kind, names):
        first, _, last = names
        other_kind = 1 - kind
        mid_slot = HALVES[other_kind][1]
        wanted = mod3(add(self.labels[first], OFFSETS[mid_slot]))
        # Matching labels are only inspected across actual written axial pairs.
        matches = {name for end in (first, last) for name in self.partners[end]
                   if self.labels[name] == wanted}
        assert len(matches) <= 1
        known = {0: first, 3: last}
        if matches:
            known[mid_slot], = matches
        return self.make_birth('finish', other_kind, known, (first, last))

    def launch(self, nearby, direction):
        assert direction not in nearby
        old_sides = {}
        known = {}
        for side, (i, j) in SIDES.items():
            other = nearby.get(add(direction, side))
            if other is None:
                continue
            corners = self.complete[other]
            a, b = SIDES[negative(side)]
            side_names = corners[a], corners[b]
            payer = frozenset(side_names)
            # A written half is visible from any axial pair it shares with a
            # complete neighbor, independent of which pair would fund a launch.
            for key, kind, names in self.pairs[payer]:
                if key != other and kind == SIDE_HALF[side]:
                    slots = dict(zip(HALVES[kind], names, strict=True))
                    if (slots[i], slots[j]) == side_names:
                        return None
            old_sides[side] = payer
            for slot, name in zip((i, j), side_names, strict=True):
                assert known.get(slot, name) == name
                known[slot] = name

        assert 1 <= len(old_sides) <= 2
        (paying_side,) = [side for side in old_sides if side in HORIZONTAL] or list(old_sides)
        return self.make_birth('launch', SIDE_HALF[paying_side], known, old_sides[paying_side])

    def offers(self, table):
        births = []
        heads = set()
        suppressed = set()
        for key, corners in self.complete.items():
            nearby = self.view(key)
            direction = table.get((self.labels[corners[0]], frozenset(nearby)))
            if direction is not None:
                heads.add(key)
                birth = self.launch(nearby, direction)
                if birth is None:
                    suppressed.add(key)
                else:
                    births.append(birth)
        for parts in self.halves.values():
            if len(parts) == 1:
                (kind, names), = parts.items()
                births.append(self.finish(kind, names))
        return births, heads, suppressed


def check_links(roster):
    assert all(1 <= len(owners) <= 2 for owners in roster.pairs.values())
    links = {name: defaultdict(set) for name in roster.labels}
    for row in roster.rows:
        for name in row:
            a, b = row - {name}
            links[name][a].add(b)
            links[name][b].add(a)
    closed = 0
    for link in links.values():
        count = sum(map(len, link.values())) // 2
        assert 1 <= count <= 6
        degrees = Counter(map(len, link.values()))
        assert degrees[1] in (0, 2) and set(degrees) <= {1, 2}
        start = next(iter(link))
        seen, pending = {start}, [start]
        while pending:
            new = link[pending.pop()] - seen
            seen.update(new)
            pending.extend(new)
        assert seen == link.keys()
        is_closed = degrees[1] == 0
        assert is_closed == (count == 6)
        closed += is_closed
    assert len(roster.labels) - len(roster.pairs) + len(roster.rows) == 1
    return closed


def truth_table(roster):
    """Enumerate full binary assignments, then test every written/unwritten triple."""
    names = tuple(roster.labels)
    bits = {name: 1 << i for i, name in enumerate(names)}
    masks = [sum(bits[name] for name in row) for row in roster.rows]
    states = [state for state in range(1 << len(names)) if all(0 < (state & mask) < mask for mask in masks)]
    for triple in combinations(names, 3):
        members = [bits[name] for name in triple]
        projected = {sum(1 << i for i, bit in enumerate(members) if state & bit) for state in states}
        written = frozenset(triple) in roster.rows
        assert projected == (set(range(1, 7)) if written else set(range(8))), (len(roster.rows), triple)
    triple_count = len(names) * (len(names) - 1) * (len(names) - 2) // 6
    return {'distinctions': len(names), 'written_triples': len(masks), 'unwritten_triples': triple_count - len(masks),
            'allowed_assignments': len(states)}


def reference_cells(rings):
    """The old integer-ring formula, only for scoring the witnessed order."""
    yield ORIGIN
    for r in range(1, rings + 1):
        yield from ((r, y) for y in range(1 - r, r + 1))
        yield from ((x, r) for x in range(r - 1, -r - 1, -1))
        yield from ((-r, y) for y in range(r - 1, -r - 1, -1))
        yield from ((x, -r) for x in range(1 - r, r + 1))


def reference_launch(halves, written_pairs):
    held = [[pair for pair in map(frozenset, combinations(half, 2)) if pair in written_pairs] for half in halves]

    def horizontal(pair):
        (_, y), (_, other_y) = pair
        return y == other_y

    selected = max(range(2), key=lambda kind: (len(held[kind]), any(map(horizontal, held[kind]))))
    payer = max(held[selected], key=horizontal)
    if sum(map(len, held)) == 1:
        case = 'horizontal_only' if horizontal(payer) else 'vertical_only'
    else:
        case = 'two_sides_same_half' if len(held[selected]) == 2 else 'two_sides_split_halves'
    return selected, payer, case


def replay(rings):
    table = head_table()
    rng = random.Random(PERMUTATION_SEED)
    labels = {0: ORIGIN, 1: EAST, 2: DIAGONAL}
    rows = {frozenset(labels)}
    physical_at = {label: name for name, label in labels.items()}
    written_pairs = set(map(frozenset, combinations(physical_at, 2)))
    completed_at = set()
    truth = []
    coverage = Counter()
    first_cases = {}
    counters = Counter()
    ring_checks = []
    head = None

    def diagonal(c):
        return frozenset(physical_at[p] for p in (c, add(c, DIAGONAL)))

    def check_prefix(phase):
        roster = Roster(labels, rows)
        closed = check_links(roster)
        menu, heads, suppressed = roster.offers(table)
        assert len(menu) == 1 and menu[0].phase == phase
        (birth,) = menu
        assert len(roster.pairs[birth.payer]) == 1
        expected_heads = {diagonal(head)} if head is not None else set()
        assert heads == expected_heads
        assert suppressed == (expected_heads if phase == 'finish' else set())
        assert len(roster.complete) == (len(rows) // 2)
        assert len(roster.halves) - len(roster.complete) == len(rows) % 2
        expected_neighbors = {diagonal(cell): {direction: diagonal(add(cell, direction)) for direction in SIDES
                                               if add(cell, direction) in completed_at} for cell in completed_at}
        assert roster.neighbors == expected_neighbors

        shuffled = list(labels)
        rng.shuffle(shuffled)
        image = dict(zip(labels, shuffled, strict=True))
        renamed = Roster({image[n]: label for n, label in labels.items()},
                         {frozenset(image[n] for n in row) for row in rows})
        assert renamed.offers(table) == ([birth.renamed(image)],
                                         {frozenset(image[n] for n in key) for key in heads},
                                         {frozenset(image[n] for n in key) for key in suppressed})
        if len(labels) <= TRUTH_LIMIT:
            truth.append(truth_table(roster))
        counters['prefixes'] += 1
        counters['physical_name_permutations'] += 1
        counters['suppressed_launches'] += len(suppressed)
        return birth, closed

    def write(birth, coordinates, payers):
        assert birth.payer == frozenset(physical_at[p] for p in payers)
        expected = tuple(physical_at.get(p) for p in coordinates)
        assert birth.names == expected
        missing = [point for point, name in zip(coordinates, expected, strict=True) if name is None]
        assert len(missing) <= 1
        if missing:
            (point,) = missing
            assert birth.fresh_label == mod3(point)
            new_name = len(labels)
            physical_at[point] = new_name
            labels[new_name] = birth.fresh_label
        else:
            assert birth.fresh_label is None
        row = frozenset(physical_at[p] for p in coordinates)
        assert row not in rows
        rows.add(row)
        written_pairs.update(map(frozenset, combinations(coordinates, 2)))
        counters[f'{birth.phase}_{"fresh" if missing else "old"}'] += 1

    for target in reference_cells(rings):
        corners = [add(target, shift) for shift in OFFSETS]
        halves = [tuple(corners[index] for index in half) for half in HALVES]
        if head is None:
            finish = 1
        else:
            birth, _ = check_prefix('launch')
            first, payer, case = reference_launch(halves, written_pairs)
            step = DIRECTIONS[add(target, negative(head))]
            coverage[step, case] += 1
            first_cases.setdefault(case, {'to': target, 'direction': step, 'paying_pair': sorted(payer)})
            write(birth, halves[first], payer)
            finish = 1 - first
        birth, _ = check_prefix('finish')
        write(birth, halves[finish], (corners[0], corners[3]))
        completed_at.add(target)
        head = target
        r = head[0]
        if head == (r, -r) and r >= 0:
            ring_checks.append({'ring': r, 'completed_pairs_of_knots': len(rows) // 2,
                                'distinctions': len(labels)})

    _, closed = check_prefix('launch')
    assert len(ring_checks) == rings + 1 and len(rows) == 2 * (2 * rings + 1) ** 2
    assert len(labels) == (2 * rings + 2) ** 2 and closed == (2 * rings) ** 2
    return {
        'complete_rings_after_seed_pair': rings,
        'archived_head_table': {'entries': len(table), 'path': str(ARCHIVE)},
        'configuration': {'permutation_seed': PERMUTATION_SEED, 'truth_table_max_distinctions': TRUTH_LIMIT},
        'actuation_checks': dict(counters),
        'ring_checks': ring_checks,
        'last_prefix': {'distinctions': len(labels), 'written_knots': len(rows), 'closed_at_six': closed},
        'orientation_and_old_side_coverage': {f'{d}/{case}': n for (d, case), n in sorted(coverage.items())},
        'first_reference_witness_by_case': first_cases,
        'exact_truth_tables': truth,
        'scope': [
            'Offers use physical incidences and the fixed archived table. The reference alone supplies integer positions, '
            'expected old names, paying pairs and birth order.',
            'The replay enumerates all offers on each reached roster and scores one independent physical-name permutation '
            'per prefix. The radius-eight rooted implementation and the all-prefix extension are proof claims.',
            'Incidence, cap and closure checks cover every reached prefix. Faithfulness is enumerated only through '
            'twelve distinctions. The finite run uses the specified seed and residue orientation.',
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rings', type=int, default=3)
    args = parser.parse_args()
    if args.rings < 1:
        parser.error('--rings must be positive')
    print(json.dumps(replay(args.rings), indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
