"""Read changed words on the actual tape and pay their inherited signed comparisons."""

from contextlib import nullcontext
from dataclasses import asdict, replace
from itertools import combinations, product
from time import perf_counter

from controls import candidate_axes, paid_constituents, reads, retained_control
from panels import panels
from substitution import Case, fixed_tape, laws, menus, object_sha, prior


def reduce_menu(candidates, rejected, examined):
    reasons = {}
    for _, where, reason in rejected:
        key = where + '/' + reason
        reasons[key] = reasons.get(key, 0) + 1
    return {'panels_examined': examined, 'dispositions': reasons,
            'exactly_one_new_complementary_pair': [asdict(row) for row in candidates]}


def read_first_slice(source, tape, side, age):
    """Read an affected first join as it actually occurs and with earlier births omitted."""
    leaf = source.leaves[side]
    side_start = 10 * side
    certificates = []
    for start, end, axes, _, indices in leaf.leaf_checks:
        low, high = side_start + start, side_start + end
        if not low < age <= high:
            continue
        def global_axis(name):
            return name + 7 * side if name >= source.n else name

        scope = tuple(map(global_axis, axes))
        examined = {}
        for label, prefix in (('actual', 0), ('standalone_logical_slice', low)):
            before = source.base + laws(tape[prefix:high - 1])
            after = before + laws(tape[high - 1:high])
            active = {v for knot in after for v in knot}
            expansion = set(candidate_axes(source, tape[low:high], scope, indices)) & active
            candidates, rejected, total = panels(before, after, scope, original_prime_points=expansion)
            row = reduce_menu(candidates, rejected, total)
            returned = []
            for option in candidates:
                both = []
                for index in range(len(source.base)):
                    changed_base = source.base[:index] + source.base[index + 1:]
                    with reads.Exact(changed_base + laws(tape[prefix:high])) as arm:
                        models = tuple(arm.model(reads.units(option.axes, w)) for w in option.losses)
                    if all(models):
                        both.append({'index': index, 'knot': source.base[index], 'both': models})
                returned.append({'axes': option.axes, 'words': option.losses, 'literal_lower_restorations': both})
            row['restorations'] = returned
            examined[label] = row
        independent, problem = prior.independent_names(source.n, tape[low:high])
        certificates.append({'standalone_scope': (low, high), 'source_cut_indices': indices,
                             'standalone_physical_problem': problem or prior.chronology(source.base, independent),
                             'exact_signed_tables': examined})
    return certificates


def contextual_second(source, tape, parts, native):
    """Retain the actual left side in every contextual right-side control."""
    shell = prior.update_root(source.root, tape, None, lambda v: v)
    selected = prior.second_in_actual_context(source.n, tape, parts[1], shell)
    raw = prior.faithful.search.parent_raw(source.n, source.base, selected)
    if not raw['passes'] or not (raw['table']['before_full'] and len(raw['table']['after_missing']) == 2):
        return {'status': raw.get('stage', 'contextual_seconds_exact_table_changed'), 'raw': raw}
    return retained_control(source, selected.moves, selected.axes, raw, native, None)


def top_outputs(source, branch, side):
    offset = 7 * side

    def axis(name):
        return name + offset if name >= source.n else name

    return {'axes': tuple(map(axis, branch.axes)), 'output': axis(branch.output),
            'mark': 10 * (side + 1), 'ancestors': tuple(10 * side + age for age in branch.ancestors),
            'cuts': branch.cuts, 'losses': branch.losses}


def original_interface(n, parts, row):
    scopes = tuple({v for v in p.axes if v < n} for p in parts)
    common = scopes[0] & scopes[1]
    if len(common) != 1 or not set.union(*scopes) <= set(row.axes):
        return None
    return next(iter(common))


def derived_parent_signs(source, parts, pins):
    """Use physical models in each isolated history, including multi-grown parents."""
    sign_entries = []
    for branch in parts:
        stage = source.base + laws(branch.moves)
        units = tuple(reads.lit(v, b) for v, b in pins.items())
        with reads.Exact(stage) as board:
            words = tuple(board.model(units + (reads.lit(branch.output, bit),)) for bit in (0, 1))
        signs = tuple(i for i, model in enumerate(words) if model is not None)
        if len(signs) != 1:
            return None
        sign_entries.append({'output': branch.output, 'sign': signs[0], 'physical_models': words})
    return sign_entries


