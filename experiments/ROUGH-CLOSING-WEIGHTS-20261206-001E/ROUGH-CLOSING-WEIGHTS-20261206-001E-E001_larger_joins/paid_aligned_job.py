"""Continue the unchanged paid docket with the actual marked parent signs."""

from resource import RUSAGE_SELF, getrusage

from earlier import ARTIFACTS, file_sha, object_sha, read, save
from job import paths
from paid_search import attempt


PLAN = ARTIFACTS / 'paid_plan.json'
DEVIATION = ARTIFACTS / 'paid_aligned_plan.json'
OUTPUT = ARTIFACTS / 'paid_aligned'
MARKER = OUTPUT / 'first_verified.json'


def cases():
    correct = read(DEVIATION)
    assert file_sha(PLAN) == correct['original_plan_sha256']
    planned = read(PLAN)['ordered_available_paid_rows']
    representatives = [row['case'] for row in planned]
    cutoff = representatives.index(correct['first_affected_case'])
    assert representatives[cutoff:] == correct['ordered_remaining_cases']
    for row in planned[cutoff:]:
        yield row['case'], row


def confirm_same_physical_prefix(old, new):
    assert object_sha(old['elected_parent_tapes']) == object_sha(new['elected_parent_tapes'])
    assert old['outer_spellings_in_named_menu'] == new.get('outer_spellings_in_named_menu')
    old_rows = old['raw_attempts']
    new_rows = new['raw_attempts'] + ([new['verified']] if new['verified'] else [])
    for old_row, new_row in zip(old_rows[:len(new_rows)], new_rows, strict=True):
        for k in ('serial_order', 'tape', 'axes', 'third', 'outputs'):
            assert object_sha(old_row['proposal'][k]) == object_sha(new_row['proposal'][k])
    return {'same_elected_parents': True, 'same_physical_tape_and_order_for_all_reached_corrected_offers': len(new_rows)}


def run(case, row):
    cell, rank = row['cell'], row['position']
    if MARKER.exists() and read(MARKER)['case'] != case:
        return {'status': 'not_opened_after_verified_witness', 'previous_witness': read(MARKER)['case']}
    target = OUTPUT / cell / f'{rank:04d}.json.gz'
    bank, docket = paths(cell)
    expected = {'bank_sha256': file_sha(bank), 'docket_sha256': file_sha(docket)}
    assert expected == row['binding']
    if target.exists():
        result = read(target)
        assert result['bindings'] == expected
    else:
        source, d = read(bank), read(docket)
        assert d['bank_artifact_sha256'] == expected['bank_sha256'] and rank in d['fixed_upper_search_positions']
        geometry = d['docket'][rank-1]
        left, right = (source['roles'][i] for i in geometry['ordered_role_ids'])
        result = attempt(source, geometry, left, right, expected)
        corrected = read(DEVIATION)
        if case == corrected['first_affected_case']:
            old = ARTIFACTS / corrected['original_wrong_sign_receipt']
            assert file_sha(old) == corrected['original_wrong_sign_receipt_sha256']
            result['same_as_original_physical_offer_prefix'] = confirm_same_physical_prefix(read(old), result)
        result['peak_rss_kib'] = getrusage(RUSAGE_SELF).ru_maxrss
        save(target, result)
    digest = file_sha(target)
    if result['status'] == 'full_paid_fourth_level':
        winner = {'case': case, 'cell': cell, 'position': rank, 'sha256': digest,
                  'receipt': str(target), 'binding': expected}
        if MARKER.exists():
            assert read(MARKER) == winner
        else:
            save(MARKER, winner)
    return {'status': result['status'], 'elapsed_seconds': result['elapsed_seconds'],
            'parent_status': [old['results'][0]['outcome'] for old in result['parent_checks']], 'counts': result.get('counts', {}),
            'receipt': str(target), 'receipt_sha256': digest}
