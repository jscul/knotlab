"""Replay one actual same-payer insertion on the archived full upper comparisons."""

from contextlib import nullcontext
from dataclasses import dataclass, replace
from pathlib import Path
import sys
from time import perf_counter
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
NATIVE = ROOT / 'experiments/FIFTH-JOIN-TAIL-20261206-001D/FIFTH-JOIN-TAIL-20261206-001D-E001_separated_joins'
saved_import_paths = sys.path[:]
sys.path.insert(0, str(NATIVE))
from verify_upper import (faithful, menus, read, file_sha, object_sha, EarlierWords, exact_only,
                          original, matched_width, parent_polarity, wide_reading, declared_anchors)
from fifth_payment import fixed_original_parents
sys.path[:] = saved_import_paths

AMBIENT = ROOT / 'research/ALMOST-SURE-JOIN-SUPPLY-20261206-001/ambient'
ARCHIVE_47 = ROOT / 'research/ROUGH-JOINS-AND-CLOSINGS-20261206-001A/paid/rough-01-47/01.json.gz'
ARCHIVE_139 = AMBIENT / 'actual_three_full.json.gz'


@dataclass(frozen=True)
class Source:
    n: int
    base: tuple
    tape: tuple
    leaves: tuple
    root: dict | None
    anchors: tuple


def moves(rows):
    return tuple((tuple(p), z, fresh) for p, z, fresh in rows)


def branch(row):
    return menus.Branch(moves(row['moves']), row['output'], tuple(row['axes']), tuple(row['losses']),
                        tuple(row['cuts']), row['mark'], tuple(row['ancestors']),
                        tuple((a, z, tuple(xs), tuple(words), tuple(cuts)) for a, z, xs, words, cuts in row['leaf_checks']),
                        None if row['earlier_top'] is None else tuple(row['earlier_top']), row['family'])


def sources():
    assert file_sha(ARCHIVE_47) == 'a4230ae747650631ce64f4b485a81fd0b0356be1d8beb788f5b518933df5eff4'
    assert file_sha(ARCHIVE_139) == '7c6ac52c1614ad5d60641974c7bbf040b4599b8599e1164d51afeafc9c4a5e65'
    exterior, old = original()
    bare = old['both_paid_parents'][0]
    one = branch(bare['physical_parent'])
    assert bare['paid']['decoded_table_comparisons'] == 50
    assert tuple(map(tuple, bare['paid']['literal']['intact']['stage'])) == exterior + menus.laws(one.moves)
    actual = read(ARCHIVE_139)
    base = tuple(map(tuple, actual['lower']))
    assert tuple(map(tuple, actual['exterior'])) == exterior and base[:54] == exterior
    left, right, whole = actual['three_complete_paid_receipts']
    tapes = moves(actual['physical_upper'])
    pair = (branch(left['proposal']), branch(right['proposal']))
    assert pair[0].moves == tapes[:10] and menus.translate(pair[1].moves, lambda v: v + 7 if v >= 139 else v) == tapes[10:20]
    assert moves(whole['winner']['proposal']['tape']) == tapes
    assert (left['paid']['decoded_comparisons'], right['paid']['decoded_comparisons'], whole['winner']['paid']['decoded_comparisons']) == (50, 50, 82)
    assert len(exterior) == 54 and len(base) == 164
    bound = (Source(47, exterior, one.moves, (one,), None, ()),
             Source(139, base, tapes, pair, whole['winner']['proposal'], ((68, 69), (84, 85))))
    ages = [[i for i, (_, _, fresh) in enumerate(s.tape, 1) if not fresh] for s in bound]
    assert ages == [[4, 8, 10], [4, 8, 10, 14, 18, 20, 22]]
    return {s.n: s for s in bound}


