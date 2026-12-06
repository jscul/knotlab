"""Replay the recorded draws and summarize the fixed finite coverage."""

from collections import Counter
from fractions import Fraction
from random import Random
import sys
from time import perf_counter

from search import (
    HERE, START_NAMES, NativeLaw, Roster, digest, opening_receipt, rational,
    read, row_hash, save, seed, starts,
)


def validate_tape(start, record, law):
    phrase, key = seed(start.name, record['replicate'], conditional=record['conditional'])
    assert (phrase, key.hex()) == (record['seed_label'], record['seed_sha256'])
    rows = start.rows
    assert row_hash(rows) == record['starting_roster_sha256']
    random = Random(int.from_bytes(key, 'big'))
    exact = rows_uniform = 1
    knot_given_action = Fraction(1)
    actual_read_count = 0
    for number, act in enumerate(record['tape'], len(rows) + 1):
        assert act['number_of_knot_written'] == number
        board = Roster(rows)
        menu = law.menu(board)
        actual_read_count += len(board.boundary)
        i = random.randrange(len(menu.offers))
        assert len(menu.offers) == act['menu_size'] and i == act['action_index']
        chosen = menu.offers[i]
        assert (chosen.payer, chosen.third, chosen.knot) == (
            tuple(act['payer']), act['third'], tuple(act['knot'])
        )
        multiplicities = Counter(offer.knot for offer in menu.offers)
        assert act['distinct_literal_writes'] == len(multiplicities)
        assert len(act['same_write_alternative_payers']) == multiplicities[chosen.knot]
        rows = board.child(chosen.knot)
        assert row_hash(rows) == act['after_roster_sha256']
        exact *= len(menu.offers)
        rows_uniform *= len(multiplicities)
        knot_given_action *= Fraction(multiplicities[chosen.knot], len(menu.offers))
    assert record['action_path_probability_given_start'] == [1, exact]
    assert record['literal_write_path_probability_given_start'] == rational(knot_given_action)
    assert record['row_uniform_literal_path_probability_given_start'] == [1, rows_uniform]
    assert record['last_roster_sha256'] == row_hash(rows)
    board = Roster(rows)
    last = law.menu(board, details=True)
    assert last.summary == record['last_menu_counts']
    if record['stop'] == 'terminal':
        assert not last.offers
        assert record['terminal']['unfinished'] and record['terminal']['sha256'] == row_hash(rows)
        rows_verified = len(last.details)
    else:
        assert last.offers and record['births_taken'] == record['horizon']
        rows_verified = 0
    return {'sampled_steps_replayed': len(record['tape']),
            'checked_rooted_views': actual_read_count + len(last.details),
            'terminal_payers_rechecked': rows_verified}


def summarize_tapes(records):
    ages = [64, 65, 384]
    return {'sample_size': len(records), 'terminal_count': sum(a['stop'] == 'terminal' for a in records),
            'histogram_additional_births': sorted(Counter(a['births_taken'] for a in records).items()),
            'checkpoints': {age: {'reached': sum(a['checkpoints'][str(age)]['reached'] for a in records),
                                 'still_has_legal_move': sum(a['checkpoints'][str(age)]['has_legal_next']
                                                             for a in records)} for age in ages},
            'maximum_elapsed_seconds': max(a['seconds'] for a in records),
            'sum_elapsed_seconds': sum(a['seconds'] for a in records)}


def main():
    begin = perf_counter()
    law = NativeLaw()
    sources = starts()
    opening = {name: opening_receipt(start, law) for name, start in sources.items()}
    files = {}
    records = {}
    census = {}
    rechecked = Counter()
    for name in START_NAMES:
        paths = [HERE / 'tails' / f'{name}-{i}.json.gz' for i in range(8)]
        records[name] = []
        for i, path in enumerate(paths):
            tape = read(path)
            assert tape['replicate'] == i and not tape['conditional'] and tape['horizon'] == 384
            rechecked.update(validate_tape(sources[name], tape, law))
            records[name].append(tape)
            files[str(path.relative_to(HERE))] = digest(path)
        path = HERE / 'bfs' / f'{name}.json.gz'
        census[name] = read(path)
        files[str(path.relative_to(HERE))] = digest(path)
    conditional = HERE / 'tails' / 'reference65-0.json.gz'
    reference = read(conditional)
    assert reference['conditional'] and reference['horizon'] == 384
    rechecked.update(validate_tape(sources['reference65'], reference, law))
    files[str(conditional.relative_to(HERE))] = digest(conditional)
    no_exposed_plus_64 = {}
    for name in START_NAMES[1:]:
        no_exposed_plus_64[name] = (
            not census[name]['first_complete_frontier_live_at_64']
            and not any(a['checkpoints']['64']['has_legal_next'] for a in records[name])
        )
        assert no_exposed_plus_64[name]

    bounded = {}
    for name, result in census.items():
        last = result['layers'][-1]
        bounded[name] = {k: result[k] for k in ('start_knots', 'scanned_parents', 'occupied_action_edges',
                        'stop', 'complete_menus_through_additional_birth', 'seconds')}
        bounded[name]['classes_in_each_completed_layer'] = [a['complete_arrived_classes']
                                                            for a in result['layers'] if a['fully_scanned']]
        bounded[name]['last_scanned_layer'] = last
    independent = HERE / 'seed_audit.json.gz'
    files[str(independent.relative_to(HERE))] = digest(independent)
    result = {
        'input_receipts': files,
        'physical_openings_with_all_paid_choices_from_ABC': opening,
        'unrestricted_breadth_first': bounded,
        'unconditional_uniform_tails': {label: summarize_tapes(batch) for label, batch in records.items()},
        'conditional_reference_tail': {k: reference[k] for k in ('start_knots', 'replicate',
            'starting_roster_sha256', 'births_taken', 'last_knots', 'stop', 'seed_sha256',
            'action_path_probability_given_start', 'literal_write_path_probability_given_start', 'seconds')},
        'archived_starts_no_exposed_live_roster_after_64': no_exposed_plus_64,
        'actual_replay_counts_including_conditional': rechecked,
        'uniform_action_order': '(increasing written knot, increasing unordered payer)',
        'random_implementation': 'CPython random.Random (MT19937), randrange on full legal list, big-endian unsigned SHA-256 seed',
        'python_version': sys.version,
        'seconds': perf_counter() - begin,
    }
    out = HERE / 'summary.json.gz'
    save(out, result)
    print('Replayed', dict(rechecked), out, digest(out), result['seconds'])


if __name__ == '__main__':
    main()
