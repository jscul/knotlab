"""Substitute signed-majority readings into two complete not-all-equal relations."""

import argparse
from collections import Counter, defaultdict
from itertools import combinations, product
import json
from pathlib import Path
import random
import resource
from time import perf_counter

from alternative_majority import word_counts
from alternative_signed import Stage, majority


def key(value, universe):
    value &= universe
    return min(value, universe ^ value)


def readable_on_a_lower_relation(stage):
    """Includes all three-variable signed relations omitting an opposite pair."""
    u = stage.universe
    cols = sorted({key(c, u) for c in stage.raw + stage.columns})
    result = set(cols)
    relations = 0
    for ai, a in enumerate(cols):
        na = u ^ a
        for bi in range(ai + 1, len(cols)):
            b = cols[bi]
            zero = na & ~b
            one = na & b
            for ci in range(bi + 1, len(cols)):
                c = cols[ci]
                if zero & c and zero & ~c and one & c and one & ~c:
                    continue
                relations += 1
                result.add(key(a ^ b ^ c, u))
                for q, r in product((b, u ^ b), (c, u ^ c)):
                    result.add(key(majority(a, q, r), u))
    return result, len(cols), relations


def nonthreshold_certificate(col, stage):
    """Two positive and two negative cases have identical sums at every raw distinction."""
    rows = [x for x in range(1 << len(stage.raw)) if (stage.universe >> x) & 1]
    yes = [x for x in rows if (col >> x) & 1]
    no = [x for x in rows if not (col >> x) & 1]
    sums = {(a & b, a | b): (a, b) for a, b in combinations(yes, 2)}
    for a, b in combinations(no, 2):
        if (a & b, a | b) in sums:
            return {'outputs one': sums[a & b, a | b], 'outputs zero': [a, b]}
    return None


def align(shared, first, second):
    first_ids, first_signs, _ = first
    sec_ids, sec_signs, _ = second
    first_terms = dict(zip(first_ids, first_signs))
    sec_terms = dict(zip(sec_ids, sec_signs))
    flip_second = first_terms[shared] ^ sec_terms[shared]
    return ([(i, first_terms[i]) for i in first_ids if i != shared]
            + [(shared, first_terms[shared])]
            + [(i, sec_terms[i] ^ flip_second) for i in sec_ids if i != shared])


def selected_top_columns(stage, cols, template, ids):
    out = {}
    for i in ids:
        parts = [cols[m] ^ (stage.free if neg else 0)
                 for m, neg in zip(template.supports[i], template.signs[i])]
        out[i] = majority(*parts)
    return out


def fixed_sign_rules(rules, stage):
    result = []
    for ids, signs, needed in rules:
        for flip in (0, 1):
            chosen = tuple(s ^ flip for s in signs)
            if all(sum(v ^ s for v in stage.signs[i]) == 1 for i, s in zip(ids, chosen)):
                result.append((ids, chosen, needed))
    return result


