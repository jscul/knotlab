"""Recount final-stage projections and single-law deletions from recorded orders."""

import argparse
from collections import Counter, defaultdict
from itertools import combinations, product
import json
from pathlib import Path
from time import perf_counter

from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
OUT = HERE.parent / 'out'
HEADLINE = 'min_lean_layered_40_3_keep_0.json'
SAMPLES = ('min_third3_joint_1_4.json', 'min_lean_layered_40_3_keep_2.json')
SEVEN = ('000', '002', '012', '111', '211', '212', '222')
WORDS = tuple(product((0, 1), repeat=3))
NAE_WORDS = [''.join(map(str, w)) for w in WORDS if len(set(w)) == 2]
ALL_WORDS = [''.join(map(str, w)) for w in WORDS]


def substituted_triples(height, first=1):
    for word in product(SEVEN, repeat=height):
        yield tuple(
            first + block * (3 ** height) + int(''.join(row[block] for row in word), 3)
            for block in range(3)
        )


RAW = tuple(substituted_triples(3))
LEVELS = (tuple(range(1, 82)), tuple(range(82, 109)), tuple(range(109, 118)), (118, 119, 120))
CROSSINGS = {i: tuple(substituted_triples(3 - i, LEVELS[i][0])) for i in (1, 2)}
TOP = LEVELS[3]


def literals(variables, word):
    return [v if bit else -v for v, bit in zip(variables, word, strict=True)]


def nae(triple):
    return [list(triple), [-v for v in triple]]


def majority_clauses(levels):
    """Exclude precisely the truth-table rows giving an incorrect majority."""
    for lower, upper in zip(levels, levels[1:]):
        for i, output in enumerate(upper):
            inputs = lower[3 * i:3 * i + 3]
            for word in WORDS:
                yield [-lit for lit in literals((*inputs, output), (*word, sum(word) < 2))]


def projection(solver, variables, active=()):
    return [
        ''.join(map(str, word))
        for word in product((0, 1), repeat=len(variables))
        if solver.solve(assumptions=[*active, *literals(variables, word)])
    ]


def forces_nae(solver, triple, active=()):
    # All the imposed laws and majority definitions respect global complementation.
    return not solver.solve(assumptions=[*active, *literals(triple, (0, 0, 0))])


def readers_covered(crossings, layer):
    return {v for i in crossings for v in CROSSINGS[layer][i]}


def held_distinctions(indices):
    return {v for i in indices for v in RAW[i]}


def pairs_at(triple):
    return set(combinations(triple, 2))


def pair_failures(order):
    held_pairs = set()
    held = set()
    failures = []
    for position, law in enumerate(order, 1):
        triple = RAW[law]
        pairs = pairs_at(triple)
        if position > 1 and (not held_pairs.intersection(pairs) or len(set(triple) - held) > 1):
            failures.append(position)
        held_pairs.update(pairs)
        held.update(triple)
    return failures


def pair_neighbors(indices):
    by_pair = defaultdict(set)
    for law in indices:
        for pair in pairs_at(RAW[law]):
            by_pair[pair].add(law)
    return {
        law: set().union(*(by_pair[pair] for pair in pairs_at(RAW[law]))) - {law}
        for law in indices
    }


def component_sizes(indices, neighbors):
    remaining = set(indices)
    sizes = []
    while remaining:
        pending = [remaining.pop()]
        size = 0
        while pending:
            done = pending.pop()
            size += 1
            newly_reached = neighbors[done] & remaining
            remaining.difference_update(newly_reached)
            pending.extend(newly_reached)
        sizes.append(size)
    return sorted(sizes)


def upper_projections(bound, count_second_words):
    reports = {}
    for lower in (1, 2):
        clauses = list(majority_clauses(LEVELS[lower:]))
        for i in bound[lower]:
            clauses.extend(nae(CROSSINGS[lower][i]))
        with Solver(name='m22', bootstrap_with=clauses) as solver:
            reports[f'top_words_from_layer_{lower}_alone'] = projection(solver, TOP)
            if lower == 1:
                reports['second_crossings_from_first_alone'] = [
                    i for i, triple in enumerate(CROSSINGS[2]) if forces_nae(solver, triple)
                ]
            if count_second_words:
                reports[f'layer_2_words_from_layer_{lower}_alone'] = len(projection(solver, LEVELS[2]))
    return reports


