#!/usr/bin/env python3
"""Bind each added active key to its first paid physical occurrence."""

import argparse
import gzip
import json
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from itertools import combinations
from time import perf_counter

from enumerate_active import FRESH, HERE, HISTORICAL_CAP, RADIUS, RING_LIMIT, canonicalize, induced_views, name_graph


ARCHIVED_REFEREE = HERE.parents[1] / 'READ-PAIRS-20261206-001' / 'referee'
sys.path.insert(0, str(ARCHIVED_REFEREE))
from history import coordinates, tape as archived_tape


SEED = (0, 1, 2)
PILOT_STAGE = 98
MAX_STAGE = 2 * (2 * RING_LIMIT + 1) ** 2 - 1


@dataclass(frozen=True, slots=True)
class Write:
    cell: tuple
    phase: str
    payer: tuple
    third: int
    row: tuple
    new_position: tuple | None


class Chronology:
    def __init__(self):
        self.names = {(0, 0): 0, (1, 0): 1, (1, 1): 2}
        self.rows = []
        self.written = set()
        self.owners = Counter()
        self.partners = defaultdict(set)
        self.incident = defaultdict(list)
        self.add_row(SEED)

    def add_row(self, row):
        assert row not in self.written
        self.written.add(row)
        self.rows.append(row)
        for name in row:
            self.incident[name].append(row)
        for payer in combinations(row, 2):
            a, b = payer
            self.owners[payer] += 1
            assert self.owners[payer] <= 2
            self.partners[a].add(b)
            self.partners[b].add(a)

    def physical_pair(self, positions):
        return tuple(sorted(self.names[p] for p in positions))

    def pending(self, cell, phase, half, paying_positions):
        payer = self.physical_pair(paying_positions)
        assert self.owners[payer] == 1
        (position,) = set(half) - set(paying_positions)
        third = self.names.get(position, FRESH)
        row = tuple(sorted((*payer, len(self.names) if third == FRESH else third)))
        return Write(cell, phase, payer, third, row, position if third == FRESH else None)

    def apply(self, write):
        if write.new_position is not None:
            assert write.new_position not in self.names
            self.names[write.new_position] = len(self.names)
        self.add_row(write.row)

    def future(self):
        """Yield actual offers in the representative; apply each before asking for the next."""
        for x, y in coordinates():
            cell = x, y
            a, b, c, d = (x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1)
            halves = ((a, b, c), (a, d, c))
            if cell == (0, 0):
                first = halves[0]
            else:
                sides = ((a, b), (d, c), (a, d), (b, c))
                held = [p for p in sides if all(v in self.names for v in p) and self.owners[self.physical_pair(p)] == 1]
                assert 1 <= len(held) <= 2
                (first,) = [h for h in halves if set(held[0]) <= set(h)]
                yield self.pending(cell, 'launch', first, held[0])
            (second,) = [h for h in halves if h != first]
            yield self.pending(cell, 'finish', second, (a, c))

    def view(self, payer):
        visible = set(payer)
        frontier = visible.copy()
        for _ in range(RADIUS):
            frontier = {v for name in frontier for v in self.partners[name]} - visible
            if not frontier:
                break
            visible.update(frontier)
        local = tuple(sorted({row for name in visible for row in self.incident[name] if all(v in visible for v in row)}))
        return local, len(visible)


def active_data():
    packed = (HERE / 'active_language.json.gz').read_bytes()
    digest = sha256(packed).hexdigest()
    summary = json.loads((HERE / 'summary.json').read_text())
    assert digest == summary['active_language_gzip_sha256']
    language = json.loads(gzip.decompress(packed))
    assert language['radius'] == RADIUS and language['fresh'] == FRESH
    assert len(language['added_key_hex']) == summary['new_active_keys']
    assert len(set(language['added_key_hex'])) == summary['new_active_keys']
    return language, digest


