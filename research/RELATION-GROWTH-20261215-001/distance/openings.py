"""Count pair disagreements on the living projection of the eight-name law."""

import argparse
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, product
import json
from math import comb, log2, prod
import os
from pathlib import Path
import subprocess
import sys
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
WITHIN = ((1, 2), (3, 4))
CROSS = ((1, 2), (3, 9))
FOUR_A = CROSS + ((4, 10), (5, 11))
FOUR_B = CROSS + ((4, 15), (10, 21))
MISSING_WEIGHTS = {2, 4, 6}


def physical_projection(schedule):
    """Test each living weight tuple against every orientation of the spent names."""
    issues = [tuple(range(1, 9))]
    rules = [issues[0]]
    paid = []
    for n, (x, y) in enumerate(schedule):
        roster = set().union(*issues) - set(paid)
        assert x in roster and y in roster and x != y
        fresh = tuple(range(9 + 6*n, 15 + 6*n))
        issues.append(fresh)
        rules.append((x, y) + fresh)
        paid.extend((x, y))

    hidden = {name: 1 << k for k, name in enumerate(paid)}
    assignments = range(1 << len(paid))
    all_hidden = (1 << len(assignments)) - 1
    groups = [tuple(x for x in group if x not in hidden) for group in issues]
    sizes = tuple(map(len, groups))
    masks = []
    for group, rule in zip(groups, rules):
        spent_mask = sum(hidden.get(name, 0) for name in rule)
        hidden_weights = [(a & spent_mask).bit_count() for a in assignments]
        masks.append([sum(1 << a for a, u in enumerate(hidden_weights)
                          if u + w not in MISSING_WEIGHTS)
                      for w in range(len(group) + 1)])

    missing = set()
    for weights in product(*(range(s + 1) for s in sizes)):
        completions = all_hidden
        for permitted, w in zip(masks, weights):
            completions &= permitted[w]
        if not completions:
            missing.add(weights)
    assert missing and len(groups) == len(schedule) + 1
    assert {sum(w) % 2 for w in missing} == {len(schedule) % 2}
    return groups, sizes, missing


def pair_classes(sizes):
    for i, a in enumerate(sizes):
        for j in range(i, len(sizes)):
            multiplicity = comb(a, 2) if i == j else a * sizes[j]
            if multiplicity:
                yield i, j, multiplicity


def histograms(sizes, missing):
    """A histogram entry counts unordered pairs sharing a numerical reading."""
    n = sum(sizes)
    classes = list(pair_classes(sizes))
    missing_disagree = Counter()
    missing_count = 0
    for weights in missing:
        mass = prod(comb(s, w) for s, w in zip(sizes, weights))
        missing_count += mass
        for i, j, _ in classes:
            a, b = sizes[i], sizes[j]
            u, v = weights[i], weights[j]
            if i == j:
                num, den = 2*u*(a-u), a*(a-1)
            else:
                num, den = u*(b-v) + v*(a-u), a*b
            count, rem = divmod(mass*num, den)
            assert rem == 0
            missing_disagree[i, j] += count

    allowed = 2**n - missing_count
    counts = Counter()
    folded = Counter()
    for i, j, pairs in classes:
        d = 2**(n-1) - missing_disagree[i, j]
        counts[d] += pairs
        folded[Fraction(min(d, allowed-d), allowed)] += pairs
    assert sum(counts.values()) == comb(n, 2)
    return {
        'living_names': n,
        'allowed': allowed,
        'missing': missing_count,
        'bond_distance_all_distinct_pairs': n - 1,
        'disagreement_counts': sorted(counts.items()),
        'disagreement_rates': [(str(Fraction(d, allowed)), k) for d, k in sorted(counts.items())],
        'rates_invariant_to_independent_flips': [(str(p), k) for p, k in sorted(folded.items())],
    }


def slice_masks(sizes, missing):
    """Cover the one-name erasures by three-name sections with all other letters fixed."""
    group_of = tuple(i for i, size in enumerate(sizes) for _ in range(size))
    n = len(group_of)
    masks = set()
    for start in {min(i, n-3) for i in range(0, n, 3)}:
        chosen = group_of[start:start+3]
        rest = [s - chosen.count(i) for i, s in enumerate(sizes)]
        deltas = []
        for word in product((0, 1), repeat=3):
            increments = [0] * len(sizes)
            for i, b in zip(chosen, word):
                increments[i] += b
            deltas.append(increments)
        for w in product(*(range(s + 1) for s in rest)):
            mask = sum(1 << k for k, delta in enumerate(deltas)
                       if tuple(a+b for a, b in zip(w, delta)) in missing)
            masks.add(mask)
    return masks


