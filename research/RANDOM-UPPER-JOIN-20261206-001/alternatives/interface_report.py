"""Check one complete original supporting all four output/companion words."""

from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from contextlib import nullcontext
from itertools import product
from pathlib import Path
from time import perf_counter
from unittest.mock import patch

from pysat.solvers import Cadical195, Minisat22

import run_alternatives as runner
import same_payer_replay as replay


REFERENCE = replay.ROOT / 'proofs/FIFTH-JOIN-TAIL-20261206-001P/FIFTH-JOIN-TAIL-20261206-001P-P001_one_grown_lower/base_interface.json'
VALUES = tuple(product((0, 1), repeat=2))


def interface(base, n, leaf):
    stage = base + replay.menus.laws(leaf.moves)
    output = leaf.output
    companion, = set(leaf.moves[-1][0]) - {output}
    highest = max(v for row in stage for v in row)
    count = highest + 1 - n

    def t(v, copy):
        return v + (count * copy if v >= n else 0) + 1

    clauses = []
    for slot, bits in enumerate(VALUES):
        clauses.extend(tuple(sign * t(v, slot) for v in row) for row in stage for sign in (1, -1))
        clauses.extend(((2 * b - 1) * t(v, slot),) for v, b in zip((companion, output), bits, strict=True))
    detail = []
    for sign in (0, 1):
        x = (2 * sign - 1) * 5
        with Minisat22(bootstrap_with=clauses) as sat:
            possible = sat.solve(assumptions=[x])
            if possible:
                full = set(v for v in sat.get_model() if v > 0)
        with Cadical195(bootstrap_with=clauses) as independent:
            assert independent.solve(assumptions=[x]) == possible
        row = {'x_sign': sign, 'passes': possible}
        if possible:
            original = sum(1 << v for v in range(n) if v + 1 in full)
            assert (original >> 4) & 1 == sign
            variants = {}
            for slot, bits in enumerate(VALUES):
                state = original | sum(1 << v for v in range(n, highest + 1) if t(v, slot) in full)
                word = ''.join(map(str, bits))
                assert replay.menus.signed_word(state, (companion, output)) == word
                assert replay.faithful.realizes(stage, state)
                variants[word] = hex(state)
            row |= {'complete_original': hex(original), 'complete_states': variants}
        detail.append(row)
    return {'same_original_all_four_on_both_signs': all(row['passes'] for row in detail),
            'x': 4, 'axes_companion_then_output': (companion, output), 'fixed_original_fibers': detail,
            'stage_sha256': replay.object_sha(stage)}


def logical_only(source, case):
    prior = replay.grade_constituent

    def use_archived_slice(s, leaf, age, native):
        got = prior(s, leaf, None, native)
        if got['status'] == 'paid_target_unchanged':
            got['preservation'] = replay.confirm_inserted(got['paid'], leaf.moves, age)
        return got

    with patch.object(replay, 'grade_constituent', use_archived_slice):
        return replay.grade(source, *case)


def evaluate(saved):
    n, age, z = (saved[k] for k in ('lower_distinctions', 'source_age', 'extra_third'))
    fresh = saved['old_or_fresh'] == 'fresh'
    case = (age, z, fresh)
    source = runner.CHECKS[n]
    actual, map_names = replay.insertion(source.tape, age, source.tape[age-1][0], z, fresh)
    parts, problem = replay.isolated(source, actual, age, map_names)
    analysis = {'case': (n, *case), 'finite_primary_verdict': saved['verdict'], 'affected_leaf': None,
                'later_leaf_in_actual_context': None}
    if 'standalone_first_join_chronology_refused' == saved['first_stage']:
        reread = logical_only(source, case)
        analysis['archived_logical_slice_sensitivity'] = {'full_verdict': reread['verdict'], 'first_stage': reread['first_stage'],
                                                        'record': runner.compact_result(reread['complete_target'])}
    if age > 20:
        analysis['affected_leaf'] = {'status': 'no_leaf_has_been_edited'}
        return analysis
    side = (age - 1) // 10
    if problem:
        analysis['affected_leaf'] = {'status': 'no_independent_affected_leaf_on_this_actual_third', 'problem': problem}
        return analysis
    leaf = parts[side]
    summary = {'side': side}
    if n == 47 and saved['verdict'] != 'harmless':
        summary['status'] = 'finite_leaf_refused'
        if analysis.get('archived_logical_slice_sensitivity', {}).get('full_verdict') == 'harmless':
            summary['archived_slice_only_interface'] = interface(source.base, n, leaf)
    else:
        summary['status'] = 'logical_interface_tested'
        summary['literal_interface'] = interface(source.base, n, leaf)
    analysis['affected_leaf'] = summary
    if n == 139 and len(parts) == 2 and saved['verdict'] == 'harmless':
        proposal = replay.update_root(source.root, actual, age, map_names)
        second = replay.second_in_actual_context(n, actual, parts[1], proposal)
        analysis['later_leaf_in_actual_context'] = interface(source.base, n, second)
    return analysis


def main():
    start = perf_counter()
    runner.work_source()
    old = runner.HERE/'comparisons.json.gz'
    finished = replay.read(old)
    sources = runner.CHECKS
    baseline = [interface(source.base, n, leaf) for n, source in sources.items() for leaf in source.leaves]
    assert all(v['same_original_all_four_on_both_signs'] for v in baseline)
    with ProcessPoolExecutor(max_workers=4, initializer=runner.work_source) as pool:
        rows = list(pool.map(evaluate, finished, chunksize=4))
    outcomes = Counter()
    for row in rows:
        leaf = row['affected_leaf']
        result = leaf.get('literal_interface')
        key = (row['case'][0], row['case'][1], row['case'][3])
        outcomes[key, 'affected_leaf_finite_' + row['finite_primary_verdict']] += 1
        if result is not None:
            bit = result['same_original_all_four_on_both_signs']
            outcomes[key, f'affected_leaf_interface_{bit}'] += 1
            if row['finite_primary_verdict'] == 'harmless':
                outcomes[key, f'finite_whole_harmless_interface_{bit}'] += 1
        if row['later_leaf_in_actual_context'] is not None:
            bit = row['later_leaf_in_actual_context']['same_original_all_four_on_both_signs']
            outcomes[key, f'later_actual_context_interface_{bit}'] += 1
    reference = {'path': str(REFERENCE.relative_to(replay.ROOT)), 'sha256': replay.file_sha(REFERENCE)}
    main_result = {'archive_interface': reference, 'bound_paid_ledger_sha256': replay.file_sha(old), 'baseline': baseline,
                   'case_counts': [{'base_n_age_fresh': key, 'status': category, 'count': count}
                                   for (key, category), count in sorted(outcomes.items())],
                   'concrete_alt_controls': rows, 'seconds': perf_counter()-start}
    path = runner.HERE/'interface.json.gz'
    print(path, runner.save(path, main_result), main_result['seconds'], flush=True)


if __name__ == '__main__':
    main()
