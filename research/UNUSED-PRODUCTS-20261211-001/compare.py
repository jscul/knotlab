"""Compare the two retained enumerations, identifying their two fresh names."""
from pathlib import Path
import json

here = Path(__file__).resolve().parent
main, ref = [json.loads((here / lane / 'results.json').read_text())
             for lane in ('replay', 'referee')]
reference = {(r['core'], r['T']): r for r in ref}
assert len(reference) == len(ref) == len(main) == 6
assert set(reference) == {(r['start'], r['T']) for r in main}
n = pairs = 0
for row in main:
    other = reference[row['start'], row['T']]
    extra = row['additional_writes_in_order']
    equivalent = other['writes']['additional']
    rename = {u[-1]: v[-1] for u, v in zip(extra, equivalent)}
    assert [[rename.get(x, x) for x in knot] for knot in extra] == equivalent
    for stage, key in zip(row['stages'], ('saved', 'additional_claim_only', 'additional_finished'), strict=True):
        b = other[key]
        n += 1
        assert stage['written_knots'] == b['knots'] and stage['existing_names'] == b['names']
        assert b['h'] == row['earlier_output_H']
        assert b['offered_partners'] == stage['eligible_with_H']
        assert {str(rename.get(int(i), int(i))): item['inputs']
                for i, item in stage['candidates'].items()} == b['unused_makers']
        assert stage['tested_inputs'].keys() == b['input_probes'].keys()
        for i, signs in stage['tested_inputs'].items():
            expected = b['input_probes'][i]
            for sign, result in signs.items():
                assert result['witnesses'] == expected['any_name']
                assert (int(sign) in result['values']) == expected['equal_a_possible']
                assert (1-int(sign) in result['values']) == expected['opposite_a_possible']
        for scan, label in [('original thirds', 'starting_thirds'), ('all names', 'any_name')]:
            left, right = stage['scans'][scan], b['counts'][label]
            assert [rename.get(i, i) for i in left['sole_passing_side_against_all']] == (
                [] if right['choice'] is None else [right['choice']])
            counts = left['unilateral_successful_input_counts']
            same = sorted(rename.get(int(i), int(i)) for i, count in counts.items() if count == 1)
            assert same == right['exactly_one_input']
            check = {tuple(p['candidates']): p for p in right['pairs']}
            assert len(check) == len(left['pair_comparisons'])
            for p in left['pair_comparisons']:
                q = check.pop(tuple(rename.get(i, i) for i in p['candidates']))
                assert p['shared_inputs'] == q['shared_inputs']
                assert {str(rename.get(int(i), int(i))): sorted(map(int, hits))
                        for i, hits in p['passing_inputs_and_witnesses'].items()} == {
                            i: v for i, v in q['passing_inputs'].items() if v}
                pairs += 1
            assert not check
assert (n, pairs) == (18, 144)
print(n, 'stages and', pairs, 'pair comparisons across the two scans agree.')
