"""Test the first controlled parent tapes and their fixed two-write continuations."""

from argparse import ArgumentParser
from collections import Counter
from dataclasses import asdict
from functools import lru_cache, partial
from resource import RUSAGE_SELF, getrusage
from sys import modules
from time import perf_counter
from unittest.mock import patch

from earlier import ARTIFACTS, file_sha, object_sha, paid_join, read, save
from faithful_replay import NativeReplay, fresh_refusal, held_pairs, menus, search
from job import cases, paths
from matched_width import paid_controls
from pair_bank import STRATA
from parent_polarity import parent_readings, signed_output_table, supported_words
from wide_reading import exact_table, independent_words


def converted(winner):
    proposal = winner['proposal']
    moves = proposal['tape']
    cuts = tuple(i for i, birth in winner['raw']['interventions'].values() if i is not None)
    ancestors = tuple(sorted({p['mark'] for p in proposal['parents']} | {a for p in proposal['parents'] for a in p['ancestors']}))
    assert len(set(cuts)) == 8
    return menus.Branch(moves, proposal['third'], proposal['axes'], proposal['losses'], cuts, len(moves), ancestors, (), None, 'depth_three')


def older_parent(base_doc, proof, binding, paid):
    # The archived replay records its source counts alongside the scientific result.
    # The newer role-bank receipt stores the same context inside its bank section.
    if 'counts' not in base_doc:
        base_doc = base_doc | {'counts': base_doc['bank']['counters']}
    with patch.object(search, 'controls', paid):
        out = paid_join.paid_one(base_doc, proof, binding)
    if out['paid_top']:
        winner = out['results'][0]['top']['winner']
        assert winner['raw']['width_above_both_parent_readings'] and winner['raw']['measured_grown_same_original']
        if all(s['distinct_fixed_original_four_to_three']['passes'] for s in winner['raw']['signs']):
            return converted(winner), out
    return None, out


def surviving_output(base, proposal, measured):
    assert measured['relative_parent_signs_aligned'] and measured['measured_grown_same_original']
    tape, output = proposal['tape'], proposal['third']
    mate, = set(tape[-1][0]) - {output}
    real = base + menus.laws(tape)
    occurrences = tuple(row for row in real if output in row)
    assert occurrences == menus.laws(tape[-2:]) and all(mate in row for row in occurrences)
    pay = tuple(sorted((mate, output)))
    assert pay in held_pairs(real) and fresh_refusal(real, pay) is None
    return {'new_output': output, 'common_companion': mate, 'both_incident_knots': occurrences,
            'held_pair_for_a_further_fresh_birth': pay,
            'fixed_original_survival_for_every_preloss_assignment': True,
            'universal_reversal': 'Under either lost measured word the companion has its designated sign. Reverse the fresh output only. Both incident knots then contain opposite values.',
            'further_actual_offer_drawn_or_written': False}


