"""Verify why each of the 33 observed deletions preserves the source reading at 397."""

import json
from pathlib import Path
import subprocess

from pysat.solvers import Cadical195, Minisat22

FAMILY = Path(__file__).resolve().parent
ROOT = FAMILY.parents[2]
OUT = ROOT / 'artifacts' / FAMILY.parent.name / FAMILY.name
PANEL_SEAL = '573f28344d936e953aa0e5f204d7110954b7aad1'


def sealed(path):
    raw = subprocess.check_output(['git', 'show', f'{PANEL_SEAL}:{path.relative_to(ROOT)}'], cwd=ROOT)
    return json.loads(raw)


def literal(name, bit):
    return name + 1 if bit else -name - 1


def signed_reading(laws, support, anchors):
    clauses = [[literal(n, bit) for n in k] for k in laws for bit in (0, 1)]
    reports = []
    for backend in (Minisat22, Cadical195):
        with backend(bootstrap_with=clauses) as solver:
            rows = []
            for anchor in anchors:
                pins = [literal(n, (anchor >> n) & 1) for n in support]
                allowed = []
                for value in (0, 1):
                    if solver.solve(assumptions=pins + [literal(157, value)]):
                        model = {abs(x) - 1: int(x > 0) for x in solver.get_model()}
                        assert all(len({model[n] for n in k}) == 2 for k in laws)
                        assert all(model[n] == ((anchor >> n) & 1) for n in support)
                        assert model[157] == value
                        allowed.append(value)
                rows.append(allowed)
        reports.append(rows)
    assert reports[0] == reports[1] == [[1], [0]]
    return reports[0]


def run():
    baseline = sealed(OUT / 'actual/selection.json')
    source = baseline['base'] + baseline['births'][:397]
    support, anchors = baseline['support'], baseline['anchors']
    explanations = []
    for order in ('descending', 'ascending'):
        core = sealed(OUT / 'control/cores' / f'core-397-{order}.json')
        indices = core['source_indices']
        laws = [source[i] for i in indices]
        mapping = dict(core['fresh_name_map'])
        # Undoing private renaming must give the literal old source rows.
        remap = {int(k): v for k, v in mapping.items()}
        assert [sorted(remap.get(n, n) for n in k) for k in laws] == core['private_laws']
        explanations.append({'order': order, 'source_indices': indices,
                             'original_starting_indices': [i for i in indices if i < 33],
                             'number_of_laws': len(laws),
                             'physical_157_per_bin': signed_reading(laws, support, anchors)})
    shared = sorted(set(explanations[0]['original_starting_indices'])
                    & set(explanations[1]['original_starting_indices']))
    assert shared == [26] and source[26] == [6, 16, 19]
    i = shared[0]
    remaining = source[:i] + source[i + 1:]
    exceptional = {'starting_index': i, 'law': source[i], 'source_birth': 397,
                   'other_original_knots': 32, 'all_grown_laws_through_source': 397,
                   'physical_157_per_bin': signed_reading(remaining, support, anchors)}
    return {'panel_seal': PANEL_SEAL, 'support': support, 'anchors': anchors,
            'sufficient_subsets_from_the_private_source_construction_read_on_original_names': explanations,
            'shared_starting_indices': shared, 'remaining_registered_single_omission_at_the_source': exceptional,
            'conclusion': 'For each single omission other than 26 a sufficient 397 source subset is intact. For 26 the direct signed source calculation also fixes 157. Thus each of the 33 actual singleton negatives at 446 was already forced at 397 on the selected bins.'}


if __name__ == '__main__':
    result = run()
    target = OUT / 'source_protection.json'
    data = json.dumps(result, indent=2) + '\n'
    if target.exists() and target.read_text() != data:
        raise ValueError(f'Replay disagrees with {target}')
    target.write_text(data)
    print(result['conclusion'])
