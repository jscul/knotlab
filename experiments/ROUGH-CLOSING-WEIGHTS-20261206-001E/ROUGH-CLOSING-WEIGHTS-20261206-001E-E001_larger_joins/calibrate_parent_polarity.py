"""Confirm the repaired final-sign input on the supplied and reached controls."""

from functools import partial
from sys import modules
from time import perf_counter
from unittest.mock import patch

from calibrate import supplied_fixture
from earlier import ARTIFACTS, file_sha, read, save
from faithful_replay import NativeReplay, menus, search
from job import paths
from matched_width import paid_controls
from parent_polarity import parent_readings, signed_output_table, supported_words
from wide_reading import exact_table, independent_words


def separate_parents(n, together):
    cutoff, prior_new = 0, 0
    parents = [None, None]
    for side in together['serial_order']:
        mark = together['parents'][side]

        def original_name(v):
            return v - prior_new if v >= n else v

        moves = menus.translate(together['tape'][cutoff:mark['mark']], original_name)
        parents[side] = menus.Branch(moves, original_name(mark['output']), tuple(map(original_name, mark['axes'])),
                                    mark['losses'], mark['cuts'], len(moves),
                                    tuple(age - cutoff for age in mark['ancestors']), (), None, 'supplied_depth_three')
        cutoff = mark['mark']
        prior_new += sum(fresh for _, _, fresh in moves)
    assert cutoff == len(together['tape']) - 2 and all(parents)
    return tuple(parents)


def supplied():
    n, base, before, shared = supplied_fixture()
    parents = separate_parents(n, before)
    pins = dict(zip(before['axes'][:-1], map(int, before['losses'][0][:-1]), strict=True))
    measured = parent_readings(n, base, parents, pins)
    assert measured['both_words_reached'] and measured['agreed'] and before['sign'] == measured['top_output_sign']
    assert {m['output_value'] for m in measured['individual_readings']} == {before['sign']}
    paid = partial(paid_controls, NativeReplay(base))
    result = []
    for order in ((0, 1), (1, 0)):
        options = menus.top_menu(n, base, parents, pins, measured['top_output_sign'])
        for candidate in options:
            if candidate['serial_order'] != order:
                continue
            left = candidate['parents'][0]
            known_payer = candidate['tape'][left['mark']-1][0]
            if candidate['tape'][-2][0] == known_payer and left['output'] in candidate['tape'][-1][0]:
                break
        else:
            raise AssertionError('The known native payer is unavailable in this supplied serial order')
        if order == (0, 1):
            assert candidate == before
        assert len(candidate['axes']) == 22 and len(candidate['tape']) == 46
        prior = base + menus.laws(candidate['tape'][:-1])
        table = signed_output_table(prior, candidate['outputs'], pins)
        assert supported_words(table) == tuple(frozenset([w]) for w in measured['expected_output_words'])
        with patch.object(modules['readout'], 'exact_table', exact_table):
            raw = search.top_raw(n, base, candidate, shared)
        assert raw['passes'] and raw['table']['before_count'] == 1 << 22
        assert raw['table']['after_count'] == (1 << 22) - 2
        checked = independent_words(n, base, candidate, raw)
        matched = paid(n, base, candidate['tape'], candidate['axes'], raw['signs'], raw['interventions'])
        assert matched['passes'] and matched['decoded_comparisons'] == 146
        result.append({'order': order, 'writes': len(candidate['tape']), 'width': len(candidate['axes']),
                       'before': raw['table']['before_count'], 'after': raw['table']['after_count'],
                       'minus_each_named_cause': len(raw['interventions']), 'decoded_comparisons': matched['decoded_comparisons'],
                       'independent': checked, 'outputs_immediately_before_closing': table})
    return {'parent_polarity': measured, 'fully_replayed_both_serial_orders': result}


def reached_native_parents():
    receipt = ARTIFACTS / 'paid/w100-n320/0009.json.gz'
    bank, _ = paths('w100-n320')
    old, source = read(receipt), read(bank)
    base = tuple(map(tuple, source['base']))
    original_pins = dict(old['conditional_route_row']['signed']['nominated_original_pins'])
    parents = tuple(menus.Branch(**v) for v in old['elected_parent_tapes'])
    assert all(p['paid_top'] for p in old['parent_checks'])
    measured = parent_readings(source['n'], base, parents, original_pins)
    assert measured['both_words_reached'] and measured['expected_output_words'] == ('11', '00')
    return {'old_receipt_sha256': file_sha(receipt), 'parents_are_the_same_two_paid_depth_three_tapes': True,
            'parent_polarity': measured, 'no_new_outer_spelling_read': True}


def main():
    started = perf_counter()
    results = {'supplied': supplied(), 'native_refusal_before_any_new_signed_outer_query': reached_native_parents(),
               'seconds': perf_counter()-started}
    path = ARTIFACTS / 'calibration/paid_parent_polarity.json.gz'
    save(path, results)
    print(path, file_sha(path), results['seconds'], flush=True)


if __name__ == '__main__':
    main()
