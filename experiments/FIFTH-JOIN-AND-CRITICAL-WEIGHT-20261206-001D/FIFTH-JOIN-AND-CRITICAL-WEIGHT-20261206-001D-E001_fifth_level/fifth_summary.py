"""Collect the exact offered, visited, paid, capped and unopened denominators."""

from collections import Counter
import json

from fifth_growth import OUT as GROWTH
from fifth_large_sources import PLAN as LARGE_PLAN
from fourth_archive import RESULTS, ROOT, file_sha, read, save


def binding(p):
    return {'path': str(p.relative_to(ROOT)), 'sha256': file_sha(p)}


def paid_view(folder, plan, interrupted=None):
    output = RESULTS / folder
    ticket = RESULTS / plan
    if not ticket.exists():
        return None
    rows = read(ticket)['future_paid_cases']
    ledger = output / 'results.jsonl'
    if ledger.exists():
        latest = {i['case']: i for line in ledger.read_text().splitlines() if (i := json.loads(line))}
    else:
        latest = {}
    actual = []
    for p in rows:
        l = latest.get(p['case'])
        value = l['result'] if l else None
        if value:
            status = value['status']
        elif l:
            status = l['status']
        elif interrupted:
            status = interrupted.get(p['signed_position'], 'unopened')
        else:
            status = 'unopened_or_no_case_receipt'
        if value and value.get('path'):
            disk = ROOT / value['path']
            assert file_sha(disk) == value['sha256']
        actual.append({'case': p['case'], 'position': p['signed_position'], 'status': status, 'result': value,
                       'seconds': l['seconds'] if l else None})
    assert not (set(latest)-{x['case'] for x in rows})
    return {'plan': binding(ticket), 'case_ledger': binding(ledger) if ledger.exists() else None,
            'service_log': binding(output/'runner.log') if (output/'runner.log').exists() else None,
            'terminal_service_state': read(output/'state.json') if (output/'state.json').exists() else None,
            'cases': actual, 'by_disposition': Counter(item['status'] for item in actual)}


def larger_sources():
    stage = RESULTS / 'native_1280_source_run'
    ledger = stage/'results.jsonl'
    state = read(stage/'state.json') if (stage/'state.json').exists() else None
    recorded = {x['case']: x for line in ledger.read_text().splitlines() if (x := json.loads(line))} if ledger.exists() else {}
    cases = []
    for f in read(LARGE_PLAN)['opened_frames']:
        name = f['frame']
        row = recorded.get(name)
        native = row['result'] if row else None
        if native and native.get('bank'):
            disk = ROOT / native['bank']
            assert file_sha(disk) == native['bank_sha256']
        one = RESULTS / 'sources' / f'{name}-topology.json.gz'
        cases.append({'frame': name, 'held_payers_opened': len(f['payers']),
                      'disposition': row['status'] if row else 'no_source_bank_receipt',
                      'generated_bank': native, 'topology': binding(one) if one.exists() else None})
    return {'plan': binding(LARGE_PLAN), 'terminal_service_state': state, 'cases': cases,
            'case_ledger': binding(ledger) if ledger.exists() else None}


