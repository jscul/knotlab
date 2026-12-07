"""Read small literal rosters to check the local counts used in the step-ball proof."""

import argparse
import json
from collections import Counter, deque
from fractions import Fraction
from itertools import combinations
from pathlib import Path


SEED = ((0, 1, 2),)


def pair(x, y):
    return tuple(sorted((x, y)))


def counts(rows):
    held = Counter(p for row in rows for p in combinations(row, 2))
    incident = Counter(v for row in rows for v in row)
    single = {p for p, count in held.items() if count == 1}
    return incident, held, single


def menu(rows, incident, held, single, neighbors):
    new = len(incident)
    fresh = {(*p, new) for p in single}
    old = set()
    for triple in combinations(range(new), 3):
        if triple in rows:
            continue
        pairs = tuple(combinations(triple, 2))
        pegs = sorted(held[p] for p in pairs)
        if pegs == [0, 1, 1]:
            (missing,) = (p for p in pairs if not held[p])
            a, b = missing
            (x,) = set(triple) - set(missing)
            if incident[x] >= 3 and incident[x] % 2 and neighbors[a] & neighbors[b] == {x}:
                old.add(triple)
        elif pegs == [1, 1, 1]:
            if all(incident[x] >= 3 and incident[x] % 2
                   and {v for v in neighbors[x] if pair(x, v) in single} == set(triple) - {x}
                   for x in triple):
                old.add(triple)
    return fresh, old


def distances(neighbors, roots):
    reached = dict.fromkeys(roots, 0)
    waiting = deque(roots)
    while waiting:
        here = waiting.popleft()
        for there in neighbors[here]:
            if there not in reached:
                reached[there] = reached[here] + 1
                waiting.append(there)
    return reached


def inspect(rows, heights, levels, last_size):
    incident, held, single = counts(rows)
    n = len(single)
    u = sum(v == 1 for v in incident.values())
    four_w = 4*n + u
    neighbors = {x: set() for x in incident}
    for x, y in held:
        neighbors[x].add(y)
        neighbors[y].add(x)
    fresh, old = menu(rows, incident, held, single, neighbors)
    assert len(fresh) == n and len(old) <= n-u
    assert len(set(rows)) == len(rows)
    assert all(x < y < z for x, y, z in rows)
    assert all(tuple(sorted((x, y, z))) in rows
               for x, y in held for z in neighbors[x] & neighbors[y])
    assert all(sum(x in p for p in single) in (0, 2) for x in incident)
    assert all(all(p not in held for p in combinations(t, 2) if max(t) in p) for t in fresh)
    assert 2*len(incident) == len(rows) - 1 + n + 3
    distance = distances(neighbors, SEED[0])
    assert all(distance[x] <= heights[x] for x in incident)
    for cut in range(max(heights) + 1):
        high = {x for x in incident if heights[x] >= cut}
        assert sum(x in high and y in high for x, y in single) <= len(high)
    stat = levels.setdefault(len(rows), Counter())
    stat['histories'] += 1
    stat['fresh_slots'] += len(fresh)
    stat['old_slots'] += len(old)
    stat['maximum_route_length'] = max(stat['maximum_route_length'], max(heights))
    total_delta_n = total_delta_u = total_delta_4w = fresh_delta_u = 0
    for t in sorted(fresh | old):
        child = rows + (t,)
        ci, _, cs = counts(child)
        dn = len(cs) - n
        du = sum(v == 1 for v in ci.values()) - u
        if t in old:
            assert dn == -1 and -2 <= du <= 0
            stat['old_removing_two_ones'] += int(du == -2)
            child_heights = heights
        else:
            assert dn == 1 and -1 <= du <= 1
            fresh_delta_u += du
            x, y, _ = t
            child_heights = heights + (1 + min(heights[x], heights[y]),)
        total_delta_n += dn
        total_delta_u += du
        total_delta_4w += 4*len(cs) + sum(v == 1 for v in ci.values()) - four_w
        if len(rows) < last_size:
            inspect(child, child_heights, levels, last_size)
    assert total_delta_n == n - len(old) >= u
    assert fresh_delta_u == n - 2*u and total_delta_u >= n - 4*u
    assert 4*total_delta_n + total_delta_u == total_delta_4w >= n
    drift = Fraction(total_delta_4w, 4*(n + len(old)))
    assert drift >= Fraction(1, 8)
    stat['minimum_drift'] = min(drift, stat.get('minimum_drift', drift))


