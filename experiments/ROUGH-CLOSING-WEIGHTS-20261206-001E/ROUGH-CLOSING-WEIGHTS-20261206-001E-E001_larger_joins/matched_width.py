"""Fully funded true/neutral comparisons without duplicating a wide table."""

from itertools import combinations

from faithful_replay import (
    NativeReplay, Refused, advance, held_pairs, law, lift, menus, offer, private_gate,
    realizes, rename, shifted, signed_word, verified_cuts, without,
)


def decoded(stages, pivot):
    return tuple(sorted(tuple(rename(k, pivot)) for k in stages))


def compare_fork(n, prefix, marking, age, tail, anchor, axes, targets, models, earlier):
    pivot = max(v for row in prefix for v in row) + 1
    assert pivot >= n and not marking[2]
    p, q = pivot, pivot + 1
    translated = rename(axes, pivot)
    info = {'anchor': anchor, 'private': (p, q), 'lift_opposite_real_names': (anchor[0], marking[1]),
            'mark_age': age, 'encoded_axes': translated}
    sponsors = []
    base = prefix
    for move, cert in ((offer(anchor, p, True), private_gate(prefix, anchor, p)),
                       (offer((anchor[0], p), q, True), private_gate(prefix, anchor, p, q))):
        if not cert['passes']:
            return info | {'passes': False, 'sponsors': sponsors, 'first_refusal': cert}
        try:
            base, line = advance(base, move, age, 'private_sponsor')
        except Refused as err:
            return info | {'passes': False, 'sponsors': sponsors, 'first_refusal': err.row}
        sponsors.append(line | {'private_native_gate': cert})

    outcomes, endings = {}, {}
    z = marking[1]
    for branch, first in (('true', marking), ('fresh', offer((p, q), z, False))):
        stage, real = base, prefix
        history = []
        writes = ((age, first, marking if branch == 'true' else None),) + tuple(
            (stamp, shifted(actual, pivot), actual) for stamp, actual in tail)
        for real_age, move, raw in writes:
            try:
                stage, line = advance(stage, move, real_age, branch)
            except Refused as err:
                failure = err.row
                break
            if raw is not None:
                real += (law(raw),)
            cert = private_gate(real, anchor, p, q, z if branch == 'fresh' else None)
            if not cert['passes']:
                failure = line | {'whole_private_gate': cert}
                break
            reduced = tuple(k for k in stage if p not in k and q not in k)
            assert tuple(sorted(reduced)) == decoded(real, pivot)
            history.append(line | {'whole_private_gate': cert})
        else:
            assert tuple(sorted(real)) == tuple(sorted(targets[branch]))
            endings[branch] = stage
            lifted = []
            for row in models[branch]:
                model = state = int(row['state'], 16)
                for mark in (*earlier, info):
                    state = lift(state, mark)
                original_mask = (1 << n) - 1
                assert state & original_mask == model & original_mask
                assert realizes(stage, state) and signed_word(state, translated) == row['word']
                lifted.append(row | {'private_full_state': hex(state), 'same_origins': hex(state & original_mask)})
            outcomes[branch] = {'passes': True, 'trace': history, 'exact_projected_all_real_states': True,
                                'decoded_axes': axes, 'lifted': lifted,
                                'universal_lift': 'p=1 minus actual a; q=1 minus offered real z'}
            continue
        outcomes[branch] = {'passes': False, 'trace': history, 'first_refusal': failure}
    return info | {'passes': all(r['passes'] for r in outcomes.values()), 'sponsors': sponsors, 'arms': outcomes, 'endpoints': endings}


