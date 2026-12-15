"""Check the small-rule comparisons by assigning every physical hidden bit."""

import argparse
import itertools
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "checks"))
from start import by_weight, verdict


def physical_table(r, forbidden, schedule, initial=None):
    """A schedule specifies the two makers. Places in the same maker are symmetric."""
    initial_width, initial_missing = initial or (r, forbidden)
    living = [list(range(initial_width))]
    knots = [(living[0].copy(), initial_missing)]
    next_name = initial_width
    hidden = []
    for left, right in schedule:
        shared = [living[left].pop(), living[right].pop()]
        fresh = list(range(next_name, next_name + r - 2))
        next_name += len(fresh)
        knots.append((shared + fresh, forbidden))
        living.append(fresh)
        hidden.extend(shared)

    sizes = tuple(map(len, living))
    assignments = range(1 << len(hidden))
    all_assignments = (1 << len(assignments)) - 1
    bit = {name: 1 << i for i, name in enumerate(hidden)}
    allowed = []
    for (names, excluded), size in zip(knots, sizes):
        shared_mask = sum(bit.get(name, 0) for name in names)
        counts = [(h & shared_mask).bit_count() for h in assignments]
        allowed.append([
            sum(1 << h for h, count in enumerate(counts) if w + count not in excluded)
            for w in range(size + 1)
        ])

    missing = set()
    word_count = 0
    for weights in weight_tuples(sizes):
        compatible = all_assignments
        for mask, w in zip(allowed, weights):
            compatible &= mask[w]
        if not compatible:
            missing.add(weights)
            word_count += math.prod(math.comb(s, w) for s, w in zip(sizes, weights))
    return sizes, missing, word_count


def weight_tuples(sizes):
    return itertools.product(*(range(size + 1) for size in sizes))


def pair_classes(sizes):
    return [(i, j) for i, size in enumerate(sizes) for j in range(i, len(sizes))
            if size and sizes[j] > int(i == j)]


def input_sections(r, forbidden):
    equal, opposite = [], []
    for t in range(r - 1):
        if t in forbidden and t + 2 in forbidden:
            equal.append(t)
        if t + 1 in forbidden:
            opposite.append(t)
    return equal, opposite


def candidates(sizes, missing, r, forbidden):
    """Read from the current table. Literal physical proposals check this in the small cases."""
    equal, opposite = input_sections(r, forbidden)
    offered = []
    for i, j in pair_classes(sizes):
        exterior = list(sizes)
        exterior[i] -= 1
        exterior[j] -= 1
        for weights in weight_tuples(exterior):
            w = list(weights)
            old = []
            for x, y in itertools.product(range(2), repeat=2):
                w[i] += x
                w[j] += y
                old.append(tuple(w) in missing)
                w[i] -= x
                w[j] -= y
            if (old[0] and old[3] and opposite) or (old[1] and old[2] and equal):
                offered.append((i, j))
                break
    return offered


def verify_table(sizes, missing, predicate):
    expected = {w for w in weight_tuples(sizes) if predicate(w)}
    assert expected == missing, (sizes, next(iter(missing ^ expected), None))


def catalogue(r):
    rows = []
    for flag in range(1, 1 << (r + 1)):
        f = {i for i in range(r + 1) if flag & (1 << i)}
        if f != {r - i for i in f} or any(i + 1 in f for i in f):
            continue
        k = verdict(r, by_weight(r, f))
        assert k["is_knot"]
        _, missing, count = physical_table(r, f, [(0, 0)])
        equal, opposite = input_sections(r, f)
        assert bool(missing) == bool(equal and opposite)
        rows.append(dict(missing_weights=sorted(f), primitive_knot=k["is_knot"],
                         equal_section=equal, opposite_section=opposite,
                         missing_after_first_write=count))
    return rows


def near_constant(r, f):
    m = r - 2
    schedules = [[(0, 0)], [(0, 0), (0, 0)], [(0, 0), (0, 1)],
                 [(0, 0), (0, 1), (2, 2)]]
    rows = []
    for case, schedule in enumerate(schedules):
        sizes, missing, count = physical_table(r, f, schedule)
        def predicted(w):
            const = [t in (0, size) for size, t in zip(sizes, w)]
            near = [t in (1, size - 1) for size, t in zip(sizes, w)]
            if case == 0:
                return (const[0] and near[1]) or (near[0] and const[1])
            if case == 1:
                return all(const)
            if case == 2:
                return const[0] and const[1] and (const[2] if w[0] == w[1] else near[2])
            return all(const) and w[0] != w[1]
        verify_table(sizes, missing, predicted)
        got = candidates(sizes, missing, r, f)
        direct = [ij for ij in pair_classes(sizes) if physical_table(r, f, schedule + [ij])[1]]
        assert got == direct
        assert got == [[(0, 0), (0, 1), (1, 1)], [], [(2, 2)], []][case]
        rows.append(dict(schedule=schedule, group_sizes=sizes, missing_words=count,
                         offered_pair_classes=got, projected_trials=len(pair_classes(sizes))))
    return rows


