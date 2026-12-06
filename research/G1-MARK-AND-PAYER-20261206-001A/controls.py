"""Replay the six recorded examples under the single added paying case."""

from argparse import ArgumentParser
from collections import defaultdict
import gzip
from itertools import combinations
import json
from pathlib import Path
from time import perf_counter

from exception import (
    EXCEPTION, FRESH, GROWN, HERE, PREVIOUS_RUN, SEAM, SEED, Law, Roster,
    digest, distinct_offers, drive, gate, new_offer, read, record, row_hash,
    source_control,
)


STRIPS = GROWN / 'referee/strips_complete.json'
PERIOD = GROWN / 'referee/band.json'


def sorted_rows(rows):
    return tuple(sorted(map(tuple, rows)))


def save(path, result):
    encoded = json.dumps(result, separators=(',', ':'), sort_keys=True).encode('ascii')
    path.write_bytes(gzip.compress(encoded, mtime=0))


def coordinate_write(rows, law, specification):
    board = Roster(rows)
    _, locations = board.develop()
    names = {position: name for name, position in locations.items()}
    assert len(names) == board.n
    payer = tuple(sorted(names[tuple(position)] for position in specification['payer']))
    where = tuple(specification['third_position'])
    fresh = specification['kind'] == 'fresh'
    assert (where not in names) == fresh
    third = board.n if fresh else names[where]
    if 'paying_names' in specification:
        assert list(payer) == specification['paying_names']
        assert third == specification['third_name']
    written = tuple(sorted((*payer, third)))
    after, result = drive(rows, law, payer, written, only_inherited=True)
    assert after is not None, result
    _, next_locations = Roster(after).develop()
    assert next_locations[third] == where
    assert all(next_locations[v] == position for v, position in locations.items())
    assert not result['whole_after']['development_collisions']
    return after, result


def band(source_rows, law):
    source_strip = read(STRIPS)['trials'][0]
    assert source_strip['fork'] == 'top' and not source_strip['reverse_second']
    rows = source_rows
    approach = []
    for birth in source_strip['transcript']:
        rows, result = coordinate_write(rows, law, birth)
        approach.append(result)
    assert len(approach) == 48 and len(rows) == 312

    board = Roster(rows)
    _, locations = board.develop()
    chosen_positions = ((0, 7), (1, 7))
    chosen = tuple(sorted(v for v, pos in locations.items() if pos in chosen_positions))
    assert len(chosen) == 2 and new_offer(board, chosen) is not None
    left_out_action = new_offer(board, chosen)
    extension, receipt = drive(rows, law, chosen, left_out_action.knot)
    assert extension is not None and receipt['reason'] == EXCEPTION
    assert receipt['whole_after']['development_collisions'] == []
    assert Roster(extension).develop()[1][board.n][1] == 8
    untouched = tuple(t for t in rows if set(t).intersection(chosen))

    period = []
    for direction in read(PERIOD)['directions_in_period']:
        for birth in direction['writes']:
            rows, result = coordinate_write(rows, law, birth)
            board = Roster(rows)
            assert not set(chosen).intersection(result['written_knot'])
            assert tuple(t for t in rows if set(t).intersection(chosen)) == untouched
            assert new_offer(board, chosen) is not None
            period.append(result)
    assert len(period) == 48 and len(rows) == 360
    return {
        'source_band_clauses_uncut': True,
        'old_order_is_legal_by_additivity': True,
        'old_order_is_weakly_fair_under_exception': False,
        'old_order_reaches_six_weave': False,
        'payer_ignored_indefinitely': chosen,
        'fixed_development_locations': chosen_positions,
        'incident_knots_in_entire_old_band': untouched,
        'exception_paid_at_start_of_period_diagnostic': receipt,
        'approach': approach,
        'one_unchanged_old_period': period,
        'infinite_transport_source': str(PERIOD.with_suffix('.md').relative_to(HERE.parents[1])),
    }


