"""Adjudicate the sealed same-payer menu on both preserved upper histories."""

from argparse import ArgumentParser
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
import gzip
from hashlib import sha256
import json
from pathlib import Path
from resource import RUSAGE_SELF, getrusage
from time import perf_counter
from traceback import format_exc

import same_payer_replay as replay


HERE = Path(__file__).resolve().parent
MENU = HERE.parent / 'prices/alternative_menu.json'
MENU_SHA = '5ed5ec435c0ea1ae54624ba6b1fa7d08498c82603999301138a31f99530c5858'
CHECKS = None


def work_source():
    global CHECKS
    CHECKS = replay.sources()


def inputs():
    assert replay.file_sha(MENU) == MENU_SHA
    d = replay.read(MENU)
    assert replay.file_sha(replay.ARCHIVE_139) == d['source_139_sha256']
    work_source()
    cases = []
    for row in d['rows']:
        n, age = row['lower_names'], row['age']
        source = CHECKS[n]
        stage = source.base + replay.menus.laws(source.tape[:age - 1])
        names = {v for t in stage for v in t}
        payer, expected, old = source.tape[age - 1]
        assert not old and list(payer) == row['designated_payer'] and expected == row['intended_old_third']
        accepted = row['other_legal_old_thirds']
        excluded = set(map(int, row['syntax_excluded'])) | set(map(int, row['gate_refused_old_thirds']))
        assert set(accepted).isdisjoint(excluded | {expected}) and names == set(accepted) | excluded | {expected}
        assert replay.object_sha(stage) == row['stage_sha256'] and row['current_names'] == len(names)
        donors = replay.faithful.held_pairs(stage)
        assert len(donors) == row['held_pairs'] and row['prior_payer_holders_zero_based'] == donors[payer]
        assert len(accepted) == row['L'] and Fraction(len(accepted), len(names)) == Fraction(row['L_over_n'])
        assert Fraction(9 * len(accepted), 10 * len(donors) * len(names)) == Fraction(row['other_legal_same_payer_raw_mass'])
        cases.extend((n, age, v, False) for v in accepted)
        if row['fresh_alternative_legal']:
            assert row['fresh_alternative_name'] == max(names) + 1
            assert Fraction(row['fresh_spelling_raw_mass']) == Fraction(1, 10 * len(donors))
            cases.append((n, age, row['fresh_alternative_name'], True))
    assert len(cases) == len(set(cases)) == 1120
    return d['rows'], cases


def compact_paid(paid):
    record = {k: paid[k] for k in ('passes', 'stage', 'failed_role', 'decoded_comparisons') if k in paid}
    record['literal'] = {}
    for label, arm in paid['literal'].items():
        info = {k: arm[k] for k in ('passes', 'first_refusal', 'omitted_row', 'new_equal_states') if k in arm}
        if 'stage' in arm:
            info['literal_stage_sha256'] = replay.object_sha(arm['stage'])
        record['literal'][label] = info
    for family in ('final_forks', 'earlier_forks', 'nested_forks'):
        record[family] = {}
        for label, fork in paid.get(family, {}).items():
            kept = {key: fork[key] for key in ('passes', 'anchor', 'private', 'mark_age', 'reinstall_payer',
                                               'failure', 'first_refusal', 'attempts') if key in fork}
            kept['arms'] = {name: {k: arm[k] for k in ('passes', 'first_refusal') if k in arm}
                            | {'lifted_state_count': len(arm.get('lifted', ()))} for name, arm in fork.get('arms', {}).items()}
            record[family][label] = kept
    return record


def compact_result(result):
    result = dict(result)
    if 'paid' in result:
        result['paid'] = compact_paid(result['paid'])
    for label in ('intact', 'actual_root_chronology'):
        if label in result:
            got = result[label]
            result[label] = {k: got[k] for k in ('passes', 'first_refusal') if k in got} | {'trace_length': len(got['trace'])}
            if 'stage' in got:
                result[label]['stage_sha256'] = replay.object_sha(got['stage'])
    if 'serial' in result:
        result['serial'] = [{'order': case['order'], 'passes': case['trace']['passes'],
                             'final_stage_sha256': replay.object_sha(case['trace']['stage']) if case['trace']['passes'] else None,
                             'first_refusal': case['trace'].get('first_refusal')} for case in result['serial']]
    observations = result.pop('old_prebirth_certificates', ())
    result['old_prebirth_equal_words_verified'] = len(observations)
    gate = result.pop('exact_whole_ternary_checks', ())
    result['whole_ternary_solver_calls'] = len(gate)
    return result


