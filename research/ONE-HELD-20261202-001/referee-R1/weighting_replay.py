"""Recount the strict first-layer event and replay its eight seeded samples."""

import argparse
import json
import math
import random
from collections import Counter
from fractions import Fraction
from functools import cache, lru_cache
from itertools import combinations, islice, product
from pathlib import Path


STUDY = Path(__file__).resolve().parents[1]
FOUNDER = (0, 1, 2)
GROUPS = ((0, 1, 2), (3, 4, 5), (6, 7, 8))
DISTINCTIONS = frozenset(range(9))
CELL_BIASES = (Fraction(3, 10), Fraction(3, 5))
TRIPLES = tuple(combinations(range(9), 3))
TRIPLE_NUMBERS = {knot: number for number, knot in enumerate(TRIPLES)}
ALL_REPRESENTATIVES = sum(1 << state for state in range(0, 512, 2))
ONES = [sum(1 << state for state in range(0, 512, 2) if state >> slot & 1) for slot in range(9)]


def held_pairs(stage):
    return {pair for knot in stage for pair in combinations(knot, 2)}


def triple_mask(triples):
    return sum(1 << TRIPLE_NUMBERS[knot] for knot in triples)


def same_bit(left, right):
    return ALL_REPRESENTATIVES ^ (ONES[left] ^ ONES[right])


VIOLATIONS = {knot: same_bit(knot[0], knot[1]) & same_bit(knot[0], knot[2]) for knot in TRIPLES}


@cache
def restrictions(size):
    # Global complementation pairs assignments. Test one representative of
    # each projected pair/triple orbit using the same 256-state inventory.
    pairs = tuple(same_bit(left, right) for left, right in combinations(range(size), 2))
    triples = {}
    for knot in combinations(range(size), 3):
        left, middle, right = knot
        first = same_bit(left, middle)
        second = same_bit(left, right)
        triples[knot] = (
            first & second,
            first & ~second,
            ~first & second,
            ALL_REPRESENTATIVES & ~(first | second),
        )
    return pairs, triples


@lru_cache(maxsize=80_000)
def faithful(stage, size):
    allowed = ALL_REPRESENTATIVES
    for knot in stage:
        allowed &= ~VIOLATIONS[knot]
    if not allowed:
        return False
    pairs, triples = restrictions(size)
    if any(not (allowed & agreements) or not (allowed & ~agreements) for agreements in pairs):
        return False
    imposed = frozenset(stage)
    return all(knot in imposed or all(allowed & orbit for orbit in orbits) for knot, orbits in triples.items())


def yes_mask(block):
    a, b, c = (ONES[slot] for slot in block)
    return (a & b) | (a & c) | (b & c)


def equal_majority_mask(groups):
    x, y, z = (yes_mask(group) for group in groups)
    return ALL_REPRESENTATIVES & ~((x ^ y) | (x ^ z))


def partitions():
    for others in combinations(range(1, 9), 2):
        first = (0, *others)
        remaining = tuple(sorted(DISTINCTIONS.difference(first)))
        for second_others in combinations(remaining[1:], 2):
            second = (remaining[0], *second_others)
            third = tuple(sorted(set(remaining).difference(second)))
            groups = (first, second, third)
            transversal = tuple(sorted(tuple(sorted(knot)) for knot in product(*groups)))
            yield groups, triple_mask(transversal), equal_majority_mask(groups)


PARTITIONS = tuple(partitions())
assert len(PARTITIONS) == 280


def minimal_cover(masks, targets):
    uncovered = targets
    for mask in masks:
        uncovered &= ~mask
    if uncovered:
        return False
    for deleted in range(len(masks)):
        witness = targets & masks[deleted]
        for index, mask in enumerate(masks):
            if index != deleted:
                witness &= ~mask
        if not witness:
            return False
    return True


@lru_cache(maxsize=20_000)
def strict_partitions(stage):
    stage_mask = triple_mask(stage)
    masks = tuple(VIOLATIONS[knot] for knot in stage)
    return tuple(groups for groups, cross, equal in PARTITIONS if not stage_mask & ~cross and minimal_cover(masks, equal))


