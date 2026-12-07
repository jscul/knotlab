"""Join all source, routing, funding and upper outcomes without new proposals."""

from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path

from earlier import ARTIFACTS, ROOT, file_sha, read, save
from job import cases, lower_input, paths
from pair_bank import STRATA


def records(folder):
    path = ARTIFACTS / folder / 'results.jsonl'
    if not path.exists():
        return {}
    return {row['case']: row for line in path.read_text().splitlines() if (row := json.loads(line))}


def ref(path):
    return {'path': str(path.relative_to(ROOT)), 'sha256': file_sha(path)}


def witness_summary(marker):
    chosen = read(Path(marker['receipt']))['verified']
    move, raw, paid = (chosen[k] for k in ('proposal', 'raw', 'paid'))
    assert paid['passes'] and chosen['independent']['passes']
    assert raw['passes'] and raw['table']['canonical']['is_knot']
    assert len(move['losses']) == 2 and raw['table']['before_count'] - raw['table']['after_count'] == 2
    assert len(raw['interventions']) == 18 and len(raw['signs']) == 2
    return {'serial_order': move['serial_order'], 'total_writes': len(move['tape']),
            'parent_widths': [len(p['axes']) for p in move['parents']],
            'parent_mark_writes': [p['mark'] for p in move['parents']],
            'held_output_distinctions': move['outputs'], 'output': move['third'],
            'paying_prefix_and_closing': move['tape'][-2:], 'measured_axes': move['axes'],
            'lost_words': move['losses'], 'before_words': raw['table']['before_count'], 'after_words': raw['table']['after_count'],
            'same_original_siblings': [{k: row[k] for k in ('word', 'sibling_word', 'original')} for row in raw['signs']],
            'distinct_fixed_original_four_to_three': all(row['distinct_fixed_original_four_to_three']['passes'] for row in raw['signs']),
            'named_omissions': raw['interventions'], 'matched_controls': {k: len(paid[k]) for k in ('final_forks', 'earlier_forks', 'nested_forks')},
            'decoded_complete_state_comparisons': paid['decoded_comparisons'],
            'independent_signed_checks': chosen['independent']['independent_signed_checks'],
            'output_recurrence': chosen['surviving_output_and_recurrence']}