def deletion_reasons(gone, stay, solver, active, bound, top_bound, neighbors):
    losses = {
        layer: [i for i in bound[layer] if not forces_nae(solver, CROSSINGS[layer][i], active)]
        for layer in (1, 2)
    }
    remaining_readings = set().union(*(
        readers_covered(set(bound[layer]) - set(losses[layer]), layer) for layer in (1, 2)
    ))
    originally_covered = set().union(*(readers_covered(bound[layer], layer) for layer in (1, 2)))
    held = held_distinctions(stay)
    return {
        'top_lost': top_bound and not forces_nae(solver, TOP, active),
        'first_crossings_lost': losses[1],
        'second_crossings_lost': losses[2],
        'middle_readings_uncovered': len(LEVELS[1]) + len(LEVELS[2]) - len(remaining_readings),
        'middle_readings_newly_uncovered': sorted(originally_covered - remaining_readings),
        'omitted_laws_still_forced': [
            law for law in sorted(gone) if set(RAW[law]) <= held and forces_nae(solver, RAW[law], active)
        ],
        'remaining_component_sizes': component_sizes(stay, neighbors),
        'raw_distinctions_unheld': sorted(set(LEVELS[0]) - held),
    }


def deletion_counts(deletions):
    lost_top = {i for i, row in deletions.items() if row['top_lost']}
    lost_first = {i for i, row in deletions.items() if row['first_crossings_lost']}
    lost_second = {i for i, row in deletions.items() if row['second_crossings_lost']}
    top_spare = set(deletions) - lost_top
    idle = top_spare - lost_first - lost_second
    spare_reasons = Counter()
    idle_reasons = Counter()
    for i in top_spare:
        row = deletions[i]
        tags = []
        if row['omitted_laws_still_forced']:
            tags.append('law_forced')
        if row['remaining_component_sizes'][1:]:
            tags.append('disconnected')
        if row['raw_distinctions_unheld']:
            tags.append('raw_distinction_unheld')
        if row['middle_readings_newly_uncovered']:
            tags.append('middle_reading_uncovered')
        reasons = ' + '.join(tags) or 'none'
        spare_reasons[reasons] += 1
        if i in idle:
            idle_reasons[reasons] += 1
    return {
        'needed_at_top': len(lost_top),
        'needed_for_first_crossing': len(lost_first),
        'needed_for_second_crossing': len(lost_second),
        'needed_for_any_crossing': len(lost_first | lost_second),
        'needed_at_top_but_not_any_crossing': len(lost_top - lost_first - lost_second),
        'needed_for_neither_top_nor_crossing': len(idle),
        'needed_for_neither_indices': sorted(idle),
        'needed_for_neither_by_reason': dict(sorted(idle_reasons.items())),
        'spare_at_top_by_reason': dict(sorted(spare_reasons.items())),
        'first_crossing_without_top_or_second': len(lost_first - lost_second - lost_top),
        'second_crossing_without_top': len(lost_second - lost_top),
    }


def unnamed_crossing_audit(solver, active):
    out = {}
    for layer in (1, 2):
        width = len(LEVELS[layer]) // 3
        blocks = [LEVELS[layer][i:i + width] for i in range(0, len(LEVELS[layer]), width)]
        named = set(CROSSINGS[layer])
        unnamed = [t for t in product(*blocks) if t not in named]
        out[layer] = {'checked': len(unnamed), 'bound': [t for t in unnamed if forces_nae(solver, t, active)]}
    return out


