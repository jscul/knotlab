"""Compare independent growth with the archived parity engine on every start."""

from collections import Counter, defaultdict
from itertools import combinations, permutations
import json
from pathlib import Path
from random import Random
import resource
import sys
from time import perf_counter

from growth_read import _groups, grow_start, read_start
from population import Population, description, holdings


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'FORBID-EDITS-20261126-001'))
import forbid


def archived_growth(start):
    stage = start
    birth_rounds = [0] * len(start)
    for next_round in range(1, 6):
        proposed, status, births = forbid.grown(stage, 'parity', 'ordinary')
        if status == 'closed':
            outcome = 'initially closed' if next_round == 1 else 'grown closed'
            break
        if status == 'stalled':
            outcome = 'stalled'
            break
        assert status == 'funded' and len(proposed) == len(stage) + len(births)
        if next_round == 5:
            outcome = 'growing'
            break
        if len(proposed) > 40:
            outcome = 'cut'
            break
        stage = proposed
        birth_rounds.extend([next_round] * len(births))
    return outcome, stage, tuple(birth_rounds)


def direct_group_controls():
    rng = Random(73)
    controls = 150
    for _ in range(controls):
        count = rng.randrange(3, 10)
        density = rng.random()
        meetings = [set() for _ in range(count)]
        for a, b in combinations(range(count), 2):
            if rng.random() < density:
                meetings[a].add(b)
                meetings[b].add(a)
        live = sorted(rng.sample(range(count), rng.randrange(1, count + 1)))
        pairs = {p for p in combinations(live, 2) if meetings[p[0]] & meetings[p[1]]}
        valid = []
        for size in range(3, len(live) + 1):
            for group in combinations(live, size):
                if pairs.issuperset(combinations(group, 2)) and not set.intersection(*(meetings[k] for k in group)):
                    valid.append(group)
        large = [group for group in valid if not any(set(group) < set(other) for other in valid)]
        used_pairs = {pair for group in large for pair in combinations(group, 2)}
        expected = sorted(large) + sorted(pairs - used_pairs)
        masks = [sum(1 << k for k in neighbors) for neighbors in meetings]
        assert _groups(masks, live) == expected, (meetings, live)
    return controls


def cancel_word(failing, word):
    sign = 0
    while word:
        distinction = word.pop(0)
        mate = word.index(distinction)
        for other in word[:mate]:
            sign ^= frozenset((distinction, other)) in failing
        word.pop(mate)
    return sign


def word_sign_controls():
    fixtures = {
        '14-distinction five-parent witness': (
            5, ((0, 1, 1), (0, 2, 1), (0, 3, 2), (0, 4, 2), (1, 3, 1), (2, 4, 1), (3, 4, 1)), (1, 1, 1, 1, 1)),
        '13-distinction four-parent fixture alpha': (
            5, ((0, 1, 2), (0, 2, 2), (1, 2, 2), (1, 3, 1), (1, 4, 1), (3, 4, 1)), (0, 1, 1, 1, 1)),
        '13-distinction four-parent fixture beta': (
            5, ((0, 1, 2), (0, 2, 2), (1, 2, 1), (1, 3, 1), (1, 4, 1), (3, 4, 2)), (0, 1, 1, 1, 1)),
    }
    results = {}
    for name, spec in fixtures.items():
        start = forbid.supports_of(spec)
        outcome, knots, rounds = grow_start(start)
        assert outcome == 'grown closed' and rounds == (0, 0, 0, 0, 0, 1)
        holders = defaultdict(set)
        for knot, distinctions in enumerate(knots):
            for distinction in distinctions:
                holders[distinction].add(knot)
        # A single birth in round one makes every unheld pair eligible.
        chosen = {frozenset((a, b)) for a, b in combinations(holders, 2)
                  if holders[a].isdisjoint(holders[b]) and (a in knots[-1] or b in knots[-1])}
        signals = Counter(cancel_word(chosen, [d for k in order for d in knots[k]])
                          for order in permutations(range(len(knots))))
        replay = read_start(start)['K']
        assert len(chosen) == replay['pairs'] and signals == {replay['sign']: 720}, (name, signals)
        results[name] = {'closing-knot pairs': len(chosen), 'orders by sign': dict(signals)}
    return results


def main():
    started = perf_counter()
    pop = Population()
    by_distinctions = defaultdict(Counter)
    compared = Counter()
    mismatches = Counter()
    examples = []
    names = ('outcome', 'retained holdings', 'knot birth rounds')
    for key, _ in pop.starts(set(range(1, 15))):
        size = sum(map(sum, key))
        start = holdings(key)
        actual_outcome, actual_holdings, actual_births = grow_start(start)
        expected_outcome, expected_holdings, expected_births = archived_growth(start)
        counts = by_distinctions[size]
        counts.update({'starts': 1, actual_outcome: 1,
                       'retained knots': len(actual_holdings), 'retained births': len(actual_holdings) - len(start),
                       'retained stages including start': actual_births[-1] + 1})
        actual = (actual_outcome, tuple(tuple(sorted(row)) for row in actual_holdings), actual_births)
        expected = (expected_outcome, tuple(tuple(sorted(row)) for row in expected_holdings), expected_births)
        for field, observed, reference in zip(names, actual, expected, strict=True):
            compared[field] += 1
            if observed != reference:
                mismatches[field] += 1
                if len(examples) < 12:
                    examples.append({'distinctions': size, 'start': description(key), 'field': field,
                                     'independent': observed, 'archived': reference})
    group_controls = direct_group_controls()
    sign_controls = word_sign_controls()
    assert {'pastbounds', 'clockselect', 'nativecarry', 'evenorient'}.isdisjoint(sys.modules)
    results = {
        'scope': 'Every census-admissible five-knot start through fourteen distinctions, one vote per start up to relabelling. Four rounds and forty knots.',
        'comparison': 'The archived engine sees the same labelled start. Distinctions within each retained knot are sorted before comparing its holdings. Every retained knot has its birth round compared.',
        'by distinctions': dict(sorted(by_distinctions.items())),
        'start comparisons': {field: {'compared': compared[field], 'mismatches': mismatches[field]} for field in names},
        'first mismatches': examples,
        'direct group enumerations (seed 73)': group_controls,
        'direct word cancellation': sign_controls,
        'virtual memory limit KiB': resource.getrlimit(resource.RLIMIT_AS)[0] // 1024,
        'peak MiB': round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1),
        'seconds': round(perf_counter() - started, 2),
    }
    (HERE / 'growth_check.json').write_text(json.dumps(results, indent=2) + '\n')
    print(dict(compared), 'mismatches', dict(mismatches), 'seconds', results['seconds'])
    if mismatches:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