def endpoints(old, source, law):
    panels = []
    for fork in old['four_children']:
        common = sorted_rows(fork['common_rows'])
        assert common == source[fork['common_written']]
        for archive in fork['oldest_schedules']:
            rows = common
            writes = []
            for paid in archive['history']:
                rows, receipt = drive(rows, law, paid['payer'], paid['written_knot'], only_inherited=True)
                assert rows is not None, receipt
                assert receipt['sha256'] == paid['branch_roster_sha256']
                writes.append(receipt)
            assert row_hash(rows) == archive['last_roster_sha256']
            assert len(rows) == archive['written']
            board = Roster(rows)
            terminal = gate(board)
            assert terminal['development_collisions'] == []
            augment, counts, payer_statuses = law.menu(board, details=True)
            assert [o for o in augment if o.source != EXCEPTION] == []
            assert all(r['status'] in ('legal_three_three_exception',
                                       'absent_from_complete_active_language') for r in payer_statuses)
            possible_next = []
            for choice in augment:
                child_rows = board.child(choice.knot)
                possible_next.append(record(choice) | {
                    'sha256': row_hash(child_rows), 'whole_after': gate(Roster(child_rows)),
                })
            panels.append({
                'fork': fork['case'], 'common_knots': common, 'fixed_common_names': Roster(common).n,
                'history': writes, 'old_terminal': terminal, 'rows_sha256': row_hash(rows),
                'augmented_menu_counts': counts, 'old_boundary_reads': payer_statuses,
                'exception_children': possible_next,
            })
    return panels


def trial_order(target_rows, law):
    raw = (SEED,)
    trace = []
    for knot in target_rows[1:]:
        board = Roster(raw)
        groups, counts = distinct_offers(board, law)
        matches = groups.get(knot, ())
        if not matches:
            return {
                'paid_prefix': trace, 'completed_original_order': False,
                'first_refused': {
                    'would_be_knot_number': board.m + 1, 'wanted_knot': knot,
                    'possible_physical_payers': [{
                        'payer': p, 'counts': [board.count[v] for v in p],
                        'old_holders': len(board.owners.get(p, ())),
                    } for p in combinations(knot, 2) if max(p) < board.n],
                    'menu_counts': counts,
                    'entire_menu': [record(choice) for group in groups.values() for choice in group],
                },
            }
        raw, detail = drive(raw, law, matches[0].payer, knot)
        assert raw is not None
        trace.append(detail | {'all_authorized_payers_for_write': [o.payer for o in matches]})
    return {'paid_prefix': trace, 'completed_original_order': True}


def target_roster(target_rows, mask, root_index):
    active = [row for i, row in enumerate(target_rows) if mask >> i & 1]
    roots = target_rows[root_index]
    names = set().union(*map(set, active))
    target_for_raw = (*roots, *sorted(names.difference(roots)))
    by_target = {original: i for i, original in enumerate(target_for_raw)}
    raw_roster = tuple(sorted(tuple(sorted(by_target[v] for v in row)) for row in active))
    return raw_roster, target_for_raw, by_target


def paid_target_path(target_rows, root_index, path, law):
    raw = (SEED,)
    target_to_raw = dict(zip(target_rows[root_index], SEED, strict=True))
    paid = []
    for row_index, target_payer in path:
        wanted = target_rows[row_index]
        unseen = set(wanted).difference(target_to_raw)
        if unseen:
            new, = unseen
            target_to_raw[new] = len(target_to_raw)
        payer = tuple(sorted(target_to_raw[v] for v in target_payer))
        row = tuple(sorted(target_to_raw[v] for v in wanted))
        raw, receipt = drive(raw, law, payer, row)
        assert raw is not None
        paid.append(receipt | {'target_roster_knot': wanted, 'target_roster_payer': target_payer})
    return {'trace': paid, 'target_to_raw': target_to_raw, 'whole_after': gate(Roster(raw))}