def attempt(base_doc, geometry_row, left, right, bindings):
    begin = perf_counter()
    n, base = base_doc['n'], tuple(map(tuple, base_doc['base']))
    assert object_sha(base) == base_doc['base_sha256'] and not geometry_row['failed_pre_top_criteria']
    pins = dict(geometry_row['signed']['nominated_original_pins'])
    x = geometry_row['shared']
    shared = (x, pins[x])
    paid = partial(paid_controls, NativeReplay(base))
    parents, older = [], []
    for side in (left, right):
        proposed, result = older_parent(base_doc, side['proof'], bindings, paid)
        older.append(result)
        if proposed is None:
            return {'status': 'earlier_depth_three_tape_unavailable_in_bound', 'conditional_route_row': geometry_row,
                    'parent_checks': older, 'elapsed_seconds': perf_counter()-begin, 'bindings': bindings}
        parents.append(proposed)
    assert not set(parents[0].cuts) & set(parents[1].cuts)
    assert {v for v in parents[0].axes if v < n} & {v for v in parents[1].axes if v < n} == {x}
    polarity = parent_readings(n, base, parents, pins)
    if not (polarity['both_words_reached'] and polarity['agreed']):
        return {'status': 'paid_parent_outputs_fail_the_shared_signed_reading', 'conditional_route_row': geometry_row,
                'parent_checks': older, 'elected_parent_tapes': [asdict(p) for p in parents], 'parent_polarity': polarity,
                'elapsed_seconds': perf_counter()-begin, 'bindings': bindings}
    top = sorted(menus.top_menu(n, base, parents, pins, polarity['top_output_sign']),
                 key=lambda p: (p['serial_order'], p['tape'][-2:]))
    raw_rows, counters, checked = [], Counter(), set()
    verified = None
    exact = lru_cache(maxsize=32)(exact_table)
    for proposal in top:
        key = (proposal['tape'], tuple(p['mark'] for p in proposal['parents']))
        if key in checked:
            continue
        checked.add(key)
        tape = proposal['tape']
        marks = {f'birth_{p["mark"]}': (None, p['mark']) for p in proposal['parents']}
        marks.update((f'lower_{index}', (index, None)) for p in proposal['parents'] for index in p['cuts'])
        assert len(marks) == 18
        cheap = search.cheap_roles(base, tape, marks)
        if cheap:
            counters['failed_unchanged_payer_or_fresh_gate'] += 1
            raw_rows.append({'proposal': proposal, 'first_refusal': cheap})
            continue
        before_signs = signed_output_table(base + menus.laws(tape[:-1]), proposal['outputs'], pins)
        assert supported_words(before_signs) == tuple(frozenset([w]) for w in polarity['expected_output_words'])
        cohort = {'proposal': proposal, 'physical_output_signs_before_closing': before_signs}
        with patch.object(modules['readout'], 'exact_table', exact):
            measured = search.top_raw(n, base, proposal, shared)
        if not measured['passes']:
            counters[measured['stage']] += 1
            raw_rows.append(cohort | {'raw': measured})
            continue
        if not measured['width_above_both_parent_readings'] or not measured['measured_grown_same_original']:
            counters['width_or_new_output_failure'] += 1
            raw_rows.append(cohort | {'raw': measured})
            continue
        if any(not r['distinct_fixed_original_four_to_three']['passes'] or
               r['distinct_fixed_original_four_to_three']['complete_original'] == r['original'] for r in measured['signs']):
            counters['distinct_four_to_three_failure'] += 1
            raw_rows.append(cohort | {'raw': measured})
            continue
        if counters['used_full_comparator'] >= 8:
            counters['qualifier_after_comparator_limit'] += 1
            raw_rows.append(cohort | {'raw': measured})
            continue
        counters['used_full_comparator'] += 1
        paid_top = paid(n, base, tape, proposal['axes'], measured['signs'], measured['interventions'])
        if not paid_top['passes']:
            counters[paid_top['stage']] += 1
            raw_rows.append(cohort | {'raw': measured, 'paid': paid_top})
            continue
        independent = independent_words(n, base, proposal, measured)
        verified = cohort | {'raw': measured, 'paid': paid_top, 'independent': independent,
                    'surviving_output_and_recurrence': surviving_output(base, proposal, measured)}
        break
    return {'status': 'full_paid_fourth_level' if verified else 'fixed_upper_menu_finished', 'conditional_route_row': geometry_row,
            'parent_checks': older, 'elected_parent_tapes': [asdict(p) for p in parents], 'outer_spellings_in_named_menu': len(top),
            'tested_distinct_top_spellings': len(checked), 'counts': counters, 'raw_attempts': raw_rows,
            'parent_polarity': polarity, 'verified': verified, 'elapsed_seconds': perf_counter()-begin, 'bindings': bindings}


def plans():
    for cell, _ in cases():
        banks, pairs = paths(cell)
        if not pairs.exists():
            yield cell, None
            continue
        meta = read(pairs)
        assert meta['bank_artifact_sha256'] == file_sha(banks)
        yield cell, tuple(meta['docket'][n - 1] for n in meta['fixed_upper_search_positions'])


def main():
    p = ArgumentParser(description=__doc__)
    modes = p.add_mutually_exclusive_group(required=True)
    modes.add_argument('--show-docket', action='store_true')
    modes.add_argument('--candidate', nargs=2, metavar=('CELL', 'POSITION'))
    modes.add_argument('--start-ordered-list', action='store_true')
    a = p.parse_args()
    plan = dict(plans())
    if a.show_docket:
        print({k: [(r['position'], r['stratum']) for r in rows] if rows is not None else None for k, rows in plan.items()})
        return
    assert all(rows is not None for rows in plan.values()), 'The frozen source stage is still incomplete'
    schedule = [(name, row) for grade in STRATA for name, rows in plan.items() for row in rows if row['stratum'] == grade]
    for cell, row in schedule:
        banks, pairs = paths(cell)
        position = row['position']
        target = ARTIFACTS / 'paid' / cell / f'{position:04d}.json.gz'
        bound = {'bank_sha256': file_sha(banks), 'docket_sha256': file_sha(pairs)}
        if target.exists():
            out = read(target)
            assert out['bindings'] == bound
        else:
            if not a.start_ordered_list:
                assert (cell, str(position)) == tuple(a.candidate), 'A previous paid row still requires its result'
            b = read(banks)
            i, j = row['ordered_role_ids']
            out = attempt(b, row, b['roles'][i], b['roles'][j], bound)
            out['peak_rss_kib'] = getrusage(RUSAGE_SELF).ru_maxrss
            save(target, out)
            print('paid', cell, position, out['status'], out['elapsed_seconds'], flush=True)
            if not a.start_ordered_list:
                return
        if out['status'] == 'full_paid_fourth_level':
            return


if __name__ == '__main__':
    main()