def endpoint_original_word_models(source, raw, axes, tape):
    """Give the matched true arm a live read if the read has no grown letter."""
    roster = source.base + laws(tape)
    with reads.Exact(roster) as intact:
        for row in raw['signs']:
            word = row['word']
            for j in range(len(word)):
                sibling = word[:j] + str(1 - int(word[j])) + word[j + 1:]
                kept = intact.model(reads.units(axes, sibling))
                if kept is not None:
                    row.update(after_sibling=kept, sibling_word=sibling,
                               original=hex(int(row['before'], 16) % (1 << source.n)),
                               after_witness_same_original=False)
                    break
            else:
                raise AssertionError('A complementary prime exclusion has no one-letter allowed mate')


def root_read(source, tape, parts, row, third, shared, native, ordinal):
    n = source.n
    parent_info = tuple(top_outputs(source, p, i) for i, p in enumerate(parts))
    if len(set(i for parent in parent_info for i in parent['cuts'])) != 8:
        return {'status': 'the_two_paid_sources_do_not_supply_eight_distinct_cuts'}
    outputs = tuple(parent['output'] for parent in parent_info)
    if third in outputs:
        return {'status': 'measured_comparison_role_reuses_a_parent_output'}
    pins = {v: int(b) for v, b in zip(row.axes, row.losses[0], strict=True) if v < n}
    signs = derived_parent_signs(source, parts, pins)
    if signs is None or signs[0]['sign'] != signs[1]['sign']:
        return {'status': 'enclosing_parents_do_not_force_the_same_sign_in_isolation', 'signs': signs}
    sign = signs[0]['sign']
    if third in row.axes and int(row.losses[0][row.axes.index(third)]) != sign:
        return {'status': 'measured_word_has_the_wrong_sign_on_the_prepared_comparison_name', 'signs': signs}
    proposal = prior.update_root(source.root, tape, None, lambda v: v) | {
        'axes': row.axes, 'losses': row.losses, 'outputs': outputs, 'third': third, 'sign': sign, 'parents': parent_info,
    }
    raw = prior.faithful.search.top_raw(n, source.base, proposal, (shared, pins[shared]))
    if not raw['passes']:
        return {'status': raw['stage'], 'raw': raw}
    if not raw['width_above_both_parent_readings']:
        return {'status': 'reading_width_does_not_enclose_both_parent_readings', 'raw': raw}
    if not raw['measured_grown_same_original']:
        endpoint_original_word_models(source, raw, row.axes, tape)
    if any(not row['distinct_fixed_original_four_to_three']['passes'] or
           row['distinct_fixed_original_four_to_three']['complete_original'] == row['original'] for row in raw['signs']):
        return {'status': 'directional_distinct_fixed_original_four_to_three_refused', 'raw': raw}
    fixed = [prior.fixed_original_parents(n, source.base, parts, proof['word'], sign ^ index, int(proof['original'], 16))
             for index, proof in enumerate(raw['signs'])]
    serial = []
    for order, ordered in prior.serial_tapes(n, parts, proposal, None):
        result = native.replay(ordered)
        serial.append({'order': order, 'trace': result})
        if not result['passes']:
            return {'status': 'enclosing_serial_chronology_refused', 'serial': serial, 'raw': raw}
    context = contextual_second(source, tape, parts, native)
    if context['status'] != 'fully_paid':
        return {'status': 'contextual_second_parent_refused', 'contextual_second': context, 'raw': raw}
    receipt = retained_control(source, tape, row.axes, raw, native, ordinal)
    return receipt | {'proposal': proposal, 'signs_of_isolated_outputs': signs, 'serial': serial,
                      'safety_of_isolated_orders_at_fixed_original': fixed, 'contextual_second': context}


def enclosing_reads(source, tape, pairs, possible, native, age):
    found, rejected = [], []
    for row, parts in product(possible, pairs):
        shared = original_interface(source.n, parts, row)
        outputs = {top_outputs(source, p, i)['output'] for i, p in enumerate(parts)}
        roles = [v for v in row.axes if v >= source.n and v not in outputs]
        if all(v < source.n for v in row.axes):
            roles.append(source.root['third'])
        for third in roles:
            if shared is None:
                rejected.append({'axes': row.axes, 'losses': row.losses,
                                 'status': 'candidate_scope_does_not_contain_the_two_overlapping_paid_original_parts'})
                continue
            receipt = root_read(source, tape, parts, row, third, shared, native, age)
            if receipt['status'] == 'fully_paid':
                found.append(receipt | {'axes': row.axes, 'losses': row.losses, 'found_by': row.found_by})
            else:
                raw = receipt.get('raw', {})
                rejected.append({'axes': row.axes, 'losses': row.losses, 'third': third, 'status': receipt['status'],
                                 'first_failed_cut': raw.get('failed_cut') or receipt.get('paid', {}).get('failed_role')})
    return found, rejected