def result(allow_partial):
    source = records('source_run')
    corrected_paid = ARTIFACTS / 'paid_run_corrected/job.json'
    paid_run = records(corrected_paid.parent.name if corrected_paid.exists() else 'paid_run')
    alignment = ARTIFACTS / 'paid_aligned_plan.json'
    witness_marker = ARTIFACTS / 'paid/first_verified.json'
    if alignment.exists():
        docket = read(alignment)
        assert file_sha(ARTIFACTS / 'paid_plan.json') == docket['original_plan_sha256']
        prefix = {s['case']: s['sha256'] for s in docket['authoritative_earlier_cases']}
        assert all(paid_run[k]['result']['receipt_sha256'] == sha for k, sha in prefix.items())
        suffix = records('paid_run_aligned')
        assert list(suffix) == docket['ordered_remaining_cases'][:len(suffix)]
        paid_run = {k: paid_run[k] for k in prefix} | suffix
        witness_marker = ARTIFACTS / 'paid_aligned/first_verified.json'
    last_live = ARTIFACTS / 'calibration/source_last_live.json'
    live_at_bound = read(last_live)['in_flight'] if last_live.exists() else {}
    marker = read(witness_marker) if witness_marker.exists() else None
    values, paid_cases, signed_details = [], [], []
    for cell, (weight, original_count) in cases():
        lower = lower_input(weight, original_count)
        origin = {'cell': cell, 'weight_hundredths': weight, 'original_count': original_count,
                  'lower_writes': len(lower.rows), 'source': lower.source}
        issue = source.get(cell, {})
        if issue.get('status') != 'ok':
            if cell in live_at_bound:
                default_status = 'interrupted_in_flight_at_service_stop'
            else:
                default_status = 'source_unresolved_without_terminal_case_receipt'
            values.append(origin | {'status': issue.get('status', default_status),
                                    'error': issue.get('error'), 'source_runner_seconds': issue.get('seconds')})
            assert allow_partial or issue, f'Missing source disposition for {cell}'
            continue
        b_file, pair_file = paths(cell)
        bank, pair = read(b_file), read(pair_file)
        actual = issue['result']
        assert actual['bank_sha256'] == file_sha(b_file) == pair['bank_artifact_sha256']
        assert actual['pairs_sha256'] == file_sha(pair_file)
        assert bank['base_sha256'] == pair['base_sha256'] == lower.source['base_sha256']
        d = Counter()
        for c in actual['inner_counts'].values():
            d.update(c)
        role_rows = bank['roles']
        cross = actual['within_bank_pairs']
        seen = pair['fixed_reached_by_stratum']
        scored = pair['outcomes']
        assert sum(seen.get(k, 0) for k in STRATA) == len(pair['docket'])
        early = dict.fromkeys(STRATA)
        for grade in STRATA:
            k = Counter()
            for row in pair['docket']:
                if row['stratum'] == grade:
                    k.update(row.get('failed_pre_top_criteria', ()))
            early[grade] = dict(k)
        fees = Counter()
        for rank in pair['fixed_upper_search_positions']:
            k = pair['docket'][rank-1]
            assert not k['failed_pre_top_criteria']
            key = f'{cell}-{rank:04d}'
            native = paid_run.get(key)
            terminal = (native.get('result') or {}).get('status', native['status']) if native else 'unrun'
            fees[terminal] += 1
            receipt = None
            details = None
            if native and (native.get('result') or {}).get('receipt'):
                readout = Path(native['result']['receipt'])
                assert file_sha(readout) == native['result']['receipt_sha256']
                receipt = ref(readout)
                evaluation = read(readout)
                assert evaluation['status'] == terminal
                details = {'parent_grades': native['result']['parent_status'],
                           'native_elapsed_seconds': evaluation['elapsed_seconds'],
                           'upper_counts': evaluation.get('counts', {}),
                           'upper_spellings': evaluation.get('outer_spellings_in_named_menu', 0),
                           'parent_search_complete': [[side['menu_complete'] for side in old['results'][0].get('parent_sides', [])]
                                                      for old in evaluation['parent_checks']]}
            paid_cases.append({'cell': cell, 'rank': rank, 'stratum': k['stratum'], 'shared': k['shared'],
                               'original_width': len(k['originals']['axes']), 'status': terminal,
                               'receipt': receipt, 'paid_details': details})
        for row in pair['docket']:
            if row['stratum'] == STRATA[0] or row['position'] in pair['fixed_upper_search_positions']:
                signed_details.append({'cell': cell, 'rank': row['position'], 'stratum': row['stratum'],
                                       'shared': row['shared'], 'omission_returns': row['signed']['signed_lower_returns'],
                                       'failed': row['failed_pre_top_criteria'], 'original_axes': row['originals']['axes']})
        values.append(origin | {'status': 'source_complete',
                       'inner_slots': d['slots'], 'signed_eight_slots': d['signed_eight'],
                       'earlier_word_blocked_individual_slots': d['individual_original_missing'],
                       'full_individual_slots': d['individual_original_full'],
                       'unresolved_original_slots': d['individual_original_unresolved'],
                       'unique_individually_free_roles': len(role_rows),
                       'two_sides_by_direction_and_route': cross, 'outer_in_docket': seen, 'outer_outside_docket': pair['outside_fixed_outer_docket'],
                       'joint_original_and_paid_choice': scored, 'signed_refusal_causes': early,
                       'paid_docket': len(pair['fixed_upper_search_positions']), 'paid_outcomes': fees,
                       'source_seconds': actual['seconds'], 'source_peak_rss_kib': actual['peak_rss_kib'],
                       'bank_receipt': ref(b_file), 'pair_receipt': ref(pair_file)})
    ordering = {name: i for i, (name, _) in enumerate(cases())}
    paid_cases.sort(key=lambda row: (STRATA.index(row['stratum']), ordering[row['cell']], row['rank']))
    completed = [row for row in paid_cases if row['status'] == 'full_paid_fourth_level']
    assert len(completed) == int(bool(marker))
    if marker:
        hit, = completed
        assert hit['cell'] == marker['cell'] and hit['rank'] == marker['position']
        assert hit['receipt']['sha256'] == marker['sha256']
        assert all(r['status'] == 'not_opened_after_verified_witness' for r in paid_cases[paid_cases.index(hit)+1:])
    for line in paid_cases:
        assert allow_partial or line['status'] != 'unrun', 'Fixed paid row requires explicit verdict'
    recovery = []
    for folder, plan_file in (('recovery_run', 'recovery_plan.json'), ('recovery_run2', 'recovery_plan2.json')):
        plan_file = ARTIFACTS / plan_file
        if not plan_file.exists():
            continue
        actual = records(folder)
        for specification in read(plan_file)['ordered_cells']:
            name = specification['cell']
            entry = actual.get(name, {})
            row = entry.get('result') or {}
            if entry.get('status') == 'ok':
                b, p = paths(name)
                assert file_sha(b) == row['bank_sha256'] and file_sha(p) == row['pairs_sha256']
            recovery.append({'cell': name, 'original_cell': specification['original_cell'], 'plan': ref(plan_file),
                             'runner_status': entry.get('status', 'recovery_unrun'), 'error': entry.get('error'),
                             'seconds': entry.get('seconds'), 'recorded_result': row})
    controls = ARTIFACTS / 'calibration/supplied_fourth.json.gz'
    return {'cells': values, 'ordered_paid_cases': paid_cases, 'detailed_strict_and_paid_source_rows': signed_details,
            'same_lower_recovery_cells': recovery, 'supplied_positive_control': ref(controls),
            'source_snapshot_before_service_stop': ref(last_live) if last_live.exists() else None,
            'initial_paid_package_error_ledger': ref(ARTIFACTS / 'paid_run/results.jsonl') if corrected_paid.exists() else None,
            'corrected_paid_settings': ref(corrected_paid) if corrected_paid.exists() else None,
            'paid_parent_sign_alignment_plan': ref(alignment) if alignment.exists() else None,
            'first_verified_paid_fourth_level': marker,
            'verified_reading': witness_summary(marker) if marker else None,
            'counts_paid_by_disposition': Counter(row['status'] for row in paid_cases)}


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('--allow-partial', action='store_true')
    cli.add_argument('--out', type=Path, default=ARTIFACTS / 'summary.json')
    args = cli.parse_args()
    item = result(args.allow_partial)
    save(args.out, item)
    print(args.out, file_sha(args.out), item['counts_paid_by_disposition'], flush=True)


if __name__ == '__main__':
    main()
