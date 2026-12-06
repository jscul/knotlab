#!/usr/bin/env python3
"""Compile the radius-ten active views of the historical spiral."""

import argparse
import gzip
import json
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from time import perf_counter


HERE = Path(__file__).resolve().parent
ARCHIVE = HERE.parents[1] / 'READ-PAIRS-20261206-001A'
sys.path.insert(0, str(ARCHIVE))
from rooted import FRESH, canonicalize, induced_views, name_graph, pair


RING_LIMIT = 40
RADIUS = 10
WINDOW = 12
HISTORICAL_CAP = 578
SIDE_LENGTH = 2 * WINDOW + 2
OFFSETS = tuple((x, y) for x in range(-WINDOW, WINDOW + 1) for y in range(-WINDOW, WINDOW + 1))
OFFSET_INDEX = {offset: i for i, offset in enumerate(OFFSETS)}


def name(x, y):
    return (x + WINDOW) * SIDE_LENGTH + y + WINDOW


def halves(x, y):
    a = name(x, y)
    b = name(x + 1, y)
    c = name(x + 1, y + 1)
    d = name(x, y + 1)
    return ((a, b, c), (a, d, c))


WINDOW_HALVES = tuple(halves(x, y) for x, y in OFFSETS)
TARGET_HALVES = halves(0, 0)
DIAGONAL_PAYER = pair(name(0, 0), name(1, 1))
# An old horizontal side takes priority. Its half is also the one to
# choose when both old sides lie on the same half.
AXIAL_CHOICES = (
    ((0, -1), 0, pair(name(0, 0), name(1, 0))),
    ((0, 1), 1, pair(name(0, 1), name(1, 1))),
    ((-1, 0), 1, pair(name(0, 0), name(0, 1))),
    ((1, 0), 0, pair(name(1, 0), name(1, 1))),
)


def rank(x, y):
    r = max(abs(x), abs(y))
    if r == 0:
        return 0
    start = (2 * r - 1) ** 2
    if x == r and y > -r:
        return start + y + r - 1
    if y == r:
        return start + 2 * r + (r - 1 - x)
    if x == -r:
        return start + 4 * r + (r - 1 - y)
    assert y == -r
    return start + 6 * r + x + r - 1


def prior_mask(ranks, cell, target_rank):
    x, y = cell
    return bytes(ranks[x + dx, y + dy] < target_rank for dx, dy in OFFSETS)


@dataclass(frozen=True, slots=True)
class ObservedView:
    key: bytes
    images: tuple
    names: int
    knots: int
    branch: str


def observe(rows, payer, third, *, audit=False):
    """Build just the induced radius-ten roster from an ordinary row cut."""
    graph = name_graph(SIDE_LENGTH ** 2, rows)
    visible = set(payer)
    frontier = visible.copy()
    for _ in range(RADIUS):
        frontier = {w for v in frontier for w in graph[v]} - visible
        if not frontier:
            break
        visible.update(frontier)
    local = tuple(row for row in rows if all(v in visible for v in row))
    result = canonicalize(local, payer)
    assert len(visible) == int.from_bytes(result.key[:2], 'big')
    images = result.action_images((third,))
    assert all(len(image) == 1 for image in images)
    if audit:
        old, names, knots = list(induced_views(rows, graph, payer, RADIUS))[-1]
        assert (old.key, old.action_images((third,)), names, knots) == (result.key, images, len(visible), len(local))
    return ObservedView(result.key, images, len(visible), len(local), result.branch)


def observed_third(row, payer, old_names):
    (third,) = set(row) - set(payer)
    return third if third in old_names else FRESH


def phases(mask, *, audit=False):
    before = tuple(sorted(row for earlier, sides in zip(mask, WINDOW_HALVES, strict=True) if earlier for row in sides))
    prior_names = {n for row in before for n in row}
    if before:
        old_sides = [(half, payer) for neighbor, half, payer in AXIAL_CHOICES if mask[OFFSET_INDEX[neighbor]]]
        assert len(old_sides) in (1, 2)
        first, payer = old_sides[0]
        yield 'launch', observe(before, payer, observed_third(TARGET_HALVES[first], payer, prior_names), audit=audit)
    else:
        first = 0
    partial = TARGET_HALVES[first]
    with_partial = tuple(sorted((*before, partial)))
    third = observed_third(TARGET_HALVES[1 - first], DIAGONAL_PAYER, prior_names | set(partial))
    yield 'finish', observe(with_partial, DIAGONAL_PAYER, third, audit=audit)