def intended(source, case, record):
    original = prior.grade(source)
    assert original['verdict'] == 'harmless' and original['first_stage'] == 'paid_target_unchanged'
    result = original['complete_target']
    assert len(result['raw']['interventions']) == (6 if source.n == 47 else 10)
    row = {'axes': source.leaves[0].axes if source.n == 47 else source.root['axes'],
           'losses': tuple(r['word'] for r in result['raw']['signs']), 'cause': 'archived_intended_control',
           'verified': result, 'original_constituents': original['constituents']}
    return record | {'state': 'intended_positive', 'end_causal_paid': [row]}


def validate(checked, source):
    start = perf_counter()
    record = {'case': checked['case'], 'source': source.n, 'physical_status': checked['state']}
    if checked['state'] == 'execution_exception':
        return record | {'state': checked['state'], 'diagnostic': checked['diagnostic']}
    case = Case(**checked['case'])
    tape, displaced = fixed_tape(source, case)
    record.update({'tape': tape, 'displaced': displaced, 'fixed_original_square_exclusion': checked['closing_fixed_original_exclusion']})
    if case.intended:
        return intended(source, case, record)
    whole = checked['literal_paid_chronology']['passes']
    stop = len(tape) if whole else checked['literal_paid_chronology']['first_refusal']['birth'] - 1
    side = (case.age - 1) // 10
    if case.age <= 20:
        record['affected_first_join_reads'] = read_first_slice(source, tape, side, case.age)
    record['last_paid_age'] = stop
    observer = prior.EarlierWords()
    with prior.exact_only(observer) as gate:
        native = prior.faithful.NativeReplay(source.base)
        parts, problem = prior.isolated(source, tape, None, lambda v: v)
        if source.root is not None and whole:
            before = source.base + laws(tape[:-1])
            after = before + laws(tape[-1:])
            possible, rejected, total = panels(before, after, source.root['axes'],
                                               original_prime_points=candidate_axes(source, tape, source.root['axes'],
                                                                                   tuple(i for p in source.leaves for i in p.cuts)))
            record['enclosing_word_panel'] = reduce_menu(possible, rejected, total)
        else:
            possible = ()
        if problem:
            record['constituent_isolation_refusal'] = problem
            parts = ()
        matches = []
        if case.age <= 20 and len(parts) > side and 10 * (side + 1) <= stop:
            # A literal source whose alternative uses a declared comparator
            # anchor can still have another exact real private-pair payment.
            matches, ledger = paid_constituents(source, parts[side], case.age - 10 * side, native)
            record['affected_constituent_compared'] = ledger
            record['paid_affected_constituents'] = [asdict(part) | proof for part, proof in matches]
        if not whole:
            state = 'physical_suffix_refused'
            end = []
        elif source.root is None:
            end = [asdict(part) | proof for part, proof in matches]
            state = 'no_paid_read_in_fixed_catalogue'
        elif checked['closing_fixed_original_exclusion'] is not None:
            state = 'directional_square_excluded_for_this_constituent_partition'
            end = []
        elif problem:
            state = 'already_grown_name_prevents_archived_independent_constituent_order'
            end = []
        else:
            sets = tuple(tuple(part for part, _ in matches) if case.age <= 20 and side == i else (p,)
                         for i, p in enumerate(parts))
            options = tuple(product(*sets))
            end, rejected = enclosing_reads(source, tape, options, possible, native, case.age)
            record['enclosing_paid_constituent_pairs'] = len(options)
            record['unpaid_enclosing_readings'] = rejected
            state = 'no_paid_read_in_fixed_catalogue'
        accepted = [x for x in end if x['cause'] != 'unchanged_without_substitute']
        unrelated = [x for x in end if x['cause'] == 'unchanged_without_substitute']
        if accepted:
            state = 'causal_paid'
        elif unrelated:
            state = 'unrelated_paid'
    return record | {'state': state, 'end_causal_paid': accepted, 'end_unrelated_paid': unrelated,
                     'whole_ternary_checks_after_physical_replay': len(gate.TRACE),
                     'seconds': perf_counter() - start}