def insertion(tape, age, payer, third, fresh):
    """Add one distinct physical row and preserve every original name and old role."""
    def translate(v):
        return v + 1 if fresh and v >= third else v

    result = tape[:age - 1] + ((payer, third, fresh),) + menus.translate(tape[age - 1:], translate)
    assert menus.law(result[age - 1]) not in menus.laws(tape[:age - 1])
    return result, translate


def chronology(stage, tape):
    active = {v for knot in stage for v in knot}
    retained = set(stage)
    for age, (p, v, fresh) in enumerate(tape, 1):
        written = tuple(sorted((*p, v)))
        if len(written) != len(set(written)):
            return {'birth': age, 'failure': 'payer_endpoint_as_third', 'knot': written}
        if fresh and v != max(active) + 1 or not fresh and v not in active:
            return {'birth': age, 'failure': 'third_not_present_at_its_actual_time', 'payer': p, 'third': v, 'fresh': fresh}
        if not any(set(p) <= set(r) for r in retained):
            return {'birth': age, 'failure': 'prescribed_payer_unheld', 'payer': p, 'third': v}
        if written in retained:
            return {'birth': age, 'failure': 'written_knot_repeat', 'knot': written}
        active.add(v)
        retained.add(written)
    return None


def independent_names(n, tape):
    names = {v: v for v in range(n)}
    for age, (payer, third, fresh) in enumerate(tape, 1):
        outside = (set(payer) | ({third} if not fresh else set())) - names.keys()
        if outside:
            return None, {'failure': 'retained_move_needs_an_absent_old_distinction', 'birth': age, 'payer': payer,
                          'third': third, 'missing_grown_distinctions': sorted(outside)}
        if fresh:
            names[third] = len(names)
    return menus.translate(tape, names.__getitem__), None


def modify_branch(source, age, local_moves, change_name):
    def before(start):
        return start + int(age is not None and age <= start)
    assert source.earlier_top is None
    return replace(source, moves=local_moves, output=change_name(source.output), axes=tuple(map(change_name, source.axes)),
                   mark=before(source.mark), ancestors=tuple(map(before, source.ancestors)),
                   leaf_checks=tuple((before(a), before(z), tuple(map(change_name, xs)), words, cuts)
                                     for a, z, xs, words, cuts in source.leaf_checks))


def isolated(source, actual, raw_age, remap):
    """Read the two separate supported constituents on their own actual lower."""
    if source.root is None:
        edited = modify_branch(source.leaves[0], raw_age, actual, remap)
        return (edited,), None
    result = []
    for side, leaf in enumerate(source.leaves):
        a, z = side * 10, (side + 1) * 10
        start, stop = (a + int(raw_age <= a), z + int(raw_age <= z)) if raw_age is not None else (a, z)
        physical = actual[start:stop]
        virtual_names = {v: v for v in range(source.n)}
        for age, (pair, third, fresh) in enumerate(physical, 1):
            missing = sorted((set(pair) | ({third} if not fresh else set())) - virtual_names.keys())
            if missing:
                return tuple(result), {'failure': 'separate_constituent_uses_other_constituent_already_grown_name',
                                       'side': side, 'original_upper_step': start + age, 'third': third, 'payer': pair,
                                       'missing_grown_distinctions': missing}
            if fresh:
                assert third not in virtual_names
                virtual_names[third] = len(virtual_names)

        def name(v):
            return virtual_names[remap(v + 7 * side if v >= source.n else v)]

        edit_age = raw_age - a if raw_age is not None and a < raw_age <= z else None
        result.append(modify_branch(leaf, edit_age, menus.translate(physical, virtual_names.__getitem__), name))
    return tuple(result), None


def kept_payer(row):
    return tuple(row['payer']), row['third'], row['fresh']