def all_orders(target_rows, law):
    results = []
    complete = (1 << len(target_rows)) - 1
    for root_index, root in enumerate(target_rows):
        # The law sees no names. One mapping of the starting triple to 0,1,2
        # represents all six mappings. Marked identities on the other rows stay fixed.
        masks = {1 << root_index: (1, 1)}
        paths = {1 << root_index: ()}
        levels = []
        for age in range(1, len(target_rows) + 1):
            if not masks:
                break
            levels.append({'knots': age, 'reachable_subsets': len(masks),
                           'write_orders': sum(v[0] for v in masks.values()),
                           'payer_orders': sum(v[1] for v in masks.values()),
                           'target_subset_masks': sorted(masks)})
            if complete in masks:
                break
            reached = defaultdict(lambda: [0, 0])
            next_paths = {}
            for mask, (write_orders, payer_orders) in sorted(masks.items()):
                raw, target_for_raw, by_target = target_roster(target_rows, mask, root_index)
                board = Roster(raw)
                gate(board)
                groups, _ = distinct_offers(board, law)
                for i, target in enumerate(target_rows):
                    if mask >> i & 1:
                        continue
                    missing = set(target).difference(by_target)
                    if len(missing) > 1:
                        continue
                    raw_next = tuple(sorted(by_target[v] if v in by_target else board.n for v in target))
                    matches = groups.get(raw_next, ())
                    if matches:
                        child = mask | 1 << i
                        reached[child][0] += write_orders
                        reached[child][1] += payer_orders * len(matches)
                        raw_payer = matches[0].payer
                        target_payer = tuple(sorted(target_for_raw[v] for v in raw_payer))
                        next_paths.setdefault(child, (*paths[mask], (i, target_payer)))
            masks, paths = reached, next_paths
        results.append({
            'first_target_roster_knot': root, 'initial_relabellings_represented': 6,
            'levels': levels, 'completed': complete in masks,
            'paid_complete_path': (paid_target_path(target_rows, root_index, paths[complete], law)
                                   if complete in masks else None),
        })
    return results


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=HERE / 'controls.json.gz')
    args = parser.parse_args()
    start = perf_counter()
    law = Law()
    old = read(PREVIOUS_RUN)
    source_rows, source_replay = source_control(law)
    source_at_3 = sorted_rows([SEED, *[r['written_knot'] for r in source_replay[:2]]])
    sources = {3: source_at_3, 264: source_rows}
    recorded_source = old['source_history_through_264']
    assert len(source_replay) == len(recorded_source) == 263
    assert [row['sha256'] for row in source_replay[:-1]] == [
        row['before_roster_sha256'] for row in recorded_source[1:]
    ]
    for fresh, recorded in zip(source_replay, recorded_source, strict=True):
        for key in ('payer', 'third', 'written_knot'):
            assert json.dumps(fresh[key]) == json.dumps(recorded[key])

    at_band = perf_counter()
    band_result = band(source_rows, law)
    at_reorder = perf_counter()
    seam = read(SEAM)['certificates']['coincident_development']
    target_rows = (SEED, *map(tuple, seam['writes']))
    fixed_trace = trial_order(target_rows, law)
    different_orders = all_orders(target_rows, law)
    at_terminals = perf_counter()
    old_endpoints = endpoints(old, sources, law)
    result = {
        'inputs': {str(p.relative_to(HERE.parents[1])): digest(p) for p in (PREVIOUS_RUN, SEAM, STRIPS, PERIOD)},
        'language': law.base.bindings,
        'source_control': source_replay,
        'band': band_result,
        'original_sixteen': {'target_rows': target_rows, 'fixed_trace': fixed_trace,
                             'all_orders_all_possible_seed_rows': different_orders,
                             'target_whole_gate_independent_of_reach': gate(Roster(sorted_rows(target_rows)))},
        'old_endpoints': old_endpoints,
        'seconds': {'source': at_band - start, 'band': at_reorder - at_band,
                    'exact_sixteen': at_terminals - at_reorder, 'old_endpoints': perf_counter() - at_terminals},
    }
    destination = args.out
    save(destination, result)
    print('Old period',len(band_result['one_unchanged_old_period']), 'missed payer',band_result['payer_ignored_indefinitely'])
    print('Old sixteen', fixed_trace.get('first_refused', {}).get('would_be_knot_number'),
          'all roots deepest', [x['levels'][-1]['knots'] for x in different_orders],
          'completed', sum(x['completed'] for x in different_orders))
    print('Old endpoints', [(x['old_terminal']['knots'], len(x['exception_children'])) for x in old_endpoints])
    print(destination, digest(destination), result['seconds'])


if __name__ == '__main__':
    main()
