"""Post hoc check of the claim about what a reading of growth's record can supply."""

from collections import Counter, defaultdict
from itertools import combinations, permutations
from pathlib import Path
import gzip
import json

from population import Population, holdings
from growth_read import grow_start, read_start


HERE = Path(__file__).resolve().parent


def signature(knots, chosen):
    """Count swaps to exchange each pair of knot checks, then cancel the product in order."""
    def fails(x, y):
        return tuple(sorted((x, y))) in chosen

    odd_counts = sum(sum(fails(x, y) for x in left for y in right) % 2
                     for left, right in combinations(knots, 2))
    if odd_counts:
        return None
    return word_sign(knots, chosen)


def word_sign(knots, chosen):
    pending = []
    parity = 0
    for knot in knots:
        for x in knot:
            if x in pending:
                place = pending.index(x)
                parity ^= sum(tuple(sorted((x, y))) in chosen for y in pending[place+1:]) % 2
                pending.pop(place)
            else:
                pending.append(x)
    assert not pending
    return parity


def alternative_readings(start):
    status, knots, rounds = grow_start(start)
    assert status == 'grown closed'
    holders = defaultdict(list)
    for i, knot in enumerate(knots):
        for x in knot:
            holders[x].append(i)
    eligible = set()
    classes = defaultdict(set)
    by_record = defaultdict(list)
    # Decide each pair when the later-born distinction appears. At least one
    # distinction must already be complete and they must have no common holder.
    for t in range(rounds[-1] + 1):
        present = {x: tuple(k for k in knots_of_x if rounds[k] <= t)
                   for x, knots_of_x in holders.items()}
        new = {x for x, owner in present.items() if owner and rounds[owner[0]] == t}
        decided = []
        for x, y in combinations(sorted(x for x, owner in present.items() if owner), 2):
            if x not in new and y not in new:
                continue
            first, second = present[x], present[y]
            if max(len(first), len(second)) == 2 and set(first).isdisjoint(second):
                decided.append((x, y))
        eligible.update(decided)
        degree = Counter(x for pair in decided for x in pair)
        for x, y in decided:
            record = tuple(sorted((rounds[holders[u][0]], rounds[holders[u][1]], degree[u]) for u in (x,y)))
            by_record[record].append((x, y))
            a, b = sorted((degree[x], degree[y]))
            classes['same count' if a == b else 'different counts'].add((x, y))
            classes[f'{a % 2 + b % 2} odd counts'].add((x, y))
            classes[f'counts {a} and {b}'].add((x, y))

    bit = {ab: 2 << i for i, ab in enumerate(combinations(range(len(knots)), 2))}
    values = {}
    for x, y in eligible:
        a, b = holders[x]
        c, d = holders[y]
        values[x, y] = sum(bit[tuple(sorted((i, j)))] for i in (a, b) for j in (c, d)) \
            + ((a < c < b) != (a < d < b))
    hits = {}
    for name, pairs in classes.items():
        value = 0
        for p in pairs:
            value ^= values[p]
        if value == 1:
            hits[name] = pairs
    # For a later closure, test every union of classes, implicitly. An odd
    # commuting union exists exactly when its signature 1 is in their span.
    union_hit = None
    if rounds[-1] > 1:
        union_hit = False
        pivots = {}
        for pairs in by_record.values():
            value = 0
            for pair in pairs:
                value ^= values[pair]
            while value:
                pivot = value.bit_length() - 1
                if pivot == 0:
                    union_hit = True
                    break
                if pivot not in pivots:
                    pivots[pivot] = value
                    break
                value ^= pivots[pivot]
            if union_hit:
                break
    return knots, eligible, hits, union_hit


def certify(start, knots, eligible, selected):
    row = read_start(start)
    assert row['rounds'] == 1 and row['closing births'] == 1
    assert row['attains odd'] and row['whole-choice category'] == 'none'
    assert row['K'].get('sign') != 1
    assert signature(knots, selected) == 1
    signs = Counter(word_sign(tuple(knots[k] for k in order), selected)
                    for order in permutations(range(len(knots))))
    assert signs == {1: 720}
    whole = Counter()
    for mask in range(1 << len(knots)):
        subset = [knot for k, knot in enumerate(knots) if mask & (1 << k)]
        internal = {x for x, count in Counter(x for knot in subset for x in knot).items() if count == 2}
        chosen = {p for p in eligible if all(x in internal for x in p)}
        if not chosen:
            whole['empty'] += 1
        else:
            whole[{0: 'even', 1: 'odd', None: 'noncommuting'}[signature(knots, chosen)]] += 1
    assert not whole['odd'] and sum(whole.values()) == 64
    return {'eligible pairs': len(eligible), 'selected pairs': sorted(selected),
            'K': row['K'], 'odd products in 720 orders': signs[1], 'whole choices': whole}


def main():
    population = Population()
    totals = Counter()
    hits = defaultdict(Counter)
    examples = []
    later = defaultdict(Counter)
    with gzip.open(HERE.parent / 'rows.jsonl.gz', 'rt') as stream:
        for row in map(json.loads, stream):
            if not (row['D'] in (13, 14) and row.get('attains odd')
                    and row['whole-choice category'] == 'none'):
                continue
            size = row['D']
            totals[f'{size} distinctions, round {row["rounds"]}'] += 1
            start = holdings(population.key(row['start']))
            knots, eligible, selections, union_hit = alternative_readings(start)
            if union_hit is not None:
                later[size]['targets checked'] += 1
                later[size]['admit an odd union'] += int(union_hit)
            hits[f'{size} distinctions, round {row["rounds"]}'].update(selections.keys())
            selected = {rule: choices for rule, choices in selections.items()
                        if rule in ('same count', 'counts 4 and 5')}
            for rule, choices in selected.items():
                examples.append({'distinctions': size, 'rule': rule,
                                 'holdings in order, closing knot last': knots,
                                 **certify(start, knots, eligible, choices)})
    results = {
        'scope': 'Post hoc. One vote per target start up to relabelling at 13 and 14 distinctions, across all closing rounds. The replay independently verifies the target roster. Each example was also regrown and checked by word cancellation.',
        'rules tried': 'Count eligible partners in the pair’s decision round. Select by equal counts, unequal counts, the number of odd counts (0, 1 or 2), or one exact unordered pair of eligible-partner counts. Only nonzero odd totals are listed.',
        'later target unions': later,
        'union test': 'At each later target, group eligible pairs by the unordered pair of their distinctions’ (birth round, completion round, eligible-partner count at decision). Binary elimination checks whether any union has zero commutation counts modulo two and odd sign. This includes rules using just dates, just counts, or those two unordered pairs separately.',
        'targets': totals, 'hits by rule': hits, 'certified examples': examples,
    }
    (HERE / 'reading_check.json').write_text(json.dumps(results, indent=2) + '\n')


if __name__ == '__main__':
    main()