def confirm_inserted(paid, tape, insertion_age):
    """Bind the extra write in all literal and completed comparison prefixes."""
    if insertion_age is None:
        return {'literal_trajectories_carrying_extra': 0, 'comparison_arms_carrying_extra': 0}
    extra = tape[insertion_age - 1]
    extra_knot = menus.law(extra)
    for obs in paid['literal'].values():
        row, = [r for r in obs['trace'] if r['birth'] == insertion_age]
        assert kept_payer(row) == extra and extra_knot in obs['stage']
    for label, fork in paid['earlier_forks'].items():
        if fork['mark_age'] >= insertion_age:
            # It is already in the validated real prefix of both branches.
            assert fork['mark_age'] != insertion_age
            continue
        shifted = faithful.shifted(extra, fork['private'][0])
        for arm in fork['arms'].values():
            row, = [r for r in arm['trace'] if r['birth'] == insertion_age]
            assert kept_payer(row) == shifted, (label, row, shifted)
    # Final and nested final forks are at the latest mark, so they inherit the
    # corresponding literal or earlier-fork prefix. The comparator itself
    # checks the complete decoded laws in both arms at every retained write.
    assert all(f['mark_age'] > insertion_age for key in ('final_forks', 'nested_forks') for f in paid[key].values())
    return {'literal_trajectories_carrying_extra': len(paid['literal']),
            'comparison_arms_carrying_extra': paid['decoded_comparisons']}


def earliest_cut_refusal(base, tape, cuts):
    for label, cut in cuts.items():
        trial = faithful.native.run(base, tape, cut=cut)
        if not trial['passes']:
            return {'failed_cut': label, 'first_refusal': trial['first_refusal']}
    return None


def grade_constituent(source, leaf, extra_relative, native):
    for lo, hi, axes, _, _ in leaf.leaf_checks:
        if extra_relative is not None and lo < extra_relative <= hi:
            compact, problem = independent_names(source.n, leaf.moves[lo:hi])
            problem = problem or chronology(source.base, compact)
            if problem:
                return {'status': 'standalone_first_join_chronology_refused', 'axes': axes, 'first_refusal': problem}
    raw = faithful.search.parent_raw(source.n, source.base, leaf)
    if not raw['passes']:
        return {'status': raw['stage'], 'raw': raw}
    table = raw['table']
    if not (table['before_full'] and len(table['after_missing']) == 2 and table['newly_excluded_exactly_signed_pair']):
        return {'status': 'constituent_signed_projection_changed', 'raw': raw}
    literal = earliest_cut_refusal(source.base, leaf.moves, raw['interventions'])
    if literal:
        return {'status': 'constituent_prescribed_cut_payer_refusal', 'raw': raw} | literal
    paid = matched_width.paid_controls(native, source.n, source.base, leaf.moves, leaf.axes, raw['signs'], raw['interventions'])
    if not paid['passes']:
        return {'status': 'constituent_' + paid['stage'], 'paid': paid, 'raw': raw}
    assert paid['decoded_comparisons'] == 50 and table['after_count'] == 126
    return {'status': 'paid_target_unchanged', 'raw': raw, 'paid': paid,
            'preservation': confirm_inserted(paid, leaf.moves, extra_relative)}


def update_root(old, actual, source_age, remap):
    def time(i):
        return i + int(source_age is not None and source_age <= i)
    p = dict(old)
    p['tape'] = actual
    for k in ('axes', 'outputs'):
        p[k] = tuple(map(remap, old[k]))
    p['third'] = remap(old['third'])
    p['losses'] = tuple(old['losses'])
    p['parents'] = tuple(b | {'output': remap(b['output']), 'axes': tuple(map(remap, b['axes'])),
                              'mark': time(b['mark']), 'ancestors': tuple(map(time, b['ancestors'])),
                              'cuts': tuple(b['cuts']), 'losses': tuple(b['losses'])} for b in old['parents'])
    return p