def audit_stage(indices, detail):
    controls = detail == 'headline'
    clauses = list(majority_clauses(LEVELS))
    selectors = {law: max(TOP) + j for j, law in enumerate(indices, 1)}
    for law, selector in selectors.items():
        clauses.extend([[-selector, *clause] for clause in nae(RAW[law])])
    active = list(selectors.values())
    neighbors = pair_neighbors(indices)

    def assumptions_without(gone):
        return [(-s if i in gone else s) for i, s in selectors.items()]

    with Solver(name='m22', bootstrap_with=clauses) as solver:
        top_words = projection(solver, TOP, active)
        crossing_words = {
            layer: [projection(solver, t, active) for t in CROSSINGS[layer]] for layer in (1, 2)
        }
        bound = {
            layer: [i for i, words in enumerate(crossing_words[layer]) if '000' not in words and '111' not in words]
            for layer in (1, 2)
        }
        report = {
            'laws': len(indices),
            'distinctions_held': len(held_distinctions(indices)),
            'top_words': top_words,
            'bound_crossings': {layer: len(ids) for layer, ids in bound.items()},
            'bound_crossing_numbers': bound,
            'exact_nae_crossings': {
                layer: sum(words == NAE_WORDS for words in crossing_words[layer]) for layer in (1, 2)
            },
            'readings_covered': {layer: len(readers_covered(bound[layer], layer)) for layer in (1, 2)},
            'component_sizes': component_sizes(indices, neighbors),
        }
        report.update(upper_projections(bound, controls))
        chained = (
            report['second_crossings_from_first_alone'] == bound[2]
            and top_words == NAE_WORDS
            and report['top_words_from_layer_2_alone'] == NAE_WORDS
        )
        report['layer_by_layer_binding'] = chained

        top_bound = top_words == NAE_WORDS
        deletions = {
            i: deletion_reasons({i}, set(indices) - {i}, solver, assumptions_without({i}), bound, top_bound, neighbors)
            for i in indices
        }
        report['single_deletions'] = deletion_counts(deletions)
        if detail != 'summary':
            report['per_law'] = deletions

        top_from_above_crossings = report['top_words_from_layer_2_alone'] == NAE_WORDS
        top_necessary = report['single_deletions']['needed_at_top'] == len(indices)
        crossing_necessary = report['single_deletions']['needed_for_any_crossing'] == len(indices)
        coverage = tuple(report['readings_covered'].values()) == (27, 9)
        report['joint_A339'] = top_words == NAE_WORDS and coverage and top_necessary
        report['layered_A339'] = chained and crossing_necessary
        report['strict_A339'] = chained and top_necessary
        report['layered_even_with_only_top_step_required'] = top_from_above_crossings and crossing_necessary
        report['strict_even_with_only_top_step_required'] = top_from_above_crossings and top_necessary

        if controls:
            report['layer_2_words_in_actual_stage'] = len(projection(solver, LEVELS[2], active))
            report['unnamed_cross_group_triples'] = unnamed_crossing_audit(solver, active)
            idle = report['single_deletions']['needed_for_neither_indices']
            report['groups_of_idle_laws'] = [
                {'removed': group, **deletion_reasons(set(group), set(indices) - set(group), solver,
                                                      assumptions_without(set(group)), bound, top_bound, neighbors)}
                for size in range(2, len(idle) + 1)
                for group in combinations(idle, size)
            ]
    return report


def recorded_orders():
    for path in sorted(OUT.glob('*.json')):
        if not path.name.startswith(('forward_', 'lean_', 'min_', 'third3_')):
            continue
        item = json.loads(path.read_text())
        if path.name in {'lean_35.json', 'lean_40.json'}:
            for pool in item:
                for run in pool['removal runs']:
                    if run.get('order'):
                        yield f"{path.name}:{pool['pool']}:{run['mode']}:{run['seed']}", run
        elif isinstance(item, dict):
            if item.get('order'):
                yield path.name, item
            for run in item.get('runs', ()):
                if isinstance(run, dict) and run.get('order'):
                    yield f"{path.name}:{run['seed']}", run


def select_orders(selection):
    orders = dict(recorded_orders())
    verification = {json.loads(p.read_text())['file'].split('/')[-1]: p for p in OUT.glob('verify3_*.json')}
    sample = [*SAMPLES, 'lean_layered_40.json:3', 'lean_35.json:upper:joint:0']
    requested = [HEADLINE, *sorted(set(verification) - {HEADLINE}), *sample]
    if selection == 'headline':
        names = [HEADLINE]
    elif selection == 'requested':
        names = requested[1:]
    elif selection == 'remaining':
        names = sorted(set(orders) - set(requested))
    else:
        names = requested + sorted(set(orders) - set(requested))
    return [
        (name, orders[name], verification.get(name),
         'headline' if name == HEADLINE else 'full' if name in requested else 'summary')
        for name in names
    ]


