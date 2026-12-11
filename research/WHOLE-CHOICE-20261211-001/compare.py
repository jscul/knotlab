"""Compare independent answers, including all positive ordered pairs, on identical stages."""
import json
from pathlib import Path

base = Path(__file__).resolve().parent
fixtures = json.loads((base/'relations.json').read_text())
first = {(r['start'], r['T']): r for r in json.loads((base/'replay/results.json').read_text())}
review = {(r['core'], r['T']): r for r in json.loads((base/'referee/results.json').read_text())}
assert len(fixtures) == len(first) == len(review) == 6
overlap = [
    ('X pending', 'pre_x_finish', 'X_claim'), ('saved', 'saved', 'X_finish'),
    ('Y advance pending', 'y_claim', 'Y_advance_claim'), ('Y advance', 'y_finish', 'Y_advance_finish'),
    ('P pending', 'p_claim', 'P_claim'), ('P finished', 'p_finish', 'P_finish'),
    ('Q pending', 'q_claim', 'Q_claim'), ('Q finished', 'q_finish', 'Q_finish'),
    ('X advance pending', 'x_first_claim', 'X_advance_claim'),
    ('X advance', 'x_first_finish', 'X_advance_finish'),
    ('second advance pending', 'x_second_claim', 'X_second_advance_claim'),
    ('second advance', 'x_second_finish', 'X_second_advance_finish'),
    ('Q and X advance pending', 'q_pending_x_claim', 'X_advance_with_Q_pending_claim'),
    ('X advance with Q pending', 'q_pending_x_finish', 'X_advance_with_Q_pending_finish')]
totals = dict(stages=0, pairs=0, bindings=0, inputs=0, maker_matches=0, empty=0)
for r in fixtures:
    key = r['start'], r['T']
    assert r['H'] == review[key]['H']
    for row, (tag, name, lab) in zip(r['stages'], overlap, strict=True):
        assert tag == row['stage']
        x = first[key]['stages'][name]
        y = review[key]['snapshots'][lab]
        earlier = x['earlier_requirements']
        assert r['sources'] == sorted([earlier['initial'], *earlier['earlier_products']])
        assert r['H'] == earlier['earlier_outputs'][-1]
        assert row['knots'] == x['physical_knots'] == y['knots']
        assert row['candidates'] == len(x['complete_candidates']) == y['completed_outside_old']
        assert x['whole_witnesses'] == y['maker_matches']
        assert row['ordered_pairs'] == y['ordered_pairs_tested']
        assert row['bindings'] == sorted(y['ordered_edges'])
        assert row['actual'] == x['actual_eligible'] == y['offered_partners']
        assert row['actual'] == row['selected'] == y['ordered_kept']
        for a, b in [('whole_and_independent_immediate_inputs','maker_then_direct'),
                     ('whole_and_no_matching_immediate_input','maker_then_no_matched_immediate_input'),
                     ('whole_and_no_matching_ancestor','maker_then_no_earlier_match'),
                     ('direct_independence_alone','direct_only')]:
            assert x['filters'][a]['survivors'] == y[b]
            if b != 'direct_only':
                assert y[b] == row['actual']
        totals['stages'] += 1
        totals['pairs'] += row['ordered_pairs']
        totals['bindings'] += len(row['bindings'])
        totals['inputs'] += x['candidate_input_checks']
        totals['maker_matches'] += sum(map(len, x['whole_witnesses'].values()))
        totals['empty'] += not row['actual']
print(totals)