def seed_views():
    a, b, c = TARGET_HALVES[0]
    seed = (TARGET_HALVES[0],)
    completed = tuple(sorted(TARGET_HALVES))
    for payer in combinations(seed[0], 2):
        yield 1, observe(seed, payer, FRESH)
    for chosen_member in (a, c):
        yield 2, observe(completed, pair(b, chosen_member), FRESH)


def historical_scope(data, cohort):
    keys = data['keys_hex']
    image_sets = data['action_image_sets']
    positives = defaultdict(set)
    scopes = data['scope_radius_class_variant_counts']
    for key_id, variants in scopes[f'{cohort}_all'][str(RADIUS)]:
        for image_id, amount in variants:
            assert amount > 0
            images = image_sets[image_id]
            if images == [[]]:
                continue
            assert all(len(image) == 1 for image in images)
            positives[bytes.fromhex(keys[key_id])].update(image[0] for image in images)
    return positives


def add_images(table, view):
    table[view.key].update(images[0] for images in view.images)


def serial(table):
    return {key.hex(): sorted(images) for key, images in sorted(table.items())}


def table_differences(new, old):
    return {key: images - old.get(key, set()) for key, images in new.items() if images - old.get(key, set())}


def enumerate_geometry():
    limit = RING_LIMIT + WINDOW
    ranks = {(x, y): rank(x, y) for x in range(-limit, limit + 1) for y in range(-limit, limit + 1)}
    targets = sorted((priority, cell) for cell, priority in ranks.items() if max(map(abs, cell)) <= RING_LIMIT)
    assert [priority for priority, _ in targets] == list(range((2 * RING_LIMIT + 1) ** 2))
    all_views = defaultdict(set)
    first_prefix_views = defaultdict(set)
    cache = {}
    geometry_phases = Counter()
    early_geometry_phases = 0
    bootstrap_overlap = {}
    stats = Counter()
    branches = Counter()
    orbit_sets = defaultdict(set)
    maxima = Counter()

    def score(view, written, phase):
        add_images(all_views, view)
        if written <= HISTORICAL_CAP:
            add_images(first_prefix_views, view)
        stats[phase] += 1
        stats['fresh' if view.images == ((FRESH,),) else 'old'] += 1
        stats['old_image_moved_by_automorphism'] += len(view.images) > 1
        orbit_sets[view.key].add(view.images)
        branches[view.branch] += 1
        maxima['visible_names'] = max(maxima['visible_names'], view.names)
        maxima['visible_knots'] = max(maxima['visible_knots'], view.knots)

    for target_rank, cell in targets:
        mask = prior_mask(ranks, cell, target_rank)
        if mask not in cache:
            cache[mask] = tuple(phases(mask))
        for phase, view in cache[mask]:
            # The supplied first half at the origin leaves only its completion.
            written = 2 * target_rank + (phase == 'finish')
            geometry_phases[phase] += 1
            early_geometry_phases += written <= HISTORICAL_CAP
            if written <= 2:
                # The actual uniform menus below replace these two control views.
                bootstrap_overlap[written] = (view.key, view.images)
            else:
                score(view, written, phase)
    for written, view in seed_views():
        assert bootstrap_overlap[written] == (view.key, view.images)
        score(view, written, 'bootstrap')
    assert geometry_phases == {'launch': len(targets) - 1, 'finish': len(targets)}
    chronology = stats['bootstrap'] + stats['launch'] + stats['finish']
    assert stats['bootstrap'] == 5 and early_geometry_phases == HISTORICAL_CAP
    assert chronology == geometry_phases.total() + stats['bootstrap'] - len(bootstrap_overlap)
    return all_views, first_prefix_views, {
        'square_targets': len(targets),
        'distinct_translated_window_masks': len(cache),
        'geometry_controls_by_phase': dict(geometry_phases),
        'geometry_controls_in_first_578_prefixes': early_geometry_phases,
        'geometry_controls_replaced_by_uniform_bootstrap': len(bootstrap_overlap),
        'chronological_payer_occurrences': chronology,
        'occurrences_by_kind': dict(stats),
        'canonicalization_branches': dict(branches),
        'maximum_view': dict(maxima),
        'keys_with_multiple_active_orbits': sum(len(orbits) > 1 for orbits in orbit_sets.values()),
    }


