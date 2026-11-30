"""Exact tests of three-place majority readings under not-all-equal chain laws."""

import argparse
from collections import Counter
from itertools import combinations, product
import json
import math
from pathlib import Path
import resource
from time import perf_counter


def source(knots):
    return [tuple(range(2 * i, 2 * i + 3)) for i in range(knots)]


def supports_to_masks(supports):
    return [sum(1 << member for member in support) for support in supports]


def allowed(width, law_masks):
    return [word for word in range(1 << width)
            if all(0 < word & law < law for law in law_masks)]


def truth_masks(rows, supports, threshold=2):
    masks = supports_to_masks(supports)
    return [sum(1 << i for i, row in enumerate(rows)
                if (row & mask).bit_count() >= threshold) for mask in masks]


def word_counts(columns, universe):
    counts = {}
    for word in product((0, 1), repeat=len(columns)):
        fixes = universe
        for column, value in zip(columns, word):
            fixes &= column if value else ~column
        counts[''.join(map(str, word))] = fixes.bit_count()
    return counts


def determined(column, parts, universe):
    for word in product((0, 1), repeat=len(parts)):
        fixes = universe
        for part, value in zip(parts, word):
            fixes &= part if value else ~part
        if fixes & column and fixes & ~column:
            return False
    return True


def majority_image_counts(laws, width):
    law_masks = supports_to_masks(laws)
    rows = allowed(width, law_masks)
    universe = (1 << len(rows)) - 1
    raws = truth_masks(rows, [(i,) for i in range(width)], threshold=1)
    triples = list(combinations(range(width), 3))
    masks = supports_to_masks(triples)
    majorities = truth_masks(rows, triples)
    readable = {i for i, col in enumerate(majorities)
                if any(determined(col, [raws[m] for m in law], universe)
                       for law in laws)}
    counters = Counter()
    examples = {}
    for a, b, c in combinations(range(len(triples)), 3):
        disjoint = (masks[a] | masks[b] | masks[c]).bit_count() == 9
        counters['all triples of distinct readings'] += 1
        counters['disjoint triples of readings'] += disjoint
        p, q, r = majorities[a], majorities[b], majorities[c]
        if (p & q & r) or (universe & ~(p | q | r)):
            continue
        counters['both monochrome words missing'] += 1
        counts = word_counts((p, q, r), universe)
        if sum(v != 0 for v in counts.values()) != 6:
            continue
        counters['exact not-all-equal'] += 1
        counters['disjoint exact not-all-equal'] += disjoint
        if {a, b, c} & readable:
            counters['exact but some reading determined at one knot'] += 1
            continue
        counters['exact and each reading unread at any one knot'] += 1
        counters['disjoint exact and each reading unread at any one knot'] += disjoint
        if len(examples) < 5:
            examples[str(len(examples))] = {'carriers': [triples[i] for i in (a, b, c)],
                                            'words': counts}
    return {
        'source knot triples': laws, 'stage states': len(rows),
        'distinct majority readings on labelled triples': len(triples),
        'determined readings': [triples[i] for i in sorted(readable)],
        'counts': dict(counters), 'qualifying examples': examples,
    }


def classify_unsigned():
    counts = {}
    for runs in ((), (1,), (2,), (1, 1), (3,), (2, 1), (1, 1, 1), (4,)):
        start = 0
        laws = []
        for length in runs:
            laws.extend(tuple(v + start for v in law) for law in source(length))
            start += 2 * length + 1
        row = majority_image_counts(laws, 9)
        counts[','.join(map(str, runs)) or 'no knots'] = row
    return {'nine-place tests, keyed by consecutive runs of held knots': counts,
            'number of triples of distinct carrier triples on each complete chain':
                {n: math.comb(math.comb(2 * n + 1, 3), 3) for n in range(8, 12)}}


def main():
    parser = argparse.ArgumentParser()
    study = parser.add_mutually_exclusive_group(required=True)
    study.add_argument('--knots', type=int, choices=range(2, 6))
    study.add_argument('--classify-unsigned', action='store_true')
    parser.add_argument('--out', type=Path)
    args = parser.parse_args()
    start = perf_counter()
    result = (classify_unsigned() if args.classify_unsigned else
              majority_image_counts(source(args.knots), 2 * args.knots + 1))
    result['seconds'] = round(perf_counter() - start, 4)
    result['maximum resident KiB'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    serialized = json.dumps(result, indent=2) + '\n'
    if args.out:
        args.out.write_text(serialized)
    else:
        print(serialized, end='')


if __name__ == '__main__':
    main()
