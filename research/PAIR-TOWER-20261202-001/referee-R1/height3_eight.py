"""Find all eight-law sets using two distinctions in each of three groups.

Each of their eight laws follows from four of the others. Recount by pairs
of disjoint laws, then independently by the three positions of a law word.
"""

import argparse
from collections import Counter, defaultdict
from itertools import combinations, islice, permutations, product
import json
from time import perf_counter

from height3_check import BASE, HERE, STUDY, stage


def by_disjoint_laws(laws, pilot):
    index = {t: i for i, t in enumerate(laws)}
    sets = set()
    checked = 0
    pairs = combinations(laws, 2)
    for first, second in islice(pairs, 2000) if pilot else pairs:
        checked += 1
        if any(a == b for a, b in zip(first, second)):
            continue
        triples = tuple(product(*zip(first, second)))
        if all(t in index for t in triples):
            sets.add(tuple(sorted(index[t] for t in triples)))
    return sets, checked


def by_law_words():
    choices = defaultdict(list)
    for a, b in combinations(range(7), 2):
        changed = [g for g in range(3) if BASE[a][g] != BASE[b][g]]
        if len(changed) == 1:
            choices[changed[0]].append((a, b))
    available = [{g for g, pairs in choices.items() if any(i in pair for pair in pairs)}
                 for i in range(7)]
    generated = set()
    for position_groups in permutations(range(3)):
        for pairs in product(*(choices[g] for g in position_groups)):
            ids = [49 * a + 7 * b + c for a, b, c in product(*pairs)]
            generated.add(tuple(sorted(ids)))
    reasons = Counter()
    for i, word in enumerate(product(range(7), repeat=3)):
        slots = [available[letter] for letter in word]
        if len(set.union(*slots)) < 3:
            category = 'some_group_has_no_varying_position'
        elif any(all(g in slots[j] for j, g in enumerate(perm)) for perm in permutations(range(3))):
            category = 'different_position_available_for_each_group'
        else:
            category = 'all_groups_available_but_two_only_at_one_position'
        reasons[category] += 1
        assert any(i in family for family in generated) == (category == 'different_position_available_for_each_group')
    return generated, choices, reasons


def local_proof(laws, family):
    members = [laws[i] for i in family]
    group_members = [sorted({t[g] for t in members}) for g in range(3)]
    assert all(len(pair) == 2 for pair in group_members)
    assert set(members) == set(product(*group_members))
    for missing in members:
        opposite = tuple(next(v for v in group if v != m) for group, m in zip(group_members, missing))
        premise = [t for t in members if sum(u != v for u, v in zip(t, missing)) in (1, 3)]
        assert len(premise) == 4
        names = (*missing, *opposite)
        equal_extensions = 0
        for values in product((0, 1), repeat=6):
            state = dict(zip(names, values))
            if len({state[v] for v in missing}) != 1:
                continue
            if all(len({state[v] for v in t}) == 2 for t in premise):
                equal_extensions += 1
        assert equal_extensions == 0
    return group_members


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot', action='store_true')
    args = parser.parse_args()
    start = perf_counter()
    laws = stage(3)
    from_pairs, checked = by_disjoint_laws(laws, args.pilot)
    from_words, choices, categories = by_law_words()
    assert from_pairs <= from_words
    if not args.pilot:
        assert from_pairs == from_words
    reference = tuple(49 * a + 7 * b + c for a, b, c in product((3, 4), (1, 2), (0, 1)))
    assert reference in from_words
    sample = [reference] if args.pilot else sorted(from_words)
    for family in sample:
        local_proof(laws, family)
    occurrences = Counter(i for family in from_words for i in family)
    recorded = json.loads((STUDY / 'out/h3_closed_set.json').read_text())['implied laws']
    assert set(occurrences) == set(recorded)
    result = {'pilot': args.pilot, 'pairs_of_laws_checked': checked,
              'eight_law_sets_from_disjoint_laws': len(from_pairs),
              'two_base_laws_agreeing_in_other_groups': choices,
              'eight_law_sets_from_three_positions': len(from_words),
              'distinct_laws_in_their_union': len(occurrences),
              'sets_per_member_histogram': dict(sorted(Counter(occurrences.values()).items())),
              'three_position_counts': categories, 'local_deletions_truth_tabled': 8 * len(sample),
              'example_groups': local_proof(laws, reference), 'example_law_ids': reference,
              'membership_equals_recorded_247': True, 'eight_law_families': sorted(from_words),
              'seconds': round(perf_counter() - start, 6)}
    if not args.pilot:
        measured = json.loads((HERE / 'height3_eight_pilot.json').read_text())
        result['pilot_estimate_seconds'] = round(measured['seconds'] * max(
            checked / measured['pairs_of_laws_checked'],
            len(sample) * 8 / measured['local_deletions_truth_tabled']), 3)
    filename = 'height3_eight_pilot.json' if args.pilot else 'height3_eight.json'
    (HERE / filename).write_text(json.dumps(result, indent=2) + '\n')
    print({key: value for key, value in result.items() if key != 'eight_law_families'})


if __name__ == '__main__':
    main()
