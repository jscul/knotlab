"""Reconcile long and short physical prefixes, including each signed deletion."""
from pathlib import Path
import json

base = Path(__file__).resolve().parent
main = json.loads((base/'replay/results.json').read_text())['starts']
audit = {row['core']: row for row in json.loads((base/'referee/results.json').read_text())}
control = {(row['core'], row['T']):row for row in json.loads((base/'controls.json').read_text())}
assert set(audit) == {r['start'] for r in main} == {5,6}
n = cuts = 0
for r in main:
    core = r['start']
    signed = audit[core]
    assert {row['T'] for row in r['results']} == {4,8,16,32}
    for row in r['results']:
        t = row['T']
        if t == 32:
            continue
        shorter = signed['targets'][str(t)]
        check = control[core,t]
        assert row['observed_actual_names'] == check['long']
        for k in ('A','B','C'):
            lit, saved = shorter[k], row['copies'][k]
            read = lit['hidden_reading']
            assert read['canonical_checked']
            assert read['names'] == check['long']
            assert read['missing'] == row['intact_knotlab']['excluded']
            assert read['allowed_at_a_0_a_1'] == saved['fixed_a_words']
            assert read['allowed'] == saved['unconditioned_words']
            for source, name in [('arrival', 'Y'), ('earlier','predecessor')]:
                four = signed['small_readings'][k][name]
                other = check['copies'][k][source]
                assert four['names'] == other['four'] and four['missing'] == other['missing']
            by_output = {'Y_at_4':saved['arrival_omission'],
                         'Y_predecessor_at_4':saved['predecessor_omission']}
            for stage in saved['selected_uses']:
                for role, target in [('X','product'), ('H_use','H_use'), ('Q_use','Q_use')]:
                    by_output[role+'_'+str(stage['p'])] = stage[target]
            assert by_output.keys() == lit['omissions'].keys()
            for key, result in by_output.items():
                verified = lit['omissions'][key]
                assert verified['all_words_released'] == result['released']
                left = {frozenset(c):result['accepting_anchor_values_in_excluded_word_order']
                        for c in result['knots_tested_separately']}
                right = {frozenset(c['omitted_knot']):c['a_values_for_each_old_missing_word']
                         for c in verified['per_knot']}
                assert left == right and len(left) == 2, (key, left, right)
                cuts += 2
            n += 1
print(n, 'matching tables,', cuts, 'matching single-omission results')