def proposal(rng, stage, size, weighting, bias):
    if weighting == 'pair':
        old = rng.choice(sorted(held_pairs(stage)))
        choices = (rng.randrange(size) if rng.random() < bias else size,)
    else:
        old = (rng.randrange(size),)
        second = rng.randrange(size) if rng.random() < bias else size
        fresh = size + (second == size)
        third = rng.randrange(size) if rng.random() < bias else fresh
        choices = (second, third)
    return tuple(sorted(old + choices))


def simulate(weighting, count, bias, samples):
    seed = 20261202 + 100 * count + int(10 * bias) + (7 if weighting == 'one' else 0)
    rng = random.Random(seed)
    failures = Counter()
    hits = []
    for sample_number in range(1, samples + 1):
        stage = (FOUNDER,)
        size = 3
        for attempt in range(1, count + 1):
            knot = proposal(rng, stage, size, weighting, float(bias))
            next_size = max(size, knot[-1] + 1)
            if len(set(knot)) != 3:
                failures[f'{attempt}: repeated distinction'] += 1
                break
            if knot in stage:
                failures[f'{attempt}: repeated knot'] += 1
                break
            if next_size > 9:
                failures[f'{attempt}: exceeds nine distinctions'] += 1
                break
            candidate = tuple(sorted((*stage, knot)))
            if not faithful(candidate, next_size):
                failures[f'{attempt}: gate refused'] += 1
                break
            stage += (knot,)
            size = next_size
        else:
            if size != 9:
                failures['end: fewer than nine distinctions'] += 1
                continue
            witnesses = strict_partitions(tuple(sorted(stage)))
            if not witnesses:
                failures['end: no strict partition'] += 1
                continue
            hits.append([sample_number, stage, witnesses])
    assert sum(failures.values()) + len(hits) == samples
    estimate = len(hits) / samples
    return {
        'samples': samples,
        'seed': seed,
        'hits': len(hits),
        'chance': estimate,
        'standard error': math.sqrt(estimate * (1 - estimate) / samples),
        'failures by first reason': dict(sorted(failures.items())),
        'successful histories with all strict partitions': hits,
    }


def coefficient_one(held_count, previous_size):
    # The held anchor can be any already present member of the proposed
    # knot. With one fresh member there are two placements for it. With two
    # fresh members only the increasing order of their labels is proposed.
    return Fraction((1, 4, 6)[held_count - 1], previous_size ** held_count)


def orders_one(stage, founder):
    @cache
    def walk(remaining):
        if not remaining:
            return 1, Fraction(1)
        used = {slot for knot in stage if knot not in remaining for slot in knot}
        count = 0
        mass = Fraction(0)
        for knot in remaining:
            held_count = len(used.intersection(knot))
            if held_count:
                tail_count, tail_mass = walk(remaining.difference((knot,)))
                assignments = 2 if held_count == 1 else 1
                count += assignments * tail_count
                mass += assignments * coefficient_one(held_count, len(used)) * tail_mass
        return count, mass

    return walk(frozenset(stage).difference((founder,)))


def first_layer_exact_one(limit):
    founder = (0, 3, 6)
    others = tuple(knot for knot in product(*GROUPS) if knot != founder)
    equal = equal_majority_mask(GROUPS)
    data = {}
    for births in (4, 5, 6):
        counts = Counter()
        weights = Counter()
        histories = Fraction(0)
        for end in islice(combinations(others, births), limit):
            counts['end stages checked'] += 1
            stage = tuple(sorted((founder, *end)))
            if len({slot for knot in stage for slot in knot}) != 9:
                continue
            counts['end stages holding nine distinctions'] += 1
            if not minimal_cover(tuple(VIOLATIONS[knot] for knot in stage), equal):
                continue
            counts['strict for fixed partition'] += 1
            if not faithful(stage, 9):
                continue
            counts['also faithful'] += 1
            partition_count = len(strict_partitions(stage))
            counts[f'strict and faithful with {partition_count} strict partitions'] += 1
            # A top-necessity witness violates the deleted law, or it would
            # satisfy the complete stage with equal top values. Together with
            # its complement and final faithfulness, these witnesses make
            # every substage faithful on the distinctions it holds.
            sequence_count, mass = orders_one(stage, founder)
            counts['with at least one compatible order'] += bool(sequence_count)
            # A normalized history appears under each of its strict
            # partitions, with two choices for the names of the two
            # non-founder distinctions in each of the three groups.
            multiplicity = 8 * partition_count
            histories += Fraction(sequence_count, multiplicity)
            weights[partition_count] += mass / multiplicity
        coefficient = sum(weights.values(), Fraction(0))
        if limit is None:
            assert histories.denominator == 1
        data[births] = {
            'counts': counts,
            'normalized successful ordered histories': str(histories),
            'probability coefficient of b^(2K-6) (1-b)^6': str(coefficient),
            'coefficient by number of strict partitions': {k: str(v) for k, v in sorted(weights.items())},
            'event chance': {str(b): fraction_record(coefficient * b ** (2 * births - 6) * (1 - b) ** 6) for b in CELL_BIASES},
        }
    return data