def chain_control(length):
    rows = tuple((i, i+1, i+2) for i in range(length))
    for size in range(1, length):
        incident, _, single = counts(rows[:size])
        x, y, new = rows[size]
        assert new == len(incident) and (x, y) in single
    incident, held, _ = counts(rows)
    neighbors = {x: set() for x in incident}
    for x, y in held:
        neighbors[x].add(y)
        neighbors[y].add(x)
    measured = distances(neighbors, (0,))
    assert measured == {x: (x+1)//2 for x in incident}
    return [sum(step <= r for step in measured.values()) for r in range((length+1)//2 + 1)]


def weighting_control():
    rows = (SEED[0], (0, 1, 3), (1, 2, 4), (0, 2, 5))
    incident, held, single = counts(rows)
    neighbors = {x: set() for x in incident}
    for x, y in held:
        neighbors[x].add(y)
        neighbors[y].add(x)
    fresh, old = menu(rows, incident, held, single, neighbors)
    assert len(fresh) == 6 and len(old) == 3
    single_before = sum(v == 1 for v in incident.values())
    changes = {}
    for t in fresh | old:
        after, _, single_after = counts(rows + (t,))
        changes[t] = len(single_after) - len(single) + Fraction(sum(v == 1 for v in after.values()) - single_before, 4)
    assert {changes[t] for t in fresh} == {1}
    assert {changes[t] for t in old} == {Fraction(-3, 2)}
    written = sum(changes.values()) / len(changes)
    paid = (sum(changes.values()) + sum(changes[t] for t in old)) / (len(changes) + len(old))
    assert written == Fraction(1, 6) and paid == Fraction(-1, 4) < Fraction(1, 8)
    return {'rows': rows, 'fresh': sorted(fresh), 'old': sorted(old),
            'drift_equal_written': str(written), 'drift_with_two_slots_for_each_old': str(paid)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--through', type=int, default=7)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    assert args.through >= 1
    levels = {}
    inspect(SEED, (0, 0, 0), levels, args.through)
    for stat in levels.values():
        stat['minimum_drift'] = str(stat['minimum_drift'])
    report = {
        'coverage': 'All ordered physical histories through the stated size, naming each fresh distinction in its birth position.',
        'checks': [
            'The full literal menu has one fresh slot per singly held pair and at most one old slot per eligible center.',
            'Every three pairwise co-knotted names form a written knot. Every nonzero number of singly held partners is two.',
            'Changes in N and U were obtained from recounts on every legal successor, including one size beyond the last enumerated menu.',
            'Summed changes meet the drift bounds and the conditional mean is at least one eighth.',
            'Actual seed-set distances never exceed the birth-route numbers.',
            'At every threshold, the count of selectable singly held pairs above threshold on both ends is at most the number of names above threshold. This proves the exponential weight inequality on each checked history for every base greater than one.'
        ],
        'levels_by_written_knots': levels,
        'weighting_control': weighting_control(),
        'one_sided_fresh_control': {
            'knots': 61,
            'size_of_balls_at_name_zero_from_radius_zero_on': chain_control(61),
            'infinite_extension': 'The explicit sequence (i,i+1,i+2) continues, and the radius-r ball has exactly 2r+1 names for every r.'
        }
    }
    result = json.dumps(report, indent=2) + '\n'
    if args.output:
        args.output.write_text(result)
    else:
        print(result, end='')


if __name__ == '__main__':
    main()