def second_in_actual_context(n, actual, second, proposal):
    start, stop = (p['mark'] for p in proposal['parents'])
    global_fresh = [z for _, z, fresh in actual[start:stop] if fresh]
    local_fresh = [z for _, z, fresh in second.moves if fresh]
    labels = dict(zip(local_fresh, global_fresh, strict=True))

    def name(v):
        return v if v < n else labels[v]

    return replace(second, moves=actual[:stop], output=name(second.output), axes=tuple(map(name, second.axes)),
                   mark=stop, ancestors=tuple(start + age for age in second.ancestors),
                   leaf_checks=tuple((start + a, start + b, tuple(map(name, xs)), words, cuts)
                                     for a, b, xs, words, cuts in second.leaf_checks))


def serial_tapes(n, parts, proposal, original_age):
    """Reorder the true prepared parts and transport the exact enclosing offers."""
    extra_top = original_age is not None and original_age > 20
    cut = max(b['mark'] for b in proposal['parents'])
    planned_tail = proposal['tape'][cut:]
    assert len(planned_tail) == 2 + int(extra_top)
    for order in ((0, 1), (1, 0)):
        stage, side_info = menus.together(parts, order, n)
        number = n + sum(fresh for _, _, fresh in stage)
        rename = {v: v for v in range(n)}
        # The actual global names in each branch have exactly their existing
        # birth order there. No growing name is aliased when the parts swap.
        start = 0
        for side, b in enumerate(proposal['parents']):
            start1 = b['mark']
            origin_names = [v for _, v, fresh in proposal['tape'][start:start1] if fresh]
            part_names = [v for _, v, fresh in parts[side].moves if fresh]
            shift = side_info[side]['output'] - parts[side].output
            rename.update((actual, local + shift) for actual, local in zip(origin_names, part_names, strict=True))
            start = start1
        for pair, v, fresh in planned_tail:
            if fresh:
                rename[v] = number
                number += 1
        yield order, stage + menus.translate(planned_tail, rename.__getitem__)


def grade_joined(source, parts, proposal, extra_age, native, observer):
    n, base = source.n, source.base
    axes, tape = proposal['axes'], proposal['tape']
    pins = dict(zip(axes[:-1], map(int, proposal['losses'][0][:-1]), strict=True))
    polarity = parent_polarity.parent_readings(n, base, parts, pins)
    if not (polarity['agreed'] and polarity['both_words_reached'] and polarity['top_output_sign'] == proposal['sign']):
        return {'status': 'enclosing_separate_parent_sign_or_shared_state_changed', 'polarity': polarity}
    detail = faithful.search.top_raw(n, base, proposal, (4, pins[4]))
    if not detail['passes']:
        return {'status': detail['stage'], 'raw': detail}
    table = detail['table']
    if not (table['before_full'] and table['after_count'] == 4094 and table['newly_excluded_exactly_signed_pair']):
        return {'status': 'enclosing_exact_projection_changed', 'raw': detail}
    if not all(row['distinct_fixed_original_four_to_three']['passes'] and
               row['distinct_fixed_original_four_to_three']['complete_original'] != row['original'] for row in detail['signs']):
        return {'status': 'enclosing_distinct_fixed_original_four_to_three_refused', 'raw': detail}
    direct = fixed_original_parents(n, base, parts, detail['signs'][0]['word'], proposal['sign'], int(detail['signs'][0]['original'], 16))
    reverse = fixed_original_parents(n, base, parts, detail['signs'][1]['word'], 1 - proposal['sign'], int(detail['signs'][1]['original'], 16))
    serial = []
    for order, names in serial_tapes(n, parts, proposal, extra_age):
        result = native.replay(names)
        serial.append({'order': order, 'trace': result})
        if not result['passes']:
            return {'status': 'enclosing_serial_chronology_refused', 'serial': serial, 'raw': detail}
        observer.trace(base, result['trace'])
    literal = earliest_cut_refusal(base, tape, detail['interventions'])
    if literal:
        return {'status': 'enclosing_prescribed_cut_payer_refusal', 'raw': detail} | literal
    paid = matched_width.paid_controls(native, n, base, tape, axes, detail['signs'], detail['interventions'])
    if not paid['passes']:
        return {'status': 'enclosing_' + paid['stage'], 'raw': detail, 'paid': paid}
    assert paid['decoded_comparisons'] == 82 and sum(len(x['cuts']) for x in detail['signs']) == 20
    return {'status': 'paid_target_unchanged', 'raw': detail, 'paid': paid, 'serial': serial,
            'fixed_complete_input_in_both_serial_orders': [direct, reverse],
            'preservation': confirm_inserted(paid, tape, extra_age)}