def measure(case, *, full=False):
    n, age, third, fresh = case
    start = perf_counter()
    try:
        result = replay.grade(CHECKS[n], age, third, fresh)
    except (ArithmeticError, AssertionError, RuntimeError, ValueError):
        return {'lower_distinctions': n, 'source_age': age, 'extra_third': third, 'old_or_fresh': 'fresh' if fresh else 'old',
                'verdict': 'unresolved', 'first_stage': 'execution_exception', 'diagnostic': format_exc(), 'seconds': perf_counter()-start}
    result['extra_third'] = third
    if not full:
        result['complete_target'] = compact_result(result['complete_target'])
        result['constituents'] = [compact_result(part) for part in result['constituents']]
    return result


def compact_table(menu, records):
    panels = []
    for entry in menu:
        n, age = entry['lower_names'], entry['age']
        cases = [r for r in records if (r['lower_distinctions'], r['source_age']) == (n, age)]
        old = [r for r in cases if r['old_or_fresh'] == 'old']
        fresh = [r for r in cases if r['old_or_fresh'] == 'fresh']
        assert len(old) == entry['L'] and len(fresh) == int(entry['fresh_alternative_legal'])
        counts = Counter(r['verdict'] for r in old)
        raw_each = Fraction(9, 10 * entry['current_names'] * entry['held_pairs'])
        panels.append(entry | {'old_by_verdict': counts, 'old_harmless_thirds': [r['extra_third'] for r in old if r['verdict'] == 'harmless'],
                               'first_old_obstructions': Counter(r['first_stage'] for r in old if r['verdict'] != 'harmless'),
                               'harmless_old_raw_mass': str(counts['harmless'] * raw_each),
                               'spoiling_old_raw_mass': str(counts['spoils'] * raw_each),
                               'fresh_verdict': fresh[0]['verdict'] if fresh else 'refused_on_entry',
                               'first_fresh_obstruction': None if not fresh or fresh[0]['verdict'] == 'harmless' else fresh[0]['first_stage']})
    return panels


def save(path, data):
    assert not path.exists()
    whole = json.dumps(data, separators=(',', ':'), ensure_ascii=True).encode()
    if path.suffix == '.gz':
        whole = gzip.compress(whole, compresslevel=4, mtime=0)
    scratch = path.with_suffix(path.suffix+'.partial')
    scratch.write_bytes(whole + (b'' if path.suffix == '.gz' else b'\n'))
    scratch.replace(path)
    return sha256(path.read_bytes()).hexdigest()


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('--workers', type=int, choices=(1, 2, 3, 4), default=1)
    cli.add_argument('--case', type=int, nargs=4, metavar=('LOWER_DISTINCTIONS', 'AGE', 'THIRD', 'FRESH_0_OR_1'))
    cli.add_argument('--out', type=Path, default=HERE)
    args = cli.parse_args()
    menu, cases = inputs()
    if args.case is not None:
        key = tuple(args.case)
        assert key in cases
        answer = measure(key, full=True)
        path = args.out / f'control_{key[0]}_{key[1]}_{key[2]}_{key[3]}.json.gz'
        print(path, save(path, answer), answer['verdict'], answer['first_stage'], answer['seconds'], flush=True)
        return
    start = perf_counter()
    args.out.mkdir(parents=True, exist_ok=True)
    progress = []
    with ProcessPoolExecutor(max_workers=args.workers, initializer=work_source) as pool:
        for slot, row in enumerate(pool.map(measure, cases, chunksize=2), 1):
            progress.append(row)
            if slot % 40 == 0:
                print(slot, '/', len(cases), Counter(x['verdict'] for x in progress), 'seconds', round(perf_counter()-start, 2), flush=True)
    assert len(progress) == len(cases)
    table = compact_table(menu, progress)
    ledger = args.out/'comparisons.json.gz'
    receipt = save(ledger, progress)
    summary = {'sealed_same_payer_menu_sha256': MENU_SHA, 'receipts_sha256': receipt, 'row_count': len(progress),
               'all_verdicts': Counter(x['verdict'] for x in progress), 'stages': table, 'workers': args.workers,
               'seconds': perf_counter() - start, 'main_worker_rss_kib': getrusage(RUSAGE_SELF).ru_maxrss}
    print(args.out/'summary.json', save(args.out/'summary.json', summary), summary['all_verdicts'], flush=True)


if __name__ == '__main__':
    main()
