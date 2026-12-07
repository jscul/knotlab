"""Recover both old-third prebirth words for already issued physical parents."""

from argparse import ArgumentParser
import json
from pathlib import Path
from time import perf_counter

from fifth_fast_paid_job import EarlierWords, exact_only
from fourth_archive import RESULTS, ROOT, faithful_replay, file_sha, matched_width, object_sha, read, save


PARTIAL = RESULTS / 'accelerated/partial'
SAVED = RESULTS / 'accelerated/completed_partial_prebirths.json.gz'
PLAN = RESULTS / 'w100-s00-n640-C-topology_paid.json'


def normal(value):
    return json.loads(json.dumps(value))


def history(record):
    attrs = ('birth', 'payer', 'third', 'fresh', 'knot', 'payer_indices')
    return normal([[row[k] for k in attrs] for row in record['trace']])


def check_again(actual, expected):
    assert actual['passes'] and expected['passes'] and actual['decoded_comparisons'] == expected['decoded_comparisons']
    assert actual['literal'].keys() == expected['literal'].keys()
    for label, receipt in actual['literal'].items():
        assert normal(receipt['stage']) == expected['literal'][label]['stage']
        assert history(receipt) == history(expected['literal'][label])
    for key in ('final_forks', 'earlier_forks', 'nested_forks'):
        assert actual[key].keys() == expected[key].keys()
        for label, fork in actual[key].items():
            prior = expected[key][label]
            assert all(normal(fork[k]) == prior[k] for k in ('anchor', 'private', 'mark_age', 'reinstall_payer', 'encoded_axes'))
            assert history({'trace': fork['sponsors']}) == history({'trace': prior['sponsors']})
            assert fork['arms'].keys() == prior['arms'].keys()
            for arm, receipt in fork['arms'].items():
                assert receipt['passes'] and history(receipt) == history(prior['arms'][arm])
                assert normal(receipt['lifted']) == prior['arms'][arm]['lifted']


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('--output', type=Path, default=SAVED)
    dest = cli.parse_args().output
    started = perf_counter()
    ref = read(PLAN)['future_paid_cases'][0]['bank']
    assert file_sha(ROOT/ref['file']) == ref['sha256']
    bank = read(ROOT/ref['file'])
    n, base = bank['n'], tuple(map(tuple, bank['base']))
    assert object_sha(base) == bank['base_sha256']
    observer = EarlierWords()
    reached, unique = [], {}
    assert not dest.exists()

    def verify(native, moves, axes, raw, expected):
        tape = tuple((tuple(pair), third, fresh) for pair, third, fresh in moves)
        signed = raw['signs']
        cuts = {label: tuple(cut) for label, cut in raw['interventions'].items()}
        key = object_sha([tape, axes, cuts, signed])
        if key not in unique:
            replay = matched_width.paid_controls(native, n, base, tape, tuple(axes), signed, cuts)
            check_again(replay, expected)
            unique[key] = {'receipt': replay, 'writes': len(tape), 'decoded_comparisons': replay['decoded_comparisons']}
        else:
            check_again(unique[key]['receipt'], expected)
        return key

    def third(native, result):
        win = result['results'][0]['top']['winner']
        parts = [verify(native, p['physical_parent']['moves'], p['physical_parent']['axes'], p['signed'], p['paid'])
                 for p in win['both_paid_parents']]
        p = win['proposal']
        return {'earliest_paid_histories': parts, 'completed_third': verify(native, p['tape'], p['axes'], win['raw'], win['paid'])}

    with exact_only(observer):
        native = faithful_replay.NativeReplay(base)
        for file in sorted(PARTIAL.glob('*/*.json.gz')):
            data = read(file)
            assert data['actually_paid']
            result = data['scientific_result']
            if file.name.startswith('third-'):
                scopes = third(native, result)
            else:
                win = result['verified']
                p = win['proposal']
                scopes = {'earlier_paid_thirds': [third(native, x) for x in result['parent_checks']],
                          'completed_fourth': verify(native, p['tape'], p['axes'], win['raw'], win['paid'])}
            reached.append({'source': str(file.relative_to(ROOT)), 'sha256': file_sha(file), 'checked': scopes})
    distinct = {key: {k: v for k, v in row.items() if k != 'receipt'} for key, row in unique.items()}
    result = {'source_bank': ref, 'physical_lower_sha256': object_sha(base), 'issued_subreceipts': reached,
              'distinct_replayed_comparators': distinct,
              'literal_old_word_observations': list(observer.rows.values()), 'new_offers_scored': 0,
              'seconds': perf_counter() - started}
    save(dest, result)
    print(dest, file_sha(dest), len(reached), len(unique), len(observer.rows), result['seconds'], flush=True)


if __name__ == '__main__':
    main()