def compare_registered_result(result, path):
    ref = json.loads(path.read_text())
    actual = {
        'laws': result['laws'],
        'distinctions held': result['distinctions_held'],
        'illegal steps': len(result['illegal_birth_positions']),
        'top words': result['top_words'],
        'crossing triples bound, by layer': {
            str(layer): f'{result["bound_crossings"][layer]} of {len(triples)}'
            for layer, triples in CROSSINGS.items()
        },
        'readings in a bound crossing triple': f'{sum(result["readings_covered"].values())} of 36',
        'laws needed at the top': result['single_deletions']['needed_at_top'],
    }
    return {key: {'recount': value, 'registered_result': ref[key]} for key, value in actual.items() if value != ref[key]}


def compare_source_result(result, ref):
    sizes = ['laws after', 'laws kept', 'laws', 'kept']
    actual = {
        'distinctions held': result['distinctions_held'],
        'illegal steps': len(result['illegal_birth_positions']),
        'laws needed at the top': result['single_deletions']['needed_at_top'],
        'top bound': result['top_words'] == NAE_WORDS,
        'layer 1 crossings bound': f'{result["bound_crossings"][1]} of 49',
        'layer 2 crossings bound': f'{result["bound_crossings"][2]} of 7',
    }
    actual.update({key: result['laws'] for key in sizes if isinstance(ref.get(key), int)})
    idle_key = 'laws needed for no kept crossing nor the top'
    if idle_key in ref:
        actual[idle_key] = result['single_deletions']['needed_for_neither_top_nor_crossing']
    return {
        key: {'recount': value, 'source_result': ref[key]}
        for key, value in actual.items() if key in ref and value != ref[key]
    }


def compare_deletion_result(result, spare_rows, idle_rows):
    differences = {}
    source = result['source']
    counts = result['single_deletions']
    tags = {
        'a middle reading leaves every bound crossing': 'middle_reading_uncovered',
        'rest comes apart': 'disconnected',
        'forced by the rest': 'law_forced',
        'sole holder of a distinction': 'raw_distinction_unheld',
        'none': 'none',
    }
    def normalize(reasons, translate):
        return {frozenset(translate.get(reason, reason) for reason in label.split(' + ')): n
                for label, n in reasons.items()}

    if source in spare_rows:
        spare = spare_rows[source]
        actual = counts['spare_at_top_by_reason']
        if sum(actual.values()) != spare['spare at the top'] or normalize(actual, {}) != normalize(spare['why it stays'], tags):
            differences['why_spare'] = {'recount': actual, 'source': spare}
    if source in idle_rows:
        idle = idle_rows[source]
        word_indices = [sum(place * (7 ** (2 - i)) for i, place in enumerate(w)) for w in idle['their words']]
        actual = counts['needed_for_neither_by_reason']
        if (sorted(word_indices) != counts['needed_for_neither_indices']
                or normalize(actual, {}) != normalize(idle['why it stays'], tags)):
            differences['why_keep'] = {
                'recount': actual, 'indices': counts['needed_for_neither_indices'], 'source': idle,
            }
    return differences


def deletion_records(file):
    records = (json.loads(line) for line in (OUT / file).read_text().splitlines() if line.strip())
    return {Path(row['file']).name: row for row in records}


def controls():
    # Cross-check the upper-layer calculation by an exhaustive nine-reading truth table.
    def group_majorities(word):
        return tuple(sum(word[i:i + 3]) >= 2 for i in range(0, len(word), 3))

    brute = {}
    cases = [('no_laws', ()), ('three_disjoint_crossings', (0, 3, 6)), ('all_seven', range(7))]
    cases += [(f'without_crossing_{i}', sorted(set(range(7)) - {i})) for i in range(7)]
    for label, selected in cases:
        triples = [CROSSINGS[2][i] for i in selected]
        accepted = [
            word for word in product((0, 1), repeat=9)
            if all(len({word[v - LEVELS[2][0]] for v in triple}) > 1 for triple in triples)
        ]
        words = sorted({''.join(str(int(b)) for b in group_majorities(word)) for word in accepted})
        solver_words = upper_projections({1: (), 2: selected}, False)['top_words_from_layer_2_alone']
        assert words == solver_words
        brute[label] = {'input_words': len(accepted), 'top_words': words}
    assert brute['no_laws']['top_words'] == ALL_WORDS
    assert brute['three_disjoint_crossings']['top_words'] == ALL_WORDS
    assert brute['all_seven']['top_words'] == NAE_WORDS
    assert all(brute[f'without_crossing_{i}']['top_words'] == ALL_WORDS for i in range(7))
    return brute


