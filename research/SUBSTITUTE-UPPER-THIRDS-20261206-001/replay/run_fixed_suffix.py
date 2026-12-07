"""Adjudicate the same-payer substitutions without reinserting the withheld knot."""

from argparse import ArgumentParser
from collections import Counter, deque
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict
from fractions import Fraction
import gzip
from hashlib import sha256
import json
from resource import RUSAGE_SELF, getrusage
from time import perf_counter
from traceback import format_exc

from substitution import HERE, fixed_tape, laws, manifest, menus_record, object_sha, physical, prior, square_filter


SOURCES = {}


def initialize():
    SOURCES.update(prior.sources())


def physical_row(case):
    start = perf_counter()
    source = SOURCES[case.n]
    tape, withheld = fixed_tape(source, case)
    observer = prior.EarlierWords()
    with prior.exact_only(observer) as gate:
        checked = physical(source, case, tape, prior.faithful.NativeReplay(source.base))
        certs = list(observer.rows.values())
        calls = len(gate.TRACE)
    return {
        'case': asdict(case),
        'state': 'passed' if checked['passes'] else 'physical_suffix_refused',
        'actual_payer_and_third': tape[case.age - 1],
        'withdrawn_knot': withheld,
        'withheld_appears_in_actual_tape': case.intended,
        'stage_before_offer_sha256': object_sha(source.base + laws(tape[:case.age - 1])),
        'literal_paid_chronology': checked,
        'closing_fixed_original_exclusion': square_filter(source, case),
        'actual_whole_stage_calls': calls,
        'earlier_old_word_certificates': certs,
        'seconds': perf_counter() - start,
    }


def save(name, data):
    path = HERE / name
    blob = json.dumps(data, separators=(',', ':'), ensure_ascii=True).encode()
    blob = gzip.compress(blob, compresslevel=4, mtime=0) if name.endswith('.gz') else blob + b'\n'
    scratch = path.with_suffix(path.suffix + '.partial')
    scratch.write_bytes(blob)
    scratch.replace(path)
    print(f'{path.name} {sha256(blob).hexdigest()}', flush=True)


def safe_physical(case):
    try:
        return physical_row(case)
    except Exception:
        return {'case': asdict(case), 'state': 'execution_exception', 'diagnostic': format_exc()}


def case_id(case):
    return (case['n'], case['age'], case['third'], case['intended'])


def execute(pool, label, worker, cases):
    start = perf_counter()
    results, totals = [], Counter()
    for rank, result in enumerate(ordered(pool, worker, cases), 1):
        results.append(result)
        totals[result['state']] += 1
        if rank % 100 == 0 or rank == len(cases):
            print(label, rank, '/', len(cases), dict(totals), round(perf_counter() - start, 2), 's', flush=True)
    return results


def ordered(pool, worker, rows):
    """Bound completed work retained behind any particularly expensive earlier row."""
    inputs = iter(rows)
    jobs = deque(pool.submit(worker, row) for row in (next(inputs, None) for _ in range(8)) if row is not None)
    while jobs:
        result = jobs.popleft().result()
        next_row = next(inputs, None)
        if next_row is not None:
            jobs.append(pool.submit(worker, next_row))
        yield result


def compact_positive(row):
    proof = row.get('verified') or row
    cuts = proof['raw']['interventions']
    return {name: row[name] for name in ('axes', 'losses', 'cause') if name in row} | {
        'width': len(row['axes']),
        'original_cut_indices': tuple(low for low, _ in cuts.values() if low is not None),
        'earlier_birth_cut_ages': tuple(age for _, age in cuts.values() if age is not None),
        'decoded_comparisons': proof['paid']['decoded_comparisons'],
    }