def central_cases(r):
    q = r - 2
    f = {r // 2 - 1, r // 2 + 1}
    first = [(0, 0)]
    cross = first + [(0, 1)]
    # Each named tuple is a plain set or its two odd groups.
    cases = [
        (first, [(0,), (1,)], []),
        (cross, [(0, 1), (2,)], []),
        (cross + [(0, 0)], [(0, 1), (2,)], [(3,)]),
        (cross + [(0, 1)], [(2,), (3,)], [(0,), (1,)]),
        (cross + [(0, 2)], [(1, 2), (3,)], [(0,)]),
        (cross + [(2, 2)], [(0, 1), (2,), (3,)], []),
        (cross + [(2, 2), (2, 3)], [(2, 3), (4,)], [(0, 1)]),
    ]
    if q in (4, 6):
        within_count = (q - 2) // 2
        released_pair = first + [(0, 0)] * within_count + [(1, 2)]
        youngest = len(released_pair)
        outside = [(0,), *((i,) for i in range(3, youngest))]
        cases.append((released_pair, [(1, 2), (youngest,)], outside))
    rows = []
    for schedule, continuing, outside in cases:
        sizes, missing, count = physical_table(r, f, schedule)
        def predicted(w):
            spins = [2 * t - size for t, size in zip(w, sizes)]
            if any(abs(spins[i]) != 1 for g in continuing + outside if len(g) == 2 for i in g):
                return False
            if any(sum(spins[i] for i in g) != 0 for g in outside):
                return False
            amounts = [abs(sum(spins[i] for i in g)) for g in continuing]
            return amounts.count(2) == 1 and amounts.count(0) == len(amounts) - 1
        verify_table(sizes, missing, predicted)
        if r >= 8:
            assert physical_table(r, f | {0, r}, schedule)[1] == missing
        got = candidates(sizes, missing, r, f)
        menus = [tuple(i for g in continuing for i in g), *outside]
        expected = [ij for ij in pair_classes(sizes) if any(all(i in g for i in ij) for g in menus)]
        assert got == expected
        rows.append(dict(schedule=schedule, group_sizes=sizes, missing_words=count,
                         mutually_eligible_groups=menus))
    assert sum(rows[6]['group_sizes'][:2]) == 2 * (q - 1)
    return rows


def separate_pair(r, f):
    rows = []
    for seed_name, seed_f in [('equal', {0, 2}), ('opposite', {1})]:
        first = [(0, 0)]
        seed = (2, seed_f)
        sizes, h, count = physical_table(r, f, first, seed)
        next_move = physical_table(r, f, first + [(1, 1)], seed)
        second_count = next_move[2]
        across_count = physical_table(r, f, first + [(1, 1), (1, 2)], seed)[2]
        rows.append(dict(separated_input=seed_name, first_missing_words=count,
                         weights_of_first_issue=sorted(t[1] for t in h),
                         second_missing_words=second_count,
                         cross_trial_missing_words=across_count))
    return rows


def mixed_groups(m):
    """Verify the needed two-group change at all sizes used in the witness orders."""
    tested = 0
    for a, b in itertools.product(range(3, m + 1), repeat=2):
        for h, s, t, u in itertools.product(range(2), range(a), range(b), range(m + 1)):
            # s,t count ones in the two remainders. Any other unchanged words are fixed.
            possible = False
            for x, y in itertools.product(range(2), repeat=2):
                old_missing = 0 < s + x < a and 0 < t + y < b and (s + x + t + y) % 2 == h
                new_missing = 0 < u + x + y < m + 2 and (u + x + y) % 2 == 0
                if not old_missing and not new_missing:
                    possible = True
            predicted = 0 < s < a - 1 and 0 < t < b - 1 and 0 < u < m and (s + t + u) % 2 != h
            assert predicted == (not possible), (a, b, h, s, t, u)
            tested += 1
    return tested


def canonical_projection(r, f, schedule, initial=None):
    sizes, missing_weights, count = physical_table(r, f, schedule, initial)
    stops = list(itertools.accumulate(sizes, initial=0))
    width = sum(sizes)
    missing_words = []
    for word in itertools.product(range(2), repeat=width):
        weights = tuple(sum(word[a:b]) for a, b in zip(stops, stops[1:]))
        if weights in missing_weights:
            missing_words.append(word)
    assert len(missing_words) == count
    reply = verdict(width, missing_words)
    assert reply['is_knot'] == bool(count) and reply['loss_on_erasure'] and reply['coexistence']
    return dict(living_width=width, missing_words=count, verdict=reply)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--pilot', action='store_true')
    parser.add_argument('--canonical-projections', action='store_true')
    args = parser.parse_args()
    if args.pilot:
        r, f = 7, {0, 2, 5, 7}
        print(json.dumps(dict(near_seven=near_constant(r, f), mixed_six=mixed_groups(6))))
        return
    if args.canonical_projections:
        two_issues = [(0, 0), (1, 1)]
        pair = (2, {1})
        rows = {
            'seven, first meeting': canonical_projection(7, {0, 2, 5, 7}, [(0, 0)]),
            'eight central, two issues of opposite pair': canonical_projection(8, {3, 5}, two_issues, pair),
            'eight central, proposed cross': canonical_projection(8, {3, 5}, two_issues + [(1, 2)], pair),
            'eight odd plus constants, two issues of opposite pair': canonical_projection(8, {2, 4, 6}, two_issues, pair),
        }
        print(json.dumps(rows, indent=2))
        return
    out = dict(catalogue={r: catalogue(r) for r in (7, 8)},
               near_seven=near_constant(7, {0, 2, 5, 7}),
               near_eight=near_constant(8, {0, 2, 6, 8}),
               central={r: central_cases(r) for r in (6, 8, 10)},
               separate_pair={}, mixed_crosses={m: mixed_groups(m) for m in (6, 8)})
    for r, f in [(6, {2, 4}), (7, {0, 2, 5, 7}), (8, {0, 2, 6, 8}),
                 (8, {3, 5}), (8, {0, 3, 5, 8}), (8, {2, 4, 6}),
                 (8, {0, 2, 4, 6, 8}), (10, {2, 4, 6, 8})]:
        out['separate_pair'][f'{r} missing {sorted(f)}'] = separate_pair(r, f)
    print(json.dumps(out, indent=2))


if __name__ == '__main__':
    main()
