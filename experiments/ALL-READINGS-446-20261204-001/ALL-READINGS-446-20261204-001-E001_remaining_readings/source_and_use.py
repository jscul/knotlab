"""Check the source laws that explain the exact three lower dependencies on the selected bins."""
import json
from pathlib import Path

from pysat.solvers import Glucose4

from returning_originals import OUT, SOURCE_SEAL, clauses, literal, original_pins, sealed_json


CONTROL_SEAL = '78ea9560957efb4200425ba4196df68d52a47fa1'
CONTROL = OUT / 'control/rank-003'
RANK = OUT / 'actual/rank-0003'


def force(values, law, missing, trace):
    others = [i for i in law if i != missing]
    assert len(others) == 2 and missing not in values and values[others[0]] == values[others[1]]
    values[missing] = 1 - values[others[0]]
    trace.append({'law': list(law), 'forced_name': missing, 'value': values[missing]})


def source_chain(base, births, word, support, t):
    values = {i: (word >> i) & 1 for i in support}
    facts = []
    for law, missing in [(base[1], 23), (base[2], 20), (base[7], 1), (base[4], 19),
                         (births[20], 17), (births[26], 32), (births[31], 5), (births[6], 21)]:
        force(values, law, missing, facts)
    test = dict(values)
    test[30] = t
    conditional = []
    for law, missing in [(births[58], 37), (births[88], 48), (births[106], 58), (births[197], 55)]:
        force(test, law, missing, conditional)
    forbidden = [test[v] for v in births[103]]
    assert forbidden == [t, t, t]
    values[30] = 1 - t
    final = []
    force(values, births[396], 157, final)
    assert values[157] == t
    return {'original_anchor': f'0x{word:07x}', 'pins': {i: (word >> i) & 1 for i in support},
            'deductions': facts, 'trial_30': t, 'conditional_deductions': conditional,
            'contradicted_birth_104': births[103], 'forbidden_values': forbidden,
            'therefore_30': values[30], 'birth_397': final}


def run():
    sel, _ = sealed_json(RANK / 'selection.json', SOURCE_SEAL)
    actual, _ = sealed_json(RANK / 'deletions.json', SOURCE_SEAL)
    ret = json.loads((OUT / 'returning_originals.json').read_bytes())
    source = sel['base'] + sel['births'][:397]
    sufficient = []
    for key in ('descending', 'ascending'):
        core, _ = sealed_json(CONTROL / f'cores/core-397-{key}.json', CONTROL_SEAL)
        rows = core['source_indices']
        raw = [source[x] for x in rows]
        mapping = {int(k): v for k, v in dict(core['fresh_name_map']).items()}
        assert [sorted(mapping.get(i, i) for i in law) for law in raw] == core['private_laws']
        with Glucose4(bootstrap_with=clauses(raw)) as solver:
            for word, t in zip(sel['anchors'], sel['licensed_signs'], strict=True):
                pins = original_pins(sel['support'], word)
                assert solver.solve(assumptions=pins + [literal(157, t)])
                assert not solver.solve(assumptions=pins + [literal(157, 1 - t)])
        sufficient.append({'order': key, 'law_count': len(rows),
                           'starting_indices': [i for i in rows if i < len(sel['base'])],
                           'grown_births': [i - len(sel['base']) + 1 for i in rows if i >= len(sel['base'])]})
    common = set(sufficient[0]['starting_indices']) & set(sufficient[1]['starting_indices'])
    assert sorted(common) == actual['releasing_start_indices'] == [1, 4, 7]
    assert all(x['source_sign_counts'] == {'01': 1} for c in ret['distinct_releasing_originals_per_cut']
               for x in c['bins'])
    # The physical source computations above use the original names. A
    # non-common singleton leaves at least one of these sufficient subsets intact.
    signed = [source_chain(sel['base'], sel['births'], w, sel['support'], t)
              for w, t in zip(sel['anchors'], sel['licensed_signs'], strict=True)]
    law_count = sum(len(signed[0][k]) for k in ('deductions', 'conditional_deductions', 'birth_397')) + 1
    assert law_count == sufficient[0]['law_count'] == 14
    return {'selection_seal': SOURCE_SEAL, 'core_seal': CONTROL_SEAL, 'support': sel['support'],
            'sufficient_source_subsets': sufficient, 'explicit_14_law_explanation': signed,
            'common_starting_indices': sorted(common), 'verified_positive_source_cuts': sorted(common),
            'verified_other_source_cuts_from_sufficient_subsets': 33 - len(common),
            'statement': 'Omitting one of the three common starting laws reopens physical 157 at its 397 source and releases the reference binding at 446. Every other singleton leaves one sufficient source subset intact on the two selected pin bins.'}


if __name__ == '__main__':
    result = run()
    path = OUT / 'source_and_use.json'
    data = json.dumps(result, indent=2) + '\n'
    if path.exists() and path.read_text() != data:
        raise ValueError(f'Replay disagrees with {path}')
    path.write_text(data)
    print(result['statement'])