def fresh_pair_histories(stage=(), pair_pool=(), group_numbers=()):
    if not stage:
        yield from fresh_pair_histories((FOUNDER,), tuple(sorted(held_pairs((FOUNDER,)))), (0, 1, 2))
        return
    new = len(group_numbers)
    if new == 9:
        yield stage, group_numbers
        return
    for left, right in pair_pool:
        group = 3 - group_numbers[left] - group_numbers[right]
        next_pairs = tuple(sorted((*pair_pool, (left, new), (right, new))))
        yield from fresh_pair_histories((*stage, (left, right, new)), next_pairs, (*group_numbers, group))


def first_layer_exact_pair(limit):
    counts = Counter()
    for stage, group_numbers in islice(fresh_pair_histories(), limit):
        counts['fresh histories checked'] += 1
        if any(group_numbers.count(i) != 3 for i in range(3)):
            counts['wrong group sizes'] += 1
            continue
        groups = tuple(tuple(slot for slot, g in enumerate(group_numbers) if i == g) for i in range(3))
        equal = equal_majority_mask(groups)
        masks = tuple(VIOLATIONS[knot] for knot in stage)
        if any(all(not (mask >> state & 1) for mask in masks) for state in range(0, 512, 2) if equal >> state & 1):
            counts['allows equal top values'] += 1
            continue
        if not minimal_cover(masks, equal):
            counts['a dispensable knot at the top'] += 1
            continue
        if not all(faithful(tuple(sorted(stage[:size - 2])), size) for size in range(3, 10)):
            counts['gate refused a prefix'] += 1
            continue
        assert strict_partitions(tuple(sorted(stage))) == (groups,)
        counts['success'] += 1
    denom = math.prod(range(3, 14, 2))
    if limit is None:
        assert counts['fresh histories checked'] == denom
    conditional = Fraction(counts['success'], denom)
    return {
        'K=4 and K=5': 'zero, each birth introduces at most one distinction',
        'K=6': dict(counts),
        'chance given six fresh proposals': fraction_record(conditional),
        'chance with every proposal subject to b': {str(b): fraction_record(conditional * (1 - b) ** 6) for b in CELL_BIASES},
        'chance with first proposal fresh by rule': {str(b): fraction_record(conditional * (1 - b) ** 5) for b in CELL_BIASES},
    }


def five_knot_forward(limit):
    # Check the reverse enumeration without any fixed groups, partition
    # multiplicity correction, or inference of faithfulness at a prefix.
    finals = Counter()

    def walk(stage, size, weight):
        left = 5 - len(stage)
        if not left:
            assert size == 9
            yield stage, weight
            return
        for new_count in range(3):
            next_size = size + new_count
            if not next_size <= 9 <= next_size + 2 * (left - 1):
                continue
            for old in combinations(range(size), 3 - new_count):
                knot = (*old, *range(size, next_size))
                if knot in stage:
                    continue
                candidate = tuple(sorted((*stage, knot)))
                if faithful(candidate, next_size):
                    yield from walk(candidate, next_size, weight * coefficient_one(len(old), size))

    coefficient = Fraction(0)
    for stage, weight in islice(walk((FOUNDER,), 3, Fraction(1)), limit):
        finals['faithful ordered histories holding nine distinctions'] += 1
        if strict_partitions(stage):
            finals['strict ordered histories'] += 1
            coefficient += weight
    if limit is None:
        reverse = json.loads((Path(__file__).parent / 'weighting_exact.json').read_text())['W_one']['4']
        assert finals['strict ordered histories'] == int(reverse['normalized successful ordered histories'])
        assert coefficient == Fraction(reverse['probability coefficient of b^(2K-6) (1-b)^6'])
    return {'ordered history limit': limit, 'counts': finals, 'probability coefficient': str(coefficient)}