def search(stage, pair_limit, seed, fixed_sign, exact_middle, distinct_supports):
    template = Stage(2)
    top_rules, _, _ = template.first_relations()
    first_rules, _, _ = stage.first_relations()
    if fixed_sign:
        first_rules = fixed_sign_rules(first_rules, stage)
        top_rules = fixed_sign_rules(top_rules, template)
    readable, distinct, tested = readable_on_a_lower_relation(stage)
    # Each defining lower relation must survive erasing at least one source law.
    first_rules = [r for r in first_rules if len(r[2]) < len(stage.laws)]
    incident = defaultdict(list)
    for first in first_rules:
        for i in first[0]:
            incident[i].append(first)
    u = stage.universe
    randomizer = random.Random(seed)
    counters = Counter()
    found = None
    keys = list(sorted(incident))
    for _ in range(pair_limit):
        if not keys:
            break
        shared = randomizer.choice(keys)
        first, second = randomizer.choices(incident[shared], k=2)
        counters['pairs proposed with replacement'] += 1
        if len(set(first[0]) & set(second[0])) != 1 or first[2] == second[2]:
            continue
        counters['different source deletions and just one common intermediate reading'] += 1
        bindings = align(shared, first, second)
        if distinct_supports and len({stage.supports[i] for i, _ in bindings}) != 5:
            continue
        cols = [stage.columns[i] ^ (stage.free if neg else 0) for i, neg in bindings]
        counts_lower = word_counts(cols, u)
        if exact_middle and sum(n > 0 for n in counts_lower.values()) != 18:
            continue
        top_cols = selected_top_columns(stage, cols, template, template.usable)
        nonlocal_ids = {i for i, c in top_cols.items() if key(c, u) not in readable}
        if len(nonlocal_ids) < 3:
            continue
        counters['at least three new readings not readable at any lower relation'] += 1
        for ids, signs, _ in top_rules:
            if not all(i in nonlocal_ids for i in ids):
                continue
            if distinct_supports and len({template.supports[i] for i in ids}) != 3:
                continue
            oriented = [top_cols[i] ^ (stage.free if neg else 0)
                        for i, neg in zip(ids, signs)]
            image = word_counts(oriented, u)
            if sum(n > 0 for n in image.values()) != 6:
                continue
            mono = (oriented[0] & oriented[1] & oriented[2]) | (
                stage.free & ~(oriented[0] | oriented[1] | oriented[2]))
            if not all(mono & relaxed for relaxed in stage.deleted):
                continue
            counters['all source laws separately needed and six words'] += 1
            flat = [nonthreshold_certificate(c, stage) for c in oriented]
            if not all(flat):
                continue
            # The selected lower laws need only suffice for the upper relation.
            abstract = [template.columns[i] ^ (template.free if sign else 0)
                        for i, sign in zip(ids, signs)]
            found = {
                'source knots': stage.laws,
                'middle readings in the order V0,V1,V2,V3,V4': [
                    {**stage.describe(i), 'negate output': neg} for i, neg in bindings],
                'middle not-all-equal relations, using middle-reading indices': [[0, 1, 2], [2, 3, 4]],
                'source laws individually necessary to each middle relation': [first[2], second[2]],
                'source counts of the five middle readings': counts_lower,
                'physically realized five-reading words': sum(v > 0 for v in counts_lower.values()),
                'abstract five-reading words': template.universe.bit_count(),
                'top readings on V0,V1,V2,V3,V4': [
                    {**template.describe(i), 'negate output': sign} for i, sign in zip(ids, signs)],
                'physical top counts': image,
                'abstract top counts': word_counts(abstract, template.universe),
                'top counts after deleting each physical source law':
                    [word_counts(oriented, relaxed) for relaxed in stage.deleted],
                'top counts after deleting each of the two abstract middle laws':
                    [word_counts(abstract, relaxed) for relaxed in template.deleted],
                'equal coordinate sums preclude a raw weighted threshold, rows encoded low bit first':
                    flat,
            }
            break
        if found:
            break
    return {'seed': seed, 'proposals cap': pair_limit, 'stop': 'first passing certificate or cap',
            'require exactly one negative input literal at every majority': fixed_sign,
            'require all 18 middle words allowed by the two laws': exact_middle,
            'require distinct carriers within each tier': distinct_supports,
            'distinct raw literals or signed majority columns up to output complement': distinct,
            'distinct column triples with at least one complementary word pair absent': tested,
            'self-dual functions up to complement determined by those triples or by one reading': len(readable),
            'middle relations needing at least two but fewer than all source laws': len(first_rules),
            'two-knot top templates needing both middle laws': len(top_rules),
            'search counts': counters, 'witness': found}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--knots', type=int, choices=(3, 4), default=3)
    parser.add_argument('--pairs', type=int, required=True)
    parser.add_argument('--seed', type=int, default=41953)
    parser.add_argument('--fixed-sign', action='store_true')
    parser.add_argument('--exact-middle', action='store_true')
    parser.add_argument('--distinct-supports', action='store_true')
    parser.add_argument('--out', type=Path)
    args = parser.parse_args()
    start = perf_counter()
    result = search(Stage(args.knots), args.pairs, args.seed, args.fixed_sign,
                    args.exact_middle, args.distinct_supports)
    result['seconds'] = round(perf_counter() - start, 4)
    result['maximum resident KiB'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    serialized = json.dumps(result, indent=2) + '\n'
    if args.out:
        args.out.write_text(serialized)
    else:
        print(serialized, end='')


if __name__ == '__main__':
    main()