def find_fork(n, prefix, marks, age, tail, axes, targets, models, *, earlier=(), preferred=()):
    if max(v for row in prefix for v in row) < n - 1:
        return {'passes': False, 'failure': 'literal_removal_hides_the_final_original_name', 'attempts': ()}
    held = held_pairs(prefix)
    failed = []
    for mark in marks:
        disallowed = set(axes) | set(mark[0]) | {mark[1]}
        anchors = tuple(pair for pair in sorted(held) if pair[1] < n and not disallowed.intersection(pair))
        tested = tuple(pair for pair in preferred if pair in anchors) + tuple(pair for pair in anchors if pair not in preferred)
        for pair in tested:
            result = compare_fork(n, prefix, mark, age, tail, pair, axes, targets, models, earlier)
            if result['passes']:
                return result | {'reinstall_payer': mark[0], 'earlier_refusals': failed}
            failed.append({'anchor': pair, 'reinstall_payer': mark[0], 'initial_failure': result.get('first_refusal'),
                           'first_refusal_by_arm': {k: a.get('first_refusal') for k, a in result.get('arms', {}).items() if not a['passes']}})
    return {'passes': False, 'failure': 'no_native_private_fork_with_unchanged_payers', 'attempts': failed}


def short(fork):
    return {k: value for k, value in fork.items() if k != 'endpoints'}


def paid_controls(replay, n, base, tape, axes, signed, interventions, *, nested=True, preferred=()):
    assert replay.base == base
    literal = verified_cuts(replay, tape, signed, interventions)
    if not literal['passes']:
        return literal
    actual = literal['literal']
    intact, age = actual['intact']['stage'], len(tape)
    final, earlier, nested_forks = {}, {}, {}

    def evidence(label, true):
        result = []
        for row in signed:
            word = row['word']
            if label != 'intact':
                state = row['cuts'][label]['crossed']
            elif true:
                state, word = row['after_sibling'], row['sibling_word']
            else:
                state = row['before']
            result.append({'state': state, 'word': word, 'classification': label})
        return result

    for label, row in actual.items():
        stage = row['stage']
        models = {'true': evidence(label, True), 'fresh': evidence(label, False)}
        result = find_fork(n, stage[:-1], (tape[-1],), age, (), axes, {'true': stage, 'fresh': stage[:-1]}, models, preferred=preferred)
        final[label] = short(result)
        if not result['passes']:
            return literal | {'passes': False, 'stage': 'final_fork', 'failed_role': label, 'final_forks': final}
    for label, (lower, birth) in interventions.items():
        if lower is not None:
            prefix = without(base, lower)
            omitted = base[lower]
            held = held_pairs(prefix)
            choices = tuple(offer(p, next(iter(set(omitted) - set(p))), False) for p in combinations(omitted, 2) if p in held)
            mark = 0
        else:
            prefix = base + menus.laws(tape[:birth - 1])
            choices = (tape[birth - 1],)
            mark = birth
        reduced = actual[label]['stage']
        models = {'true': evidence('intact', True), 'fresh': evidence(label, True)}
        fork = find_fork(n, prefix, choices, mark, tuple(enumerate(tape[mark:], mark + 1)), axes,
                         {'true': intact, 'fresh': reduced}, models, preferred=preferred)
        earlier[label] = short(fork)
        if not fork['passes']:
            return literal | {'passes': False, 'stage': 'earlier_reinstallation', 'failed_role': label,
                              'final_forks': final, 'earlier_forks': earlier}
        if nested:
            for kind, stage in fork['endpoints'].items():
                source = 'intact' if kind == 'true' else label
                mapped = shifted(tape[-1], fork['private'][0])
                models = {'true': evidence(source, True), 'fresh': evidence(source, False)}
                result = find_fork(n, stage[:-1], (mapped,), age, (), fork['encoded_axes'],
                                   {'true': stage, 'fresh': stage[:-1]}, models, earlier=(fork,), preferred=preferred)
                nested_forks[label + '_' + kind] = short(result)
                if not result['passes']:
                    return literal | {'passes': False, 'stage': 'nested_final_fork', 'failed_role': label + '_' + kind,
                                      'final_forks': final, 'earlier_forks': earlier, 'nested_forks': nested_forks}
    return literal | {'final_forks': final, 'earlier_forks': earlier, 'nested_forks': nested_forks,
                      'decoded_comparisons': 2 * (len(final) + len(earlier) + len(nested_forks)),
                      'whole_state_extension_proof': True}