def grade(source, age=None, third=None, fresh=False):
    start = perf_counter()
    n = source.n
    payer = None if age is None else source.tape[age - 1][0]
    actual, remap = (source.tape, lambda v: v) if age is None else insertion(source.tape, age, payer, third, fresh)
    assert len(actual) == len(source.tape) + int(age is not None)
    before = source.base + menus.laws(actual[:age - 1]) if age is not None else source.base
    record = {'lower_distinctions': n, 'source_lower_sha256': object_sha(source.base),
              'source_age': age, 'old_or_fresh': ('fresh' if fresh else 'old') if age else None,
              'intended_move': None if age is None else source.tape[age - 1],
              'extra_move': None if age is None else actual[age - 1], 'changed_actual_tape': actual,
              'source_names_before_offer': len({v for k in before for v in k})}

    def finish(result, local=()):
        return record | {'verdict': 'harmless' if result['status'] == 'paid_target_unchanged' else 'spoils',
                         'first_stage': result['status'], 'complete_target': result, 'constituents': local,
                         'seconds': perf_counter() - start}

    observer = EarlierWords()
    anchors = declared_anchors(source.anchors) if source.anchors else nullcontext()
    with exact_only(observer) as gate, anchors:
        native = faithful.NativeReplay(source.base)
        on_tape = chronology(source.base, actual)
        if on_tape:
            return finish({'status': 'actual_physical_chronology_refused', 'first_refusal': on_tape})
        intact = native.replay(actual)
        if not intact['passes']:
            assert age is None or intact['first_refusal']['birth'] > age, 'An independently accepted alternative failed its own immediate gate'
            return finish({'status': 'actual_whole_ternary_gate_refused', 'intact': intact,
                           'first_refusal': intact['first_refusal']})
        observer.trace(source.base, intact['trace'])
        parts, problem = isolated(source, actual, age, remap)
        if problem:
            return finish({'status': 'independent_constituent_chronology_refused', 'first_refusal': problem})
        local = []
        for side, part in enumerate(parts):
            offset = 10 * side
            perturbed = age is not None and offset < age <= offset + 10
            if age is not None and not perturbed:
                assert part == source.leaves[side]
                local.append({'status': 'checked_unchanged_isolated_archive', 'receipt_arms': 50, 'side': side})
                continue
            checked = grade_constituent(source, part, age - offset if perturbed else None, native)
            local.append(checked | {'side': side})
            if checked['status'] != 'paid_target_unchanged':
                return finish(checked, local if source.root is not None else ())
        if source.root is None:
            result = local[0]
        else:
            proposal = update_root(source.root, actual, age, remap)
            if age is None or age <= 20:
                second = second_in_actual_context(n, actual, parts[1], proposal)
                contextual = grade_constituent(source, second, age, native)
                local.append(contextual | {'side': 1, 'input_stage': 'both_actual_constituents_at_second_mark'})
                if contextual['status'] != 'paid_target_unchanged':
                    return finish(contextual | {'status': 'contextual_later_constituent_' + contextual['status']}, local)
            else:
                local.append({'status': 'unchanged_actual_prefix_at_second_mark', 'side': 1})
            result = grade_joined(source, parts, proposal, age, native, observer)
        return finish(result | {'actual_root_chronology': intact, 'exact_whole_ternary_checks': gate.TRACE,
                                'old_prebirth_certificates': list(observer.rows.values())}, local if source.root is not None else ())