def main():
    source_640 = RESULTS / 'sources/w100-s00-n640-C-topology.json.gz'
    mapped = read(source_640)
    winner = RESULTS / 'paid/first_verified.json'
    if winner.exists():
        ident = read(winner)
        assert file_sha(ROOT/ident['path']) == ident['sha256']
    else:
        ident = None
    w_name = RESULTS/'sources/W-literal-at-three-sizes.json.gz'
    extra = RESULTS/'native_1280_merged_paid.json'
    ports = ROOT/'research/FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001/paid_cost'
    right_file = RESULTS/'accelerated/common_right_bound.json.gz'
    right = read(right_file)
    specialist = read(ports/'right_eight.json')
    assert file_sha(ports/'right_eight.json') == right['sealed_specialist_receipt_sha256']
    assert file_sha(ports/specialist['full_receipt']) == right['sealed_specialist_full_receipt_sha256']
    assert right['covered_nominated_positions'] == [136, 142, 148, 154]
    assert right['fifth_level_offer_tests'] == 0 and len(right['covered_all_signed_source_positions']) == 270
    assert right['unsigned_route_qualifiers_outside_the_signed_cutoff'] == 652
    roles_paid = []
    for p in sorted((RESULTS/'accelerated/partial').glob('*/fourth-*.json.gz')):
        role = read(p)
        item = {'file': binding(p), 'case': p.parent.name,
                'eight_cause_role_ids': role['bound_real_role']['ordered_role_ids'],
                'actually_paid': role['actually_paid'],
                'scientific_disposition': role['scientific_result'].get('status', 'earlier_verified_parent')}
        if role['actually_paid']:
            verified = role['scientific_result']['verified']
            item |= {'actual_writes': len(verified['proposal']['tape']),
                     'width': verified['raw']['table']['width'],
                     'missing_signed_words': verified['raw']['table']['newly_excluded'],
                     'decoded_comparisons': verified['paid']['decoded_comparisons'],
                     'surviving_output': verified['surviving_output_and_recurrence']}
        roles_paid.append(item)
    assert len(roles_paid) == 2 and all(p['actually_paid'] for p in roles_paid)
    partial_file = RESULTS/'accelerated/completed_partial_prebirths.json.gz'
    authenticated = read(partial_file)
    assert len(authenticated['issued_subreceipts']) == 8 and authenticated['new_offers_scored'] == 0
    assert all(file_sha(ROOT/p['source']) == p['sha256'] for p in authenticated['issued_subreceipts'])
    assert ident is None
    refusal = {'independent_comparator_replay': binding(right_file),
               'specialist_comparator_replay': binding(ports/specialist['full_receipt']),
               'distinct_common_rights_checked': right['distinct_shared_right_searches'],
               'actual_top_payment_slots_refused_in_common_inner_third': len(right['used_paid_slots']),
               'participating_source_rows': len(right['covered_all_signed_source_positions']),
               'nominated_fifth_pairings_with_common_bound': right['covered_nominated_positions'],
               'nominee_positions_opened_in_either_paid_service': [136, 142],
               'additional_signed_pairings_excluded_by_same_bound': right['additional_signed_rows_covered'],
               'two_direction_routes_exposed_after_signed_cutoff': right['unsigned_route_qualifiers_outside_the_signed_cutoff'],
               'fifth_offers_physically_tested': right['fifth_level_offer_tests']}
    answer = {'saved_inventory': binding(RESULTS/'saved_paid.json'), 'saved_320_32_cause_route_failures': binding(RESULTS/'sources/w100-n320-route-failures.json.gz'),
              'native_one_start_growth': binding(GROWTH), 'shared_640': {'receipt': binding(source_640),
                                                                         'n': mapped['n'], 'physical_eight_roles': mapped['old_eight_roles'],
                                                                         'proposed_fourths': mapped['fourth_geometry'],
                                                                         'fifth_geometry': mapped['fifth_geometry'],
                                                                         'signed': mapped['fifth_signed_counts']},
              'W_growth_sensitivity': binding(w_name), 'larger_bounded_1280': larger_sources(),
              'full_transport_controls': [binding(ports/f'W{n}_full_replay.json.gz') for n in (640,1280)],
              '640_paid': paid_view('native_640_paid_run', 'w100-s00-n640-C-topology_paid.json',
                                    {142: 'interrupted_for_equivalent_gate_checker'}),
              '640_accelerated_paid': paid_view('native_640_paid_fast_run', 'w100-s00-n640-C-topology_paid.json',
                                                {142: 'stopped_after_separate_common_right_verification'}),
              '640_bound_common_right': refusal,
              '1280_merged_plan': binding(extra) if extra.exists() else None,
              '1280_paid': paid_view('native_1280_paid_run','native_1280_merged_paid.json'),
              'actual_fourth_parent_dispositions': roles_paid,
              'authenticated_partial_prebirths': {'receipt': binding(partial_file),
                                                  'issued_subreceipts': len(authenticated['issued_subreceipts']),
                                                  'distinct_replayed_comparators': len(authenticated['distinct_replayed_comparators']),
                                                  'old_third_prefixes_with_two_full_state_witnesses': len(authenticated['literal_old_word_observations']),
                                                  'seconds': authenticated['seconds']},
              'first_fully_paid_fifth_level': ident,
              'stochastic_upper_tapes_drawn': 0}
    location = RESULTS/'summary.json'
    save(location,answer)
    print(location,file_sha(location),flush=True)


if __name__=='__main__':
    main()