def fraction_record(value):
    return {'fraction': str(value), 'decimal': float(value)}


def order_logs():
    p6 = ((0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 3, 7), (1, 4, 8), (2, 5, 6))
    t7 = ((0, 3, 6), (0, 3, 8), (0, 4, 8), (1, 4, 7), (2, 4, 7), (2, 4, 8), (2, 5, 8))
    recorded_logs = json.loads((STUDY / 'out' / 'orders_weight.json').read_text())
    rows = []
    for weighting, label, pattern, height in [('one', 'P6', p6, h) for h in (1, 2, 3)] + [('pair', 'T7', t7, 2)]:
        stage = [tuple(i * 3 ** height + sum((digit - 3 * i) * 3 ** power
                                             for power, digit in enumerate(reversed(group)))
                       for i, group in enumerate(zip(*word)))
                 for word in product(pattern, repeat=height)]
        recorded = json.loads((STUDY / 'out' / f'onedist_{label}_h{height}.json').read_text())
        order = recorded['one-distinction order' if weighting == 'one' else 'pair order']
        prefix = [stage[order[0]]]
        held = set(prefix[0])
        pairs = held_pairs(prefix)
        totals = [0.0, 0.0, 0.0]
        for index in order[1:]:
            knot = stage[index]
            old = len(held.intersection(knot))
            for i, bias in enumerate((0.3, 0.6, 0.9)):
                if weighting == 'one':
                    chance = coefficient_one(old, len(held)) * bias ** (old - 1) * (1 - bias) ** (3 - old)
                else:
                    anchors = len(pairs.intersection(combinations(knot, 2)))
                    completion = bias / len(held) if old == 3 else 1 - bias
                    chance = anchors * completion / len(pairs)
                totals[i] += math.log10(chance)
            held.update(knot)
            pairs.update(combinations(knot, 2))
        assert len(order) == len(stage)
        published = next(values for label_text, values in recorded_logs.items()
                         if label_text.startswith(f'{label} height {height},'))
        agrees = all(round(total, 2) == published[str(b)] for b, total in zip((0.3, 0.6, 0.9), totals))
        assert agrees
        rows.append({'pattern': label, 'height': height, 'weighting': weighting, 'laws': len(order),
                     'log10 by bias': dict(zip((0.3, 0.6, 0.9), totals)), 'agrees with recorded precision': agrees})
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('sample', 'exact', 'forward'))
    parser.add_argument('--samples', type=int, default=200_000)
    parser.add_argument('--candidate-limit', type=int)
    parser.add_argument('--pair-limit', type=int)
    parser.add_argument('--history-limit', type=int)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    if args.mode == 'sample':
        measured = json.loads((STUDY / 'out' / 'onelayer.json').read_text())
        data = {}
        for weighting, births, bias in product(('pair', 'one'), (5, 6), CELL_BIASES):
            label = f'{weighting} K={births} b={float(bias)}'
            cell = simulate(weighting, births, bias, args.samples)
            if measured[label]['samples'] == args.samples:
                cell['recorded hits'] = measured[label]['hits']
                cell['matches recorded hits'] = cell['hits'] == measured[label]['hits']
            data[label] = cell
            print(label, cell['hits'], flush=True)
    elif args.mode == 'exact':
        data = {
            'fixed-partition candidate limit per size': args.candidate_limit,
            'fresh pair history limit': args.pair_limit,
            'fixed orders': order_logs(),
            'W_pair': first_layer_exact_pair(args.pair_limit),
            'W_one': first_layer_exact_one(args.candidate_limit),
        }
    else:
        data = five_knot_forward(args.history_limit)
    if args.output:
        args.output.write_text(json.dumps(data, indent=2) + '\n')
    else:
        print(json.dumps(data, indent=2))


if __name__ == '__main__':
    main()