def compile_language():
    all_views, first_prefix_views, geometry = enumerate_geometry()
    archive_path = ARCHIVE / 'results' / 'classes.json.gz'
    with gzip.open(archive_path, 'rt', encoding='utf-8') as source:
        old_data = json.load(source)
    historical = historical_scope(old_data, 'uniform')
    distinct = historical_scope(old_data, 'distinct')
    assert historical == distinct
    if historical != first_prefix_views:
        missing = table_differences(historical, first_prefix_views)
        extra = table_differences(first_prefix_views, historical)
        raise AssertionError(f'First 578 positive radius-ten views differ: {len(missing)} missing, {len(extra)} extra')

    added = table_differences(all_views, historical)
    new_keys = sorted(all_views.keys() - historical.keys())
    shared_key_additions = {key: images for key, images in added.items() if key in historical}
    language = {
        'key_format': old_data['key_format'],
        'fresh': FRESH,
        'radius': RADIUS,
        'allowed_third_images': serial(all_views),
        'added_key_hex': [key.hex() for key in new_keys],
        'added_images_at_historical_keys': serial(shared_key_additions),
    }
    summary = {
        'target_ring_limit': RING_LIMIT,
        'radius': RADIUS,
        'local_window_each_direction': WINDOW,
        **geometry,
        'active_key_count': len(all_views),
        'active_key_third_image_count': sum(map(len, all_views.values())),
        'historical_max_written_prefix_included': HISTORICAL_CAP,
        'historical_active_key_count': len(historical),
        'historical_active_key_third_image_count': sum(map(len, historical.values())),
        'first_578_active_key_and_image_table_matches_uniform_and_distinct_history': True,
        'new_active_keys': len(new_keys),
        'new_key_third_images': sum(len(all_views[key]) for key in new_keys),
        'new_third_images_at_historical_keys': sum(map(len, shared_key_additions.values())),
        'all_added_third_images': sum(map(len, added.values())),
        'archived_class_table_sha256': sha256(archive_path.read_bytes()).hexdigest(),
        'scope': 'Active views of the fixed spiral only. The extension beyond ring forty uses the geometric proof.',
    }
    payload = (json.dumps(language, separators=(',', ':'), sort_keys=True) + '\n').encode()
    packed = gzip.compress(payload, compresslevel=6, mtime=0)
    summary['active_language_gzip_sha256'] = sha256(packed).hexdigest()
    (HERE / 'active_language.json.gz').write_bytes(packed)
    (HERE / 'summary.json').write_text(json.dumps(summary, indent=2, sort_keys=True) + '\n')
    return summary


def toy_price():
    """Time excluded centered one-side cuts and cross-check the clipped key."""
    measurements = []
    for width in (4, 8, 12):
        mask = bytes(-width <= x < 0 and abs(y) <= width for x, y in OFFSETS)
        start = perf_counter()
        checked = tuple(phases(mask))
        seconds = perf_counter() - start
        assert checked == tuple(phases(mask, audit=True))
        measurements.append({'excluded_toy_width': width, 'phases': len(checked), 'seconds': seconds,
                             'maximum_visible_knots': max(obs.knots for _, obs in checked),
                             'canonicalization_branches': [obs.branch for _, obs in checked]})
    return measurements


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--toy', action='store_true', help='price excluded synthetic cuts without writing outputs')
    mode.add_argument('--production', action='store_true', help='enumerate the frozen ring panel and write its artifacts')
    args = parser.parse_args()
    result = toy_price() if args.toy else compile_language()
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
