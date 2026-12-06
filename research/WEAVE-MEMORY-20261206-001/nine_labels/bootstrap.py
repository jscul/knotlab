#!/usr/bin/env python3
"""Check the uniform-seed rule on physical names and stored labels."""

import argparse
import json
from collections import defaultdict
from itertools import combinations, permutations

from replay import DIAGONAL, EAST, NORTH, ORIGIN, Birth, Roster, check_links, head_table


D_LABEL = NORTH
F_LABEL = (2, 1)
LATER_LABEL = (0, 2)
SEED = frozenset(range(3))


class Incidences:
    def __init__(self, stored, rows):
        self.stored = stored
        self.at_name = defaultdict(list)
        self.at_pair = defaultdict(list)
        for row in rows:
            for name in row:
                self.at_name[name].append(row)
            for pair in combinations(row, 2):
                self.at_pair[frozenset(pair)].append(row)

    def seed_at(self, name):
        if self.stored[name] != ORIGIN:
            return None
        seeds = [row for row in self.at_name[name] if all(self.stored[n] == ORIGIN for n in row)]
        assert len(seeds) <= 1
        return next(iter(seeds), None)

    def outside(self, seed):
        """Read outside names on actual seed pairs, keyed by their stored labels."""
        neighbors = {}
        for pair in map(frozenset, combinations(seed, 2)):
            for row in self.at_pair[pair]:
                if row == seed:
                    continue
                (outside,) = row - pair
                tag = self.stored[outside]
                assert tag not in neighbors
                neighbors[tag] = (pair, outside)
        return neighbors

    def effective(self, name):
        seed = self.seed_at(name)
        if seed is None:
            return self.stored[name]
        neighbors = self.outside(seed)
        if D_LABEL not in neighbors or F_LABEL not in neighbors:
            return None
        p, _ = neighbors[D_LABEL]
        j, _ = neighbors[F_LABEL]
        if name in p & j:
            return DIAGONAL
        return ORIGIN if name in p - j else EAST

    def seed_births(self):
        seeds = {self.seed_at(name) for name in self.stored} - {None}
        for seed in seeds:
            neighbors = self.outside(seed)
            if not neighbors:
                for pair in map(frozenset, combinations(seed, 2)):
                    yield Birth('bootstrap_d', pair, (*pair, None), D_LABEL)
            elif set(neighbors) == {D_LABEL}:
                p, _ = neighbors[D_LABEL]
                for used in p:
                    pair = (seed - p) | {used}
                    yield Birth('bootstrap_f', pair, (*pair, None), F_LABEL)


def menu(stored, rows, table):
    incidences = Incidences(stored, rows)
    effective = {name: incidences.effective(name) for name in stored}
    defined = {name: tag for name, tag in effective.items() if tag is not None}
    ordinary = Roster(defined, {row for row in rows if row <= defined.keys()})
    ordinary_births, _, _ = ordinary.offers(table)
    return [*incidences.seed_births(), *ordinary_births], incidences, ordinary


def write(birth, stored, rows, incidences):
    assert len(incidences.at_pair[birth.payer]) == 1
    fresh = birth.fresh_label
    assert birth.names.count(None) == int(fresh is not None)
    if fresh is not None:
        new_name = len(stored)
        assert new_name not in stored
        row = frozenset(new_name if name is None else name for name in birth.names)
        new_stored = stored | {new_name: fresh}
    else:
        row = frozenset(birth.names)
        new_stored = stored
    assert len(row) == 3 and birth.payer <= row and row <= new_stored.keys() and row not in rows
    assert all(new_stored[name] == tag for name, tag in stored.items())
    return new_stored, rows | {row}, row


