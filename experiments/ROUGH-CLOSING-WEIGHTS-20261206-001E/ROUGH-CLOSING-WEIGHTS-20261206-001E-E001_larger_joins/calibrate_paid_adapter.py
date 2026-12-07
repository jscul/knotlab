"""Replay a sealed paid parent witness and miss through the new bank schema."""

from functools import partial
from time import perf_counter

from earlier import ARTIFACTS, OLD_ROUGH, ROOT, file_sha, object_sha, read, save
from faithful_replay import NativeReplay
from matched_width import paid_controls
from paid_search import older_parent


def one(roster, expected):
    start = perf_counter()
    source_path = OLD_ROUGH / 'screens' / f'{roster}.json.gz'
    prior_path = OLD_ROUGH / 'paid' / roster / '01.json.gz'
    source, prior = read(source_path), read(prior_path)
    previous, = prior['results']
    assert previous['outcome'] == expected
    role, = (r for r in source['passing_candidates'] if r['case_id'] == previous['case_id'])
    source['bank'] = {'counters': source.pop('counts')}
    base = tuple(map(tuple, source['base']))
    refs = {'screen_sha256': file_sha(source_path), 'prior_paid_sha256': file_sha(prior_path)}
    converted, replay = older_parent(source, role, refs, partial(paid_controls, NativeReplay(base)))
    actual, = replay['results']
    assert actual['outcome'] == previous['outcome'] and actual['case_id'] == previous['case_id']
    assert replay['upstream_counts'] == source['bank']['counters'] and 'counts' not in source
    assert replay['paid_top'] == prior['paid_top'] == bool(converted)
    if converted is not None:
        before, after = (r['top']['winner'] for r in (previous, actual))
        for key in ('tape', 'axes', 'losses'):
            assert object_sha(before['proposal'][key]) == object_sha(after['proposal'][key])
    else:
        assert actual['top']['counts'] == previous['top']['counts']
        assert all(a['counts'] == b['counts'] for a, b in zip(actual['parent_sides'], previous['parent_sides'], strict=True))
    return {'roster': roster, 'case': actual['case_id'], 'verdict': actual['outcome'],
            'source': str(source_path.relative_to(ROOT)), 'prior_receipt': str(prior_path.relative_to(ROOT)),
            'input_hashes': refs, 'document_without_counts_passed': True, 'seconds': perf_counter() - start}


def main():
    values = [one('rough-01-47', 'paid_top'), one('rough-00-80', 'no_paid_top_in_bound')]
    receipt = ARTIFACTS / 'calibration/paid_bank_adapter.json'
    save(receipt, {'archived_controls': values, 'unchanged_paid_rule': True})
    print(receipt, file_sha(receipt), values, flush=True)


if __name__ == '__main__':
    main()
