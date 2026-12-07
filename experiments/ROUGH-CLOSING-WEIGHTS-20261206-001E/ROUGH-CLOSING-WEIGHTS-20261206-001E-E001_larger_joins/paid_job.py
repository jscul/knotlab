"""Use one worker to attempt the frozen paid list in its exact order."""

from resource import RUSAGE_SELF, getrusage

from earlier import ARTIFACTS, file_sha, read, save
from job import paths
from paid_search import attempt


MARKER = ARTIFACTS / 'paid' / 'first_verified.json'
PLAN = ARTIFACTS / 'paid_plan.json'


def cases():
    for row in read(PLAN)['ordered_available_paid_rows']:
        yield row['case'], row


def run(case, payload):
    cell, position = payload['cell'], payload['position']
    target = ARTIFACTS / 'paid' / cell / f'{position:04d}.json.gz'
    if MARKER.exists() and read(MARKER)['case'] != case:
        return {'status': 'not_opened_after_verified_witness', 'previous_witness': read(MARKER)['case']}
    bank, docket = paths(cell)
    binding = {'bank_sha256': file_sha(bank), 'docket_sha256': file_sha(docket)}
    assert binding == payload['binding']
    if target.exists():
        result = read(target)
        assert result['bindings'] == binding
    else:
        source = read(bank)
        d = read(docket)
        assert d['bank_artifact_sha256'] == binding['bank_sha256'] and position in d['fixed_upper_search_positions']
        row = d['docket'][position - 1]
        i, j = row['ordered_role_ids']
        result = attempt(source, row, source['roles'][i], source['roles'][j], binding)
        result['peak_rss_kib'] = getrusage(RUSAGE_SELF).ru_maxrss
        save(target, result)
    digest = file_sha(target)
    if result['status'] == 'full_paid_fourth_level':
        verified = {'case': case, 'cell': cell, 'position': position, 'sha256': digest,
                    'receipt': str(target), 'binding': binding}
        if MARKER.exists():
            assert read(MARKER) == verified
        else:
            save(MARKER, verified)
    return {'status': result['status'], 'elapsed_seconds': result['elapsed_seconds'],
            'parent_status': [e['results'][0]['outcome'] for e in result['parent_checks']],
            'counts': result.get('counts', {}), 'receipt': str(target), 'receipt_sha256': digest}