def history(rings, roles, table):
    # The scorer knows the selected history. The offer functions receive only
    # the current written rows and the labels actually stored on their names.
    a, b, c = roles
    p = frozenset((a, c))
    j = frozenset((b, c))
    stored = dict.fromkeys(SEED, ORIGIN)
    rows = {SEED}
    first, incidents, _ = menu(stored, rows, table)
    assert len(first) == 3
    assert {birth.payer for birth in first} == set(map(frozenset, combinations(SEED, 2)))
    assert all(birth.phase == 'bootstrap_d' and birth.fresh_label == D_LABEL for birth in first)
    (chosen,) = [birth for birth in first if birth.payer == p]
    stored, rows, first_row = write(chosen, stored, rows, incidents)
    d, = first_row - SEED

    second, incidents, _ = menu(stored, rows, table)
    assert len(second) == 2 and {birth.payer for birth in second} == {j, frozenset((a, b))}
    assert all(birth.phase == 'bootstrap_f' and birth.fresh_label == F_LABEL for birth in second)
    (chosen,) = [birth for birth in second if birth.payer == j]
    stored, rows, second_row = write(chosen, stored, rows, incidents)
    f, = second_row - SEED

    target = 2 * (2 * rings + 1) ** 2
    trace = [(p, first_row), (j, second_row)]
    late_contact_at = None
    seen_ordinary_zeros = set()
    expected_roles = {a: ORIGIN, b: EAST, c: DIAGONAL}
    for written in range(3, target + 1):
        births, incidents, ordinary = menu(stored, rows, table)
        assert len(rows) == len(ordinary.rows) == written
        assert {name: stored[name] for name in SEED} == dict.fromkeys(SEED, ORIGIN)
        assert {name: ordinary.labels[name] for name in SEED} == expected_roles
        assert all(incidents.seed_at(name) == SEED for name in SEED)
        assert all(ordinary.labels[name] == stored[name] for name in stored.keys() - SEED)
        for name in stored.keys() - SEED:
            if stored[name] == ORIGIN:
                assert incidents.seed_at(name) is None
                seen_ordinary_zeros.add(name)

        outside = incidents.outside(SEED)
        expected = {D_LABEL: (p, d), F_LABEL: (j, f)}
        if LATER_LABEL in outside:
            _, later = outside[LATER_LABEL]
            expected[LATER_LABEL] = (frozenset((a, b)), later)
            if late_contact_at is None:
                late_contact_at = written
        assert outside == expected

        closed = check_links(ordinary)
        (birth,) = births
        assert birth.phase == ('finish' if written % 2 else 'launch')
        assert len(incidents.at_pair[birth.payer]) == 1
        if written == 3:
            assert birth.payer == frozenset((b, f)) and birth.fresh_label == (2, 0)
        if written < target:
            stored, rows, row = write(birth, stored, rows, incidents)
            trace.append((birth.payer, row))

    assert late_contact_at is not None
    assert len(ordinary.complete) == target // 2
    assert len(stored) == (2 * rings + 2) ** 2 and closed == (2 * rings) ** 2
    if rings >= 2:
        assert seen_ordinary_zeros

    # Move every physical name, including the seed identities and ordinary zeros.
    mirror = {name: len(stored) - 1 - name for name in stored}

    def mirrored(row):
        return frozenset(mirror[name] for name in row)

    renamed_stored = {mirror[name]: tag for name, tag in stored.items()}
    renamed, _, renamed_ordinary = menu(renamed_stored, {mirrored(row) for row in rows}, table)
    assert renamed == [birth.renamed(mirror)]
    assert renamed_ordinary.labels == {mirror[name]: tag for name, tag in ordinary.labels.items()}

    canonical = {a: 0, b: 1, c: 2} | {name: name for name in stored.keys() - SEED}

    def normalize(group):
        return frozenset(canonical[name] for name in group)

    signature = (frozenset(map(normalize, rows)),
                 tuple((normalize(payer), normalize(row)) for payer, row in trace))
    return signature, {
        'first_payer': sorted(p),
        'second_payer': sorted(j),
        'ordinary_prefixes_checked': target - 2,
        'ordinary_births_checked': target - 3,
        'written_knots': target,
        'distinctions': len(stored),
        'closed_at_six': closed,
        'first_ordinary_completion': {'payer': sorted((b, f)), 'fresh_stored_label': (2, 0)},
        'all_seed_pairs_have_outside_knots_at_written_count': late_contact_at,
        'third_outside_stored_label': LATER_LABEL,
        'unrelated_stored_zeros_read_as_zero': len(seen_ordinary_zeros),
        'final_roster_renaming_checked': True,
    }


def run(rings, one_history):
    table = head_table()
    signatures = set()
    cases = []
    for roles in permutations(sorted(SEED)):
        signature, case = history(rings, roles, table)
        signatures.add(signature)
        cases.append(case)
        if one_history:
            break
    assert len(signatures) == 1
    return {
        'rings_after_origin_pair': rings,
        'first_menu_size': 3,
        'second_menu_size_per_first_choice': 2,
        'histories_checked': len(cases),
        'distinct_final_incidence_and_paying_pair_traces_after_seed_renaming': len(signatures),
        'cases': cases,
        'scope': [
            'The finite replay recalculates every effective label from current incidences and checks that old stored '
            'labels stay fixed. It scores incidence, paying pairs, and closure at six.',
            'This script uses the shared full-roster offer enumerator. The all-prefix and payer-radius-ten conclusions '
            'are supplied by the uniform-seed proof. Binary truth tables are outside this replay.',
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rings', type=int, default=2)
    parser.add_argument('--one-history', action='store_true')
    args = parser.parse_args()
    if args.rings < 1:
        parser.error('--rings must be positive')
    print(json.dumps(run(args.rings, args.one_history), indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