def signed_suite(pool, received):
    start = perf_counter()
    index, counts = [], Counter()
    final = HERE / 'signed.jsonl.gz'
    scratch = final.with_suffix('.gz.partial')
    with open(scratch, 'wb') as raw, gzip.GzipFile(filename='', fileobj=raw, mode='wb', compresslevel=3, mtime=0) as stream:
        for rank, grade in enumerate(ordered(pool, signed_row, received), 1):
            assert case_id(grade['case']) == case_id(received[rank - 1]['case'])
            stream.write(json.dumps(grade, separators=(',', ':'), ensure_ascii=True).encode() + b'\n')
            grouped = {
                tag: [compact_positive(read) for read in grade.get(tag, ())]
                for tag in ('end_causal_paid', 'end_unrelated_paid', 'paid_affected_constituents')
            }
            index.append({'case': grade['case'], 'state': grade['state']} | grouped)
            counts[grade['state']] += 1
            if grade['state'] == 'causal_paid':
                print('paid', grade['case'], len(grouped['end_causal_paid']), 'reading certificates', flush=True)
            if rank % 100 == 0 or rank == len(received):
                stream.flush()
                print('signed', rank, '/', len(received), dict(counts), round(perf_counter() - start, 2), 's', flush=True)
    assert len(index) == len(received)
    scratch.replace(final)
    with open(final, 'rb') as stream:
        checksum = sha256()
        for block in iter(lambda: stream.read(1 << 20), b''):
            checksum.update(block)
    print(f'{final.name} {checksum.hexdigest()}', flush=True)
    save('signed_index.json', {'signed_sha256': checksum.hexdigest(), 'rows': index})
    return index


def physical_suite(pool, cases):
    rows = execute(pool, 'physical', safe_physical, cases)
    assert [case_id(row['case']) for row in rows] == [case_id(asdict(case)) for case in cases]
    save('physical.json.gz', {'menu_sha256': menus_record.MENU_SHA, 'rows': rows})
    return rows


def load_physical(cases):
    with gzip.open(HERE / 'physical.json.gz', 'rt') as stream:
        receipt = json.load(stream)
    assert receipt['menu_sha256'] == menus_record.MENU_SHA
    assert [case_id(row['case']) for row in receipt['rows']] == [case_id(asdict(case)) for case in cases]
    return receipt['rows']


def signed_row(checked):
    from signed_suffix import validate

    try:
        return validate(checked, SOURCES[checked['case']['n']])
    except Exception:
        return {'case': checked['case'], 'state': 'execution_exception', 'diagnostic': format_exc()}


def summarize(cases, marks, *, workers, seconds):
    panels = []
    for entry in marks:
        n, age = entry['lower_names'], entry['age']
        reached = [row for row in cases if (row['case']['n'], row['case']['age']) == (n, age)]
        actual = [row for row in reached if not row['case']['intended']]
        reference, = (row for row in reached if row['case']['intended'])
        assert len(actual) == entry['L']
        found = [row['case']['third'] for row in actual if row.get('end_causal_paid')]
        possible = [row['case']['third'] for row in actual if row.get('end_unrelated_paid')]
        panels.append({
            'n': n, 'age': age, 'present_old_names': entry['current_names'], 'legal_other_old': entry['L'],
            'intended_third': reference['case']['third'], 'intended_control_state': reference['state'],
            'intended_control_passed': bool(reference.get('end_causal_paid')),
            'causal_paid_other_thirds': found, 'unrelated_paid_other_thirds': possible,
            'causal_paid_over_legal': str(Fraction(len(found), entry['L'])),
            'causal_paid_over_all_current_old': str(Fraction(len(found), entry['current_names'])),
            'causal_paid_raw_mass': str(Fraction(9 * len(found), 10 * entry['current_names'] * entry['held_pairs'])),
            'dispositions': dict(Counter(row['state'] for row in actual)),
        })
    return {'menu_sha256': menus_record.MENU_SHA, 'rows': len(cases), 'stages': panels, 'workers': workers,
            'seconds': seconds, 'parent_peak_rss_kib': getrusage(RUSAGE_SELF).ru_maxrss}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--phase', choices=('physical', 'signed', 'all'), default='all')
    parser.add_argument('--workers', type=int, choices=(1, 2, 3, 4), default=4)
    parser.add_argument('--intended-only', action='store_true')
    args = parser.parse_args()
    _, cases = manifest()
    marks, _ = menus_record.inputs()
    if args.intended_only:
        assert args.phase == 'all'
        cases = tuple(case for case in cases if case.intended)
    start = perf_counter()
    with ProcessPoolExecutor(max_workers=args.workers, initializer=initialize) as pool:
        if args.intended_only:
            rows = execute(pool, 'intended_physical', safe_physical, cases)
            controls = execute(pool, 'intended_signed', signed_row, rows)
            save('intended_controls.json.gz', controls)
            assert all(row.get('end_causal_paid') for row in controls)
            return
        rows = physical_suite(pool, cases) if args.phase != 'signed' else load_physical(cases)
        if args.phase == 'physical':
            return
        grades = signed_suite(pool, rows)
    save('summary.json', summarize(grades, marks, workers=args.workers, seconds=perf_counter() - start))


if __name__ == '__main__':
    main()
