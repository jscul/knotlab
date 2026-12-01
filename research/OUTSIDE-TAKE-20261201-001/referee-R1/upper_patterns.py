"""Count binding sets of crossing not-all-equal triples on nine readings."""
import argparse
import json
from collections import Counter
from itertools import combinations, product
from math import comb
from pathlib import Path
from time import perf_counter


TRIPLES = tuple(product(range(3), repeat=3))
ZERO = tuple(product((0, 1, 2, 4), repeat=3))
ALL_ZERO = (1 << len(ZERO)) - 1
SUPPORTS = tuple(sum(1 << (3 * j + value) for j, value in enumerate(t)) for t in TRIPLES)
ZERO_ALLOWED = tuple(sum(1 << s for s, word in enumerate(ZERO)
                         if 0 < sum(bool(value & (1 << position))
                                    for value, position in zip(word, t)) < 3)
                     for t in TRIPLES)


def indices(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask -= bit


def sign_free_sets():
    compatible = [sum(1 << j for j in range(i + 1, 27)
                      if (SUPPORTS[i] & SUPPORTS[j]).bit_count() != 1) for i in range(27)]
    all_sets = Counter()
    bound = Counter()
    example = {}

    def visit(possible, size, chosen, zero_left):
        all_sets[size] += 1
        if not zero_left:
            bound[size] += 1
        example.setdefault(size, [TRIPLES[i] for i in indices(chosen)])
        for i in indices(possible):
            visit(possible & compatible[i], size + 1, chosen | (1 << i), zero_left & ZERO_ALLOWED[i])

    visit((1 << 27) - 1, 0, 0, ALL_ZERO)
    return {"size_counts": dict(sorted(all_sets.items())), "binding": bound,
            "largest_example": example[max(example)]}


def all_binding(prefix):
    # Split by the member of the first upper block. Each part has 2^9 choices.
    # Its table records which of the 64 top-000 states survive those choices.
    tables = []
    for a in range(3):
        table = [ALL_ZERO]
        for mask in ZERO_ALLOWED[9 * a:9 * (a + 1)]:
            table += [previous & mask for previous in table]
        tables.append(table)
    # Bit z denotes the free choice z of the last nine laws.
    containing = [sum(1 << z for z, words in enumerate(tables[2]) if words >> w & 1)
                  for w in range(64)]
    sizes = [sum(1 << z for z in range(512) if z.bit_count() == k) for k in range(10)]
    cache = {}
    counts = Counter()
    for x, a in enumerate(tables[0][:prefix]):
        frequencies = Counter((y.bit_count(), a & b) for y, b in enumerate(tables[1]))
        for (k, survivors), frequency in frequencies.items():
            if survivors not in cache:
                still_possible = 0
                for w in indices(survivors):
                    still_possible |= containing[w]
                cache[survivors] = tuple((~still_possible & mask).bit_count() for mask in sizes)
            spent = x.bit_count() + k
            for i, ways in enumerate(cache[survivors]):
                counts[spent+i] += frequency * ways
    return {"families_considered":prefix * 512 * 512, "binding_by_size": counts,
            "distinct_surviving_word_sets": len(cache)}


def small_binding(max_size):
    # All 27 laws are interchangeable. Count each family containing law 0,
    # and undo the distinguished member by multiplying 27/k.
    rows = Counter()
    absent_pasch = Counter()
    examples = {}
    pasch = []
    for ids in combinations(range(27), 4):
        allowed = ALL_ZERO
        for i in ids:
            allowed &= ZERO_ALLOWED[i]
        if not allowed:
            pasch.append(sum(1 << i for i in ids))
    for k in range(1, max_size + 1):
        for rest in combinations(range(1, 27), k - 1):
            allowed = ZERO_ALLOWED[0]
            support = SUPPORTS[0]
            selected = 1
            for i in rest:
                allowed &= ZERO_ALLOWED[i]
                support |= SUPPORTS[i]
                selected |= 1 << i
            if allowed:
                continue
            key = (k, support.bit_count())
            rows[key] += 1
            if support.bit_count() < 9 and not any(selected & p == p for p in pasch):
                absent_pasch[key] += 1
                examples.setdefault(str(key), [TRIPLES[i] for i in indices(selected)])
    def normalize(col):
        assert all(n * 27 % k == 0 for (k, s), n in col.items())
        return [{"laws":k, "readings_held":s, "families":n*27//k} for (k,s),n in sorted(col.items())]
    return {"all_by_support": normalize(rows), "noncovering_containing_no_four_law_binding":normalize(absent_pasch),
            "examples_without_either_screened_class_on_these_nine_readings": examples}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--parts', type=int, default=512)
    parser.add_argument('--small', type=int, default=7)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    began = perf_counter()
    result = {"crossing_laws": 27, "top_zero_words": len(ZERO), "sign_free":sign_free_sets(),
              "all": all_binding(args.parts), "small": small_binding(args.small)}
    if args.parts == 512:
        for k, n in result['all']['binding_by_size'].items():
            if k <= args.small:
                assert n == sum(r['families'] for r in result['small']['all_by_support'] if r['laws'] == k)
            assert n <= comb(27,k)
    result['seconds'] = round(perf_counter()-began, 3)
    args.output.write_text(json.dumps(result,indent=2)+'\n')


if __name__ == '__main__':
    main()
