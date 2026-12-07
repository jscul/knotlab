"""Run the bound fifth-level payment list in order."""

from pathlib import Path
from time import perf_counter

from fifth_payment import actual_fourth, try_fifth
from fifth_source import OLD_W
from fourth_archive import RESULTS, ROOT, file_sha, object_sha, paid_search, read, save


active = 'saved_paid.json'
MARKER = RESULTS / 'paid' / 'first_verified.json'


def setup(params):
    global active
    active = params.get('plan', active)
    assert Path(active).name == active and active.endswith('.json')


def cases():
    for row in read(RESULTS / active)['future_paid_cases']:
        yield row['case'], row


def indexed(k, receipt):
    return receipt['fourth_signed_reads'][str(k)]


def as_paid(side, doc, inherited, bank):
    i, j = side['ordered_role_ids']
    witness = read(OLD_W)
    if (witness['conditional_route_row']['ordered_role_ids'] == [i, j] and
            witness['bindings']['bank_sha256'] == bank):
        physical = witness['verified']
        return actual_fourth(physical), {'previous_fully_paid_witness': str(OLD_W.relative_to(ROOT)), 'sha256': file_sha(OLD_W)}
    paid = paid_search.attempt(doc, side, doc['roles'][i], doc['roles'][j], inherited)
    if paid['status'] != 'full_paid_fourth_level':
        return None, paid
    physical = paid['verified']
    table = physical['raw']['table']
    if not (table['before_full'] and len(table['after_missing']) == 2):
        return None, paid | {'fifth_input': 'first_completed_parent_lacks_the_exact_two_word_reading'}
    return actual_fourth(physical), paid


def run(case_id, payload):
    if MARKER.exists() and read(MARKER)['case'] != case_id:
        return {'status': 'unopened_after_first_witness', 'witness': read(MARKER)['case']}
    started = perf_counter()
    source, bank = (ROOT / payload[k]['file'] for k in ('source', 'bank'))
    assert file_sha(source) == payload['source']['sha256'] and file_sha(bank) == payload['bank']['sha256']
    evidence, original = read(source), read(bank)
    merged_pins = evidence['fifth_signed'][payload['signed_position'] - 1]
    assert not merged_pins['failed'] and original['base_sha256'] == evidence['base_sha256']
    if 'counts' not in original and 'bank' not in original:
        original['counts'] = original.get('inventory', {})
    drawings, paid_status = [], []
    bound = {'bank_sha256': file_sha(bank), 'source_sha256': file_sha(source)}
    verdict = 'fourth_parent_unavailable_in_bound'
    output = RESULTS / 'paid' / f'{case_id}.json.gz'
    parents = [indexed(k, evidence) for k in merged_pins['fourth_indices']]
    for side in parents:
        earned, details = as_paid(side, original, bound, bound['bank_sha256'])
        paid_status.append(details)
        if earned is None:
            break
        drawings.append(earned)
    else:
        base = tuple(map(tuple, original['base']))
        assert object_sha(base) == original['base_sha256']
        cooked = try_fifth(original['n'], base, drawings, dict(merged_pins['original_pins']), tuple(merged_pins['shared']))
        verdict = cooked['stage']
    receipt = {'status': verdict, 'parents': paid_status, 'actually_paid_parents': len(drawings), 'bound': payload,
               'original_pins': merged_pins, 'elapsed_seconds': perf_counter()-started}
    if len(drawings) == 2:
        receipt['fifth'] = cooked
    assert not output.exists()
    save(output, receipt)
    ref = {'case': case_id, 'path': str(output.relative_to(ROOT)), 'sha256': file_sha(output), 'status': verdict,
           'actually_paid_parents': len(drawings), 'elapsed_seconds': receipt['elapsed_seconds']}
    if verdict == 'fully_paid_fifth_level':
        assert not MARKER.exists()
        save(MARKER, ref)
    return ref
