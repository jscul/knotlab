"""Check the seven-knot chance by deduplicating normalized birth histories."""

import argparse
import json
from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import combinations, islice, permutations, product
from pathlib import Path

from weighting_replay import GROUPS, TRIPLE_NUMBERS, VIOLATIONS, equal_majority_mask, faithful, fraction_record, minimal_cover


FOUNDER = (0, 3, 6)
TAIL_SWAPS = tuple(tuple(slot for left, right in zip(FOUNDER, tails) for slot in (left, *right))
                   for tails in product(*(tuple(permutations(group[1:])) for group in GROUPS)))


def strict_stage_representatives():
    tails = tuple(knot for knot in product(*GROUPS) if knot != FOUNDER)
    equal = equal_majority_mask(GROUPS)
    for tail in combinations(tails, 6):
        stage = (FOUNDER, *tail)
        if len({slot for knot in stage for slot in knot}) < 9:
            continue
        if not minimal_cover(tuple(VIOLATIONS[knot] for knot in stage), equal) or not faithful(stage, 9):
            continue
        # A name swap inside a group fixing its founder distinction cannot
        # change the set of normalized histories for a final stage.
        if any(tuple(sorted(tuple(rename[slot] for slot in knot) for knot in stage)) < stage
               for rename in TAIL_SWAPS):
            continue
        yield tail


def normalized_histories(remaining, names, before, code, features):
    if not remaining:
        yield code, features
        return
    for index, knot in enumerate(remaining):
        fresh = tuple(slot for slot in knot if slot not in names)
        if len(fresh) == 3:
            continue
        tail = remaining[:index] + remaining[index + 1:]
        next_features = (*features, (before, len(fresh)))
        for fresh_order in permutations(fresh):
            renamed = names | {slot: before + offset for offset, slot in enumerate(fresh_order)}
            next_knot = tuple(sorted(renamed[slot] for slot in knot))
            next_code = (code << 7) | TRIPLE_NUMBERS[next_knot]
            yield from normalized_histories(tail, renamed, before + len(fresh), next_code, next_features)


@cache
def next_proposal_coefficient(size, fresh_count):
    # Enumerate raw anchor and completion choices for one specified knot.
    # A fresh choice is represented by None and receives the next free name.
    knot = tuple(range(3 - fresh_count)) + tuple(range(size, size + fresh_count))
    hits = 0
    for anchor, second, third in product(range(size), (None, *range(size)), (None, *range(size))):
        first_completion = size if second is None else second
        second_completion = size + (second is None) if third is None else third
        if tuple(sorted((anchor, first_completion, second_completion))) == knot:
            hits += 1
    return Fraction(hits, size ** (3 - fresh_count))


def recount(stage_limit):
    histories = set()
    profiles = Counter()
    counts = Counter()
    for tail in islice(strict_stage_representatives(), stage_limit):
        counts['strict stages up to within-group renaming checked'] += 1
        for code, features in normalized_histories(tail, dict(zip(FOUNDER, range(3))), 3, 0, ()):
            counts['histories before deduplication'] += 1
            if code in histories:
                continue
            histories.add(code)
            assert sum(fresh for _, fresh in features) == 6
            profiles[features] += 1
    coefficient = Fraction(0)
    for features, count in profiles.items():
        weight = Fraction(count)
        for size, fresh in features:
            weight *= next_proposal_coefficient(size, fresh)
        coefficient += weight
    counts['unique normalized histories'] = len(histories)
    counts['distinct proposal profiles'] = len(profiles)
    reference = json.loads((Path(__file__).parent / 'weighting_exact.json').read_text())
    if stage_limit is None:
        assert len(histories) == int(reference['W_one']['6']['normalized successful ordered histories'])
        assert coefficient == Fraction(reference['W_one']['6']['probability coefficient of b^(2K-6) (1-b)^6'])
    pair_coefficient = Fraction(reference['W_pair']['chance given six fresh proposals']['fraction'])
    biases = (Fraction(3, 10), Fraction(3, 5))
    chances_one = [coefficient * (b * (1 - b)) ** 6 for b in biases]
    chances_pair = [pair_coefficient * (1 - b) ** 6 for b in biases]
    return {
        'stage limit': stage_limit,
        'counts': counts,
        'probability coefficient of b^6 (1-b)^6': str(coefficient),
        'biases': [str(b) for b in biases],
        'W_one chances': [fraction_record(value) for value in chances_one],
        'W_pair chances': [fraction_record(value) for value in chances_pair],
        'W_one high-bias to low-bias ratio 2^6 (4/7)^6': fraction_record(Fraction(8, 7) ** 6),
        'W_pair high-bias to low-bias ratio (4/7)^6': fraction_record(Fraction(4, 7) ** 6),
        'W_one chance greater than W_pair chance': [one > pair for one, pair in zip(chances_one, chances_pair)],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage-limit', type=int)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    result = json.dumps(recount(args.stage_limit), indent=2) + '\n'
    if args.output:
        args.output.write_text(result)
    else:
        print(result, end='')


if __name__ == '__main__':
    main()
