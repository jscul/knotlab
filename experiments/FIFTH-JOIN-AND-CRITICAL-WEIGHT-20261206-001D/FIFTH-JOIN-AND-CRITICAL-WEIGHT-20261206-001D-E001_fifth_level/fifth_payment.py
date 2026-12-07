"""Repeat the paid closing only after both fourth-level parents are earned."""

from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from sys import modules
from unittest.mock import patch

from pysat.solvers import Minisat22

from fourth_archive import faithful_replay, matched_width, paid_search, parent_polarity, wide_reading


menus = faithful_replay.menus
search = faithful_replay.search


@dataclass(frozen=True)
class PaidFourth:
    branch: object
    retained_pair: tuple


def actual_fourth(verified):
    proposal, raw = verified['proposal'], verified['raw']
    assert verified['paid']['passes'] and verified['independent']['passes'] and raw['passes']
    tape = tuple((tuple(pay), third, fresh) for pay, third, fresh in proposal['tape'])
    cuts = tuple(i for i, birth in raw['interventions'].values() if i is not None)
    assert len(set(cuts)) == len(cuts) == 16
    ancestors = {p['mark'] for p in proposal['parents']} | {a for p in proposal['parents'] for a in p['ancestors']}
    branch = menus.Branch(tape, proposal['third'], tuple(proposal['axes']), tuple(proposal['losses']), cuts,
                          len(tape), tuple(sorted(ancestors)), (), None, 'depth_four')
    pair = tuple(verified['surviving_output_and_recurrence']['held_pair_for_a_further_fresh_birth'])
    assert branch.output in pair and pair in faithful_replay.held_pairs(menus.laws(tape))
    return PaidFourth(branch, pair)


def exact_joint_words(stage, outputs, frozen_original, n):
    table = parent_polarity.signed_output_table(stage, outputs, {v: (frozen_original >> v) & 1 for v in range(n)})
    return table[0]['pair_words']


def fixed_original_parents(n, base, parents, signed, sign, state):
    """Same complete input in the two histories played alone and either serial order."""
    desired = str(sign) * 2
    individual = []
    pins = tuple(v + 1 if state >> v & 1 else -v - 1 for v in range(n))
    for branch in parents:
        stage = base + menus.laws(branch.moves)
        encoded = [tuple(s * (v + 1) for v in row) for row in stage for s in (1, -1)]
        output = branch.output + 1 if sign else -branch.output - 1
        with Minisat22(bootstrap_with=encoded) as board:
            assert not board.solve(assumptions=(*pins, -output))
            assert board.solve(assumptions=(*pins, output))
            witness = sum(1 << (v - 1) for v in board.get_model() if v > 0)
        assert faithful_replay.realizes(stage, witness) and witness % (1 << n) == state
        individual.append({'output': branch.output, 'allowed_value': sign, 'full_state': hex(witness)})
    orders = []
    for order in ((0, 1), (1, 0)):
        tape, information = menus.together(parents, order, n)
        outputs = tuple(info['output'] for info in information)
        worlds = exact_joint_words(base + menus.laws(tape), outputs, state, n)
        assert all((word == desired) == (witness is not None) for word, witness in worlds.items())
        orders.append({'order': order, 'outputs': outputs, 'pair_words': worlds})
    return {'word': signed, 'fixed_original': hex(state), 'individual': individual, 'serial_orders': orders}


def current_retained_payers(proposal, sides, n):
    answers = []
    for info, side in zip(proposal['parents'], sides, strict=True):
        offset = info['output'] - side.branch.output
        answers.append(tuple(sorted(x + offset if x >= n else x for x in side.retained_pair)))
    return tuple(answers)


def candidates(n, base, sides, pins, sign):
    parents = tuple(side.branch for side in sides)
    menu = []
    for p in menus.top_menu(n, base, parents, pins, sign):
        use = p['tape'][-2][0] in current_retained_payers(p, sides, n)
        menu.append(p | {'uses_certified_companion': use})
    return sorted(menu, key=lambda p: (not p['uses_certified_companion'], p['serial_order'], p['tape'][-2:]))