@lru_cache(None)
def canonical(mask):
    names = 'abc'
    clauses = [' '.join(('~' if b else '') + x for x, b in zip(names, word))
               for k, word in enumerate(product((0, 1), repeat=3)) if mask & (1 << k)]
    cmd = [sys.executable, '-B', '-m', 'knotlab', 'check', '--cnf', ';'.join(clauses),
           '--loops', 'a', 'b', '--contact', 'c', '--json']
    reply = subprocess.check_output(cmd, cwd=ROOT,
                                    env={**os.environ, 'PYTHONPATH': str(ROOT/'tools')})
    return json.loads(reply)


def read(schedule, masks):
    groups, sizes, missing = physical_projection(schedule)
    masks.update(slice_masks(sizes, missing))
    return groups, histograms(sizes, missing)


def reading_key(reading, field):
    return tuple(tuple(row) for row in reading[field])


def next_readings(schedule, groups, masks):
    rows = []
    for i, j, multiplicity in pair_classes(tuple(map(len, groups))):
        x = groups[i][0]
        y = groups[j][int(i == j)]
        _, reading = read(schedule + ((x, y),), masks)
        rows.append({'paid_groups': [i, j], 'pairs': multiplicity, 'reading': reading})
    assert sum(row['pairs'] for row in rows) == 120
    return rows


def compare_distributions(rows, field):
    left, right = Counter(), Counter()
    for counts, arm in ((left, 'within'), (right, 'cross')):
        for row in rows[arm]:
            counts[reading_key(row['reading'], field)] += row['pairs']
    joint = []
    info = 0.0
    for value in sorted(left.keys() | right.keys()):
        a, b = left[value], right[value]
        mix = Fraction(5*a + 6*b, 11*120)
        for prior, count in ((Fraction(5, 11), a), (Fraction(6, 11), b)):
            if count:
                prob = Fraction(count, 120)
                info += float(prior*prob) * log2(float(prob/mix))
        joint.append({'reading': value, 'within_out_of_120': a, 'cross_out_of_120': b})
    return {'outcomes': joint, 'mutual_information_bits_approx': info,
            'total_variation': str(Fraction(sum(abs(left[v] - right[v])
                                               for v in left.keys() | right.keys()), 240))}


def recoding_control():
    states = {w for w in range(256) if w.bit_count() not in MISSING_WEIGHTS}
    recoded = {w ^ 1 for w in states}
    changed = []
    for i, j in combinations(range(8), 2):
        pair = (1 << i) | (1 << j)
        d = sum((w & pair).bit_count() == 1 for w in states)
        e = sum((w & pair).bit_count() == 1 for w in recoded)
        assert e == (len(states)-d if i == 0 else d)
        assert min(d, len(states)-d) == min(e, len(states)-e)
        if e != d:
            changed.append([i, j, d, e])
    assert len(changed) == 7
    return {'allowed': len(states), 'changed_counts_after_flipping_first_name': changed}


def pilot():
    t = perf_counter()
    _, sizes, missing = physical_projection(WITHIN)
    projected = perf_counter()
    result = histograms(sizes, missing)
    counted = perf_counter()
    sections = slice_masks(sizes, missing)
    sliced = perf_counter()
    sample = next(mask for mask in sections if mask)
    assert canonical(sample)['is_knot']
    return {'rank_two': result, 'weight_tuples': prod(s+1 for s in sizes),
            'section_masks': len(sections), 'seconds': {
                'physical_projection': projected - t, 'pair_counts': counted - projected,
                'covering_slices': sliced - counted, 'one_canonical_check': perf_counter() - sliced}}


def main():
    t = perf_counter()
    masks = set()
    openings = {}
    next_by_arm = {}
    for arm, schedule in (('within', WITHIN), ('cross', CROSS), ('A', FOUR_A), ('B', FOUR_B)):
        groups, reading = read(schedule, masks)
        openings[arm] = reading
        if len(schedule) == 2:
            next_by_arm[arm] = next_readings(schedule, groups, masks)
    for mask in masks:
        verdict = canonical(mask)
        assert verdict['loss_on_erasure'] and verdict['coexistence']
        assert verdict['is_knot'] == bool(mask)
    # Two missing words differing at one name leave a forbidden context.
    assert not canonical(3)['loss_on_erasure']
    comparisons = {field: compare_distributions(next_by_arm, field) for field in (
        'disagreement_counts', 'disagreement_rates', 'rates_invariant_to_independent_flips')}
    return {'openings': openings, 'next_by_second_payment': next_by_arm,
            'next_distributions': comparisons, 'canonical_section_masks': sorted(masks),
            'recoding_control': recoding_control(),
            'seconds': perf_counter() - t}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot', action='store_true')
    print(json.dumps(pilot() if parser.parse_args().pilot else main(), indent=2))
