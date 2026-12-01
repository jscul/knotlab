"""Recount the room for larger covers on the unique four-triple binding."""
import argparse
import itertools
import json
import time
from collections import Counter
from pathlib import Path


HERE = Path(__file__).resolve().parent
TRIPLES = ((0, 2, 4), (0, 3, 5), (1, 2, 5), (1, 3, 4))
# Local slot numbers on the three blocks of the five-law minimal cover.
FIVE = ((1, 1, 1), (2, 2, 2), (0, 1, 2), (0, 2, 1), (0, 0, 0))


def four_law_options(triple):
    choices = list(itertools.combinations(range(3), 2))
    for pairs in itertools.product(choices, repeat=3):
        for parity in range(2):
            laws = []
            for bits in itertools.product(range(2), repeat=3):
                if sum(bits) % 2 == parity:
                    laws.append(tuple(3 * b + pair[i] for b, pair, i in zip(triple, pairs, bits)))
            yield laws


def image_of_five():
    perms = list(itertools.permutations(range(3)))
    images = set()
    for places in perms:
        for substitutions in itertools.product(perms, repeat=3):
            images.add(tuple(sorted(tuple(p[law[i]] for p, i in zip(substitutions, places))
                                    for law in FIVE)))
    return len(images)


def residue(laws):
    """Removing an eligible last law can only lower the other holder counts."""
    left = list(laws)
    h = Counter(x for law in left for x in law)
    while left:
        for i, law in enumerate(left):
            if sum(h[x] > 2 for x in law) <= 1:
                h.subtract(law)
                left.pop(i)
                break
        else:
            return left
    return []


def recount(limit):
    fixed = [tuple(3 * b + v for b, v in zip(TRIPLES[0], law)) for law in FIVE]
    opts = [list(four_law_options(t)) for t in TRIPLES[1:]]
    counts, sizes = Counter(), Counter()
    example = None
    for a, b, c in itertools.product(opts[0][::-1][:limit], opts[1], opts[2]):
        counts['tested'] += 1
        laws = fixed + a + b + c
        h = Counter(x for law in laws for x in law)
        if sum(max(0, n - 2) for n in h.values()) > len(laws) - 2:
            continue
        counts['pass_global_take_bound'] += 1
        core = residue(laws)
        if not core:
            counts['pass_removing_a_last_law'] += 1
        else:
            degrees = Counter(x for law in core for x in law)
            assert all(sum(degrees[x] >= 3 for x in law) >= 2 for law in core)
            sizes[len(core)] += 1
            if example is None:
                example = {'laws': laws, 'subset_with_no_possible_last_law': core}
    local_images = image_of_five()
    assert local_images == 324
    return {
        'fixed_five_law_cover_in_local_slots': FIVE,
        'five_law_labelled_images_under_relabelling': local_images,
        'choices_for_each_other_cover': [len(row) for row in opts],
        'first_four_law_options_in_prefix': min(limit, len(opts[0])),
        'fixed_five_law_case_counts': {k: counts[k] for k in
                                      ('tested', 'pass_global_take_bound', 'pass_removing_a_last_law')},
        'labelled_multiplier_for_four_possible_positions_and_all_five_law_covers': 4 * local_images,
        'remaining_subset_sizes': dict(sorted(sizes.items())),
        'first_obstruction': example,
    }


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--first', type=int, default=54)
    ap.add_argument('--write', action='store_true')
    args = ap.parse_args()
    start = time.monotonic()
    result = recount(args.first)
    result['seconds'] = round(time.monotonic() - start, 4)
    print(json.dumps(result, indent=2))
    if args.write:
        assert args.first == 54
        (HERE / 'four_triple_bound.json').write_text(json.dumps(result, indent=2) + '\n')
