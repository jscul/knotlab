"""Reconcile named meetings in the exhaustive, signed, and order checks."""
from itertools import product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def cases(file, start, count):
    raw = json.loads((HERE/file).read_text())
    rows = raw['cases'] if isinstance(raw, dict) else raw
    keys = {(r[start], r[count]): r for r in rows}
    assert len(keys) == len(rows)
    return keys


def check():
    replay = cases('replay/results.json', 'start', 'T')
    signed = cases('referee/results.json', 'core', 'T')
    controls = cases('controls.json', 'start', 'count')
    assert set(replay) == set(signed) == set(product((5, 6), (4, 8)))
    assert set(controls) == set(product((5, 6), (4, 8, 16)))
    trials = accepted = tables = offered = 0
    for key, r in replay.items():
        u, c = signed[key], controls[key]
        assert u['knots'] == r['knots'] == c['knots']
        assert u['recovered_S'] == r['earlier_S'] == c['requirements']
        assert u['actual_X'] == c['product']
        assert u['scored_H'] == r['actual_H'] == c['partner']
        assert u['actual_both_writes_validated'] and u['canonical_actual_and_rivals']['K1_K2_K3']
        v, y = c['true_inputs']
        z, h = c['product'], c['partner']
        assert sorted((v, y)) == r['actual_meeting']
        assert r['actual_finished_product_and_partner'] == sorted((z, h))
        assert r['completed_names'] == u['completed_population']
        assert r['written_pairs_excluded'] == u['occupied_completed_pairs']
        assert r['all_pairs_before_exclusions'] == u['pairs_before_exclusions']
        counts = r['tallies']['all']
        assert counts['trials'] == u['admitted_trials_in_full_population']
        legal = {frozenset(i['pair']) for i in r['offered_pairs_with_completed_inputs']}
        full = list(map(frozenset, u['actual_complete_offer_menu']))
        assert len(full) == r['offered_pairs_total']
        # Input pairs may include earlier products. The comparison names exclude S.
        initial = u['recovered_start'][2]
        completed = set(u['observed_completed']) | (set(u['recovered_S']) - {initial})
        assert len(completed) == u['completed_population']
        assert legal == {pair for pair in full if pair <= completed}
        assert len(legal) == counts['actually_offered']
        hits = {frozenset(i['pair']): i for i in r['answers']}
        assert len(hits) == len(r['answers']) == counts['sole_z']
        assert set(hits) & legal == {frozenset((v, y))}
        right_h = {p: a for p, a in hits.items() if a['h'] == h}
        expected = {frozenset((i, j)): i for i, j in product(c['V'], c['Y'])}
        assert {p: a['w'] for p, a in right_h.items()} == expected
        assert len(expected) == counts['same_H_and_direct_use'] == c['family_passing']
        assert all(a['strong_use'] and a['sources'] == [a['w']] for a in right_h.values())
        assert r['tallies']['holding_V']['same_H'] == len(c['Y'])
        assert r['tallies']['holding_arrival']['same_H'] == len(c['V'])
        assert r['tallies']['unused_only']['same_H'] == 1
        for name, literal in u['trial_results'].items():
            pair = frozenset(literal['proposed_inputs'])
            assert literal['actual_offer'] == (pair in legal)
            if name == 'next_V_advance':
                assert pair in legal and pair not in hits and not literal['arrows']
                continue
            assert literal['arrows'] == [[expected[pair], z]]
            assert literal['located_partner'] == h and literal['stricter_test_passed']
            assert pair in right_h and literal['passes_local_test_for_H_use']
        wide = r['larger_observation_control']
        assert u['fixed_V_equal_for_z_as_end_or_extra_input'] and not wide['single_differences']
        assert len(u['fixed_V_equal_named_tables']) == wide['single_old_name_readings']
        assert wide['rival_pair'] == sorted(c['predecessor'])
        assert set(wide['with_V_differences']) == {str(y), str(c['predecessor'][1])}
        assert c['larger_reading'][0]['word'] in wide['with_V_differences'][str(y)]['only_rival']
        trials += counts['trials']
        accepted += len(expected)
        offered += len(legal)
        tables += wide['single_old_name_readings']
    print('Trials:', trials, 'right partner:', accepted, 'offered trials:', offered,
          'both:', len(replay), 'fixed V tables:', tables)


if __name__ == '__main__':
    check()