def template_controls():
    """A fixed raw subset has no more forced triples than its full pool."""
    clauses = [*majority_clauses(LEVELS), *(c for triple in RAW for c in nae(triple))]
    layers = {}
    with Solver(name='m22', bootstrap_with=clauses) as solver:
        for layer in (1, 2):
            targets = list(combinations(LEVELS[layer], 3))
            bound = {t for t in targets if forces_nae(solver, t)}
            named = set(CROSSINGS[layer])
            layers[layer] = {
                'all_reading_triples_checked': len(targets),
                'designated_triples_bound': len(bound & named),
                'other_triples_bound': sorted(bound - named),
            }
        return {'laws': len(RAW), 'top_words': projection(solver, TOP), 'middle_layers': layers}


def summarize(reports):
    metrics = {
        'top_takes_exact_six_words': lambda r: r['top_words'] == NAE_WORDS,
        'all_readings_covered_and_top_bound': lambda r: r['top_words'] == NAE_WORDS and sum(r['readings_covered'].values()) == 36,
        'all_56_crossings_bound': lambda r: sum(r['bound_crossings'].values()) == 56,
        'layer_by_layer_binding': lambda r: r['layer_by_layer_binding'],
        'joint_A339': lambda r: r['joint_A339'],
        'layered_A339': lambda r: r['layered_A339'],
        'strict_A339': lambda r: r['strict_A339'],
    }
    return {
        name: {
            'orders': sum(predicate(r) for r in reports),
            'distinct_sets_of_laws': sum('same_laws_as' not in r and predicate(r) for r in reports),
        }
        for name, predicate in metrics.items()
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('selection', choices=('headline', 'requested', 'remaining', 'all'))
    parser.add_argument('--write', type=Path)
    args = parser.parse_args()
    started = perf_counter()
    orders = select_orders(args.selection)
    audited = {}
    reports = []
    brute = controls()
    spare_rows = deletion_records('why_spare.jsonl')
    idle_rows = deletion_records('why_keep.jsonl')
    for name, row, verified, detail in orders:
        order = row['order']
        assert all(isinstance(i, int) and 0 <= i < len(RAW) for i in order)
        assert len(set(order)) == len(order)
        if isinstance(row.get('kept'), list):
            assert set(row['kept']) == set(order)
        laws = tuple(sorted(order))
        if laws not in audited:
            case_started = perf_counter()
            audited[laws] = (name, audit_stage(laws, detail))
            secs = perf_counter() - case_started
            print(f'{name}: {len(laws)} laws, {secs:.3f} seconds', flush=True)
        first_name, audit = audited[laws]
        result = {'source': name, **audit, 'illegal_birth_positions': pair_failures(order)}
        result['source_discrepancies'] = compare_source_result(result, row)
        result['deletion_record_discrepancies'] = compare_deletion_result(result, spare_rows, idle_rows)
        if verified:
            result['verify3_discrepancies'] = compare_registered_result(result, verified)
        if first_name != name:
            result['same_laws_as'] = first_name
            result.pop('per_law', None)
        reports.append(result)
    bundle = {
        'encoding': 'T7 rows give substitution distinctions by base-three words. All wrong majority rows are excluded. '
                    'Both equality words are excluded by each law. Global complementation permits testing only 000 '
                    'after deletions. All eight words were tested for each actual designated triple.',
        'numbering': 'Law and crossing numbers start at zero. Raw distinction identifiers and birth positions start at one.',
        'selection': args.selection,
        'orders': len(reports),
        'distinct_orders': len({tuple(row['order']) for _, row, _, _ in orders}),
        'distinct_sets_of_laws': len(audited),
        'upper_layer_truth_table_controls': brute,
        'full_343_law_template_control': template_controls(),
        'summary': summarize(reports),
        'results': reports,
        'seconds': round(perf_counter() - started, 3),
    }
    if args.write:
        args.write.write_text(json.dumps(bundle, indent=2) + '\n')
    print(f'{bundle["orders"]} orders, {bundle["distinct_sets_of_laws"]} sets, {bundle["seconds"]:.3f} seconds')


if __name__ == '__main__':
    main()
