"""Project the returning originals for the already selected reading and its positive single deletions."""

from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import subprocess
import sys

from pysat.solvers import Cadical195, Minisat22


FAMILY = Path(__file__).resolve().parent
ROOT = FAMILY.parents[2]
OUT = ROOT / 'artifacts' / FAMILY.parent.name / FAMILY.name
SOURCE_SEAL = '35e75447b13ed485d5cc97757984accf8a0456bd'
PREVIOUS_SEAL = '22e55d0150f347ca06f7a7d7a5a1461477e73ae0'
PREVIOUS = ROOT / 'artifacts/LOWER-446-20261204-001/LOWER-446-20261204-001-E001_starting_knots'
ORIGINAL_COUNT = 27
ORIGINAL_MASK = (1 << ORIGINAL_COUNT) - 1


def sealed_json(path, revision):
    raw = subprocess.check_output(['git', 'show', f'{revision}:{path.relative_to(ROOT)}'], cwd=ROOT)
    return json.loads(raw), sha256(raw).hexdigest()


def literal(i, bit):
    return i + 1 if bit else -i - 1


def original_pins(names, word):
    return [literal(i, (word >> i) & 1) for i in names]


def difference(a, b):
    return [i for i in range(ORIGINAL_COUNT) if (a ^ b) >> i & 1]


def clauses(stage):
    return [[literal(v, sign) for v in triple] for triple in stage for sign in (0, 1)]


def projected_originals(stage, fixed, backend):
    width = 1 + max(max(knot) for knot in stage)
    found = {}
    with backend(bootstrap_with=clauses(stage)) as solver:
        while solver.solve(assumptions=fixed):
            raw = sum(1 << (v - 1) for v in solver.get_model() if 0 < v <= width)
            word = raw & ORIGINAL_MASK
            assert word not in found
            assert all(len({(raw >> v) & 1 for v in knot}) == 2 for knot in stage)
            assert all((raw >> (abs(v) - 1)) & 1 == (v > 0) for v in fixed)
            found[word] = raw
            solver.add_clause([-v for v in original_pins(range(ORIGINAL_COUNT), word)])
    return found


def compare_returning_words(cases, births):
    """Check literal original differences and whether a common grown assignment realizes the releases."""
    comparisons = []
    for first, second in combinations(cases, 2):
        for a, b in zip(first['bins'], second['bins'], strict=True):
            assert a['count'] == b['count'] == 1
            words = [int(row['originals'][0]['original'], 16) for row in (a, b)]
            t = a['reference_157']
            fixed_ports = [literal(75, t), literal(156, t), literal(157, 1 - t)]
            reduced = []
            for w in words:
                for law in births:
                    for sign in (0, 1):
                        if any(v < ORIGINAL_COUNT and ((w >> v) & 1) == sign for v in law):
                            continue
                        reduced.append([literal(v, sign) for v in law if v >= ORIGINAL_COUNT])
            with Minisat22(bootstrap_with=reduced) as sat:
                shared = sat.solve(assumptions=fixed_ports)
            comparisons.append({'starting_indices': [first['start_index'], second['start_index']],
                                'anchor': a['anchor'], 'coordinates_that_differ': difference(*words),
                                'all_grown_values_can_be_identical': shared})
    return comparisons


def run(rank):
    folder = OUT / 'actual' / f'rank-{rank:04}'
    selected, selection_hash = sealed_json(folder / 'selection.json', SOURCE_SEAL)
    panel, panel_hash = sealed_json(folder / 'deletions.json', SOURCE_SEAL)
    roster, _ = sealed_json(PREVIOUS / 'actual/source_roster.json', PREVIOUS_SEAL)
    earlier = {r['rank']: r['pins'] for r in roster['ranked_minima'] if r['rank'] in (1, 2)}
    assert rank == selected['rank'] == panel['rank'] == 3 and set(earlier) == {1, 2}
    base, births = selected['base'], selected['births']
    cases = []
    for cut in panel['releasing_start_indices']:
        removed = base[cut]
        retained_base = base[:cut] + base[cut + 1:]
        current = retained_base + births
        source = retained_base + births[:397]
        rows = []
        for anchor, sign in zip(selected['anchors'], selected['licensed_signs'], strict=True):
            fixed = original_pins(selected['support'], anchor) + [literal(75, sign), literal(156, sign)]
            originals = projected_originals(current, fixed, Cadical195)
            assert originals and set(originals) == set(projected_originals(current, fixed, Minisat22))
            examples = []
            with Cadical195(bootstrap_with=clauses(source)) as at_source:
                for word in sorted(originals):
                    raw = originals[word]
                    deleted_values = [(word >> i) & 1 for i in removed]
                    assert len(set(deleted_values)) == 1 and (raw >> 157) & 1 == 1 - sign
                    assert all(any((word ^ anchor) >> i & 1 for i in coordinates)
                               for coordinates in earlier.values())
                    assert all(len({(word >> v) & 1 for v in knot}) == 2 for knot in retained_base)
                    full_pins = original_pins(range(ORIGINAL_COUNT), word)
                    source_signs = [v for v in (0, 1)
                                    if at_source.solve(assumptions=full_pins + [literal(157, v)])]
                    assert (1 - sign) in source_signs
                    examples.append({'original': f'0x{word:07x}', 'changed_from_anchor': difference(anchor, word),
                                     'omitted_knot_values': deleted_values, 'physical_157_at_397': source_signs,
                                     'full_raw_state_at_446': hex(raw)})
            fewest = min(len(row['changed_from_anchor']) for row in examples)
            closest = [row['original'] for row in examples if len(row['changed_from_anchor']) == fewest]
            rows.append({'anchor': f'0x{anchor:07x}', 'reference_157': sign, 'count': len(examples),
                         'minimum_original_changes_from_anchor': fewest, 'all_nearest_originals': closest,
                         'source_sign_counts': dict(Counter(''.join(map(str, r['physical_157_at_397']))
                                                           for r in examples)), 'originals': examples})
        low = {int(r['original'], 16) for r in rows[0]['originals']}
        high = {int(r['original'], 16) for r in rows[1]['originals']}
        assert {w ^ ORIGINAL_MASK for w in low} == high
        cases.append({'start_index': cut, 'omitted_starting_knot': removed, 'bins': rows})
    for bin_index in (0, 1):
        word_sets = [{r['original'] for r in case['bins'][bin_index]['originals']} for case in cases]
        assert sum(map(len, word_sets)) == len(set.union(*word_sets))
    return {'actual_seal': SOURCE_SEAL, 'rank': rank, 'support': selected['support'],
            'selection_sha256': selection_hash, 'panel_sha256': panel_hash,
            'earlier_rank_pins': earlier, 'distinct_releasing_originals_per_cut': cases,
            'paired_originals': compare_returning_words(cases, births)}


if __name__ == '__main__':
    result = run(3)
    path = OUT / 'returning_originals.json'
    output = json.dumps(result, indent=2) + '\n'
    if path.exists() and path.read_text() != output:
        sys.exit(f'Existing record differs: {path}')
    path.write_text(output)
    for cut in result['distinct_releasing_originals_per_cut']:
        low = cut['bins'][0]
        print(cut['omitted_starting_knot'], low['count'], low['minimum_original_changes_from_anchor'],
              low['all_nearest_originals'], low['source_sign_counts'])