def canonical_view(chronology, payer, third):
    rows, names = chronology.view(payer)
    normalized = canonicalize(rows, payer)
    # Physical names rarely repeat across prefixes, so this scan has no need of a large cache.
    canonicalize.cache_clear()
    assert int.from_bytes(normalized.key[:2], 'big') == names
    images = normalized.action_images((third,))
    return normalized.key.hex(), sorted(image[0] for image in images), rows


def replay(language, *, pilot=False):
    chronology = Chronology()
    remaining = set(language['added_key_hex'])
    table = language['allowed_third_images']
    table_indices = {key: i for i, key in enumerate(sorted(table))}
    donors = []
    observed = []
    for write in chronology.future():
        stage = len(chronology.rows)
        assert stage <= MAX_STAGE
        key, images, visible = canonical_view(chronology, write.payer, write.third)
        assert table[key] == images
        if key in remaining:
            assert stage > HISTORICAL_CAP
            remaining.remove(key)
            donors.append({'key_hex': key, 'table_lex_index': table_indices[key], 'written_stage': stage,
                           'cell': write.cell, 'phase': write.phase, 'payer': write.payer, 'third': write.third,
                           'write': write.row, 'canonical_third_images': images, 'visible_rows': visible})
        chronology.apply(write)
        if pilot:
            observed.append((write.payer, None if write.third == FRESH else write.third))
            if stage == PILOT_STAGE:
                old_rows, old_offers = archived_tape(SEED, PILOT_STAGE)
                assert old_rows == chronology.rows and old_offers[1:] == observed
                return {'ordinary_active_prefixes_tested': stage, 'written_tape_matches_archived_referee': True}
        elif not remaining:
            return donors, chronology.rows


def check_receipts(donors, rows, language):
    """Reconstruct each prefix from the shared tape and read it with the older radius routine."""
    assert len(donors) == len(language['added_key_hex'])
    assert {case['key_hex'] for case in donors} == set(language['added_key_hex'])
    for case in donors:
        stage, payer, third = case['written_stage'], case['payer'], case['third']
        prefix = tuple(sorted(rows[:stage]))
        n = max(max(row) for row in prefix) + 1
        (paid_third,) = set(rows[stage]) - set(payer)
        assert case['write'] == rows[stage]
        assert paid_third == (n if third == FRESH else third)
        graph = name_graph(n, prefix)
        rooted, _, _ = list(induced_views(prefix, graph, payer, RADIUS))[-1]
        assert rooted.key.hex() == case['key_hex']
        assert sorted(image[0] for image in rooted.action_images((third,))) == case['canonical_third_images']
        assert tuple(row for row in prefix if all(v in rooted.maps[0] for v in row)) == case['visible_rows']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--pilot', action='store_true', help='price the first 98 already archived prefixes')
    mode.add_argument('--produce', action='store_true', help='write the concrete receipts for the added keys')
    args = parser.parse_args()
    start = perf_counter()
    language, digest = active_data()
    if args.pilot:
        result = replay(language, pilot=True)
    else:
        donors, rows = replay(language)
        check_receipts(donors, rows, language)
        record = {'language_gzip_sha256': digest, 'radius': RADIUS, 'fresh': FRESH,
                  'seed_roles_in_abc_order': SEED, 'written_stage_meaning': 'number of knots before the paid write',
                  'table_lex_index_meaning': 'zero-based index among all active key hex strings in lexical order',
                  'reference_written_rows': rows, 'donors_in_first_occurrence_order': donors}
        packed = gzip.compress((json.dumps(record, separators=(',', ':'), sort_keys=True) + '\n').encode(), mtime=0)
        (HERE / 'donors.json.gz').write_bytes(packed)
        result = {'donors': len(donors), 'first_written_stage': donors[0]['written_stage'],
                  'last_written_stage': donors[-1]['written_stage'], 'receipt_gzip_sha256': sha256(packed).hexdigest()}
    print(json.dumps({**result, 'wall_seconds': round(perf_counter() - start, 4)}, sort_keys=True))


if __name__ == '__main__':
    main()