def try_fifth(n, base, sides, pins, shared, *, paid_limit=8):
    parents = tuple(p.branch for p in sides)
    assert len(set(parents[0].cuts + parents[1].cuts)) == 32
    measured = [set(p.axes) & set(range(n)) for p in parents]
    assert measured[0] & measured[1] == {shared[0]} and set(pins) == measured[0] | measured[1]
    polarity = parent_polarity.parent_readings(n, base, parents, pins)
    if not (polarity['both_words_reached'] and polarity['agreed']):
        return {'stage': 'actual_fourth_outputs_do_not_agree', 'polarity': polarity}
    sign = polarity['top_output_sign']
    stage_menu = candidates(n, base, sides, pins, sign)
    native = faithful_replay.NativeReplay(base)
    exact = lru_cache(maxsize=48)(wide_reading.exact_table)
    rows, counts = [], Counter()
    winner = None
    for order, proposal in enumerate(stage_menu, 1):
        tape, outputs = proposal['tape'], proposal['outputs']
        named = modules['readout'].top_interventions(proposal)
        cuts = {key: (i, age) for key, (i, age, _) in named.items()}
        assert len(cuts) == 34
        paid_prefix = search.cheap_roles(base, tape, cuts)
        row = {'position': order, 'proposal': proposal}
        if paid_prefix:
            stage = 'retained_offer_failure'
            row['first_refusal'] = paid_prefix
        else:
            prior = base + menus.laws(tape[:-1])
            signed_outputs = parent_polarity.signed_output_table(prior, outputs, pins)
            assert parent_polarity.supported_words(signed_outputs) == tuple(frozenset((w,)) for w in polarity['expected_output_words'])
            row['signed_outputs_before_closing'] = signed_outputs
            with patch.object(modules['readout'], 'exact_table', exact):
                raw = search.top_raw(n, base, proposal, shared)
            row['raw'] = raw
            if not raw['passes']:
                stage = raw['stage']
            elif not (raw['table']['before_full'] and raw['table']['newly_excluded_exactly_signed_pair']
                      and len(raw['table']['after_missing']) == 2):
                stage = 'additional_missing_words'
            elif not (raw['width_above_both_parent_readings'] and raw['measured_grown_same_original']):
                stage = 'missing_measured_grown_reversal'
            elif any(not s['distinct_fixed_original_four_to_three']['passes'] or
                     s['distinct_fixed_original_four_to_three']['complete_original'] == s['original'] for s in raw['signs']):
                stage = 'distinct_fixed_original_four_to_three_failure'
            elif counts['full_paid_compared'] == paid_limit:
                stage = 'raw_qualifier_after_paid_limit'
            else:
                counts['full_paid_compared'] += 1
                row['same_complete_inputs_on_both_parents'] = [fixed_original_parents(
                    n, base, parents, s['word'], sign ^ index, int(s['original'], 16)) for index, s in enumerate(raw['signs'])]
                matched = matched_width.paid_controls(native, n, base, tape, proposal['axes'], raw['signs'], cuts)
                row['paid'] = matched
                if matched['passes']:
                    assert matched['decoded_comparisons'] == 274
                    row['independent'] = wide_reading.independent_words(n, base, proposal, raw)
                    row['output_and_next_payer'] = paid_search.surviving_output(base, proposal, raw)
                    winner = row
                    break
                stage = matched['stage']
        counts[stage] += 1
        rows.append(row | {'stage': stage})
    return {'stage': 'fully_paid_fifth_level' if winner else 'fixed_fifth_menu_finished', 'polarity': polarity,
            'rows': rows, 'counts': dict(counts), 'menu_spellings': len(stage_menu), 'first_witness': winner}
