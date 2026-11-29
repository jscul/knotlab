"""Check two small failures of the unrestricted cheapest-path bound."""

from functools import cache
from itertools import product
import json
from math import comb
from pathlib import Path

from pattern_checks import (
    PackedStates,
    Pattern,
    grow_component,
    indexes,
    paths_meeting_members,
    scan,
)


def complete_three_by_three():
    """Knots 0–2 each share with knots 3–5. Members 6 and 7 hold one meeting each."""
    return tuple(product(range(3), range(3, 6))) + ((0, 6), (1, 7))


def loose_at(k, outside, quantity):
    return ((k, outside),) * quantity


def full_nae_table(pattern, tables):
    rows = tables.all_rows
    for at in pattern.incidence():
        rows &= tables.one_knot(at)
    return rows


def paths_and_rests(pattern):
    adj = pattern.adjacency(pattern.all_distinctions)
    places = [at.bit_count() for at in pattern.incidence()]
    paths = list(paths_meeting_members(adj, places, 6, 7))
    cheapest = min(cost for cost, _ in paths)
    checks = []
    for cost, path in sorted(paths):
        if cost == cheapest:
            rest = pattern.all_knots ^ sum(1 << k for k in path)
            outside_part = grow_component(adj, rest, 1 << pattern.real_knots)
            checks.append({'knots': path, 'knots in the rest missing the outside': list(indexes(rest ^ outside_part))})
    assert cheapest == 5 and len(checks) == 3
    assert all(path['knots in the rest missing the outside'] for path in checks)
    return {'W': cheapest, 'cheapest paths': checks}


def search_reduced_truth_tables():
    """Test all relevant projections up to size seven after removing knot 8's rule."""
    core = complete_three_by_three()
    reduced = Pattern(8, core + loose_at(6, 8, 3) + loose_at(7, 8, 3))
    tables = PackedStates(len(reduced.holders))
    rows = full_nae_table(reduced, tables)
    lower = (1 << len(core)) - 1
    groups = [7 << len(core), 7 << (len(core) + 3)]
    at_u, at_v = reduced.incidence()[6:]

    def representative(core_fixed, loose_sizes):
        fixed = core_fixed
        for size, group in zip(loose_sizes, groups):
            fixed |= ((1 << size) - 1) * (group & -group)
        return fixed

    @cache
    def constrained(fixed):
        standard = representative(fixed & lower, [(fixed & group).bit_count() for group in groups])
        projection = tables.project(rows, tables.all_distinctions ^ standard)
        return projection.bit_count() != 1 << standard.bit_count()

    checked = checked_labeled = constrained_sets = 0
    for core_fixed in range(lower + 1):
        for sizes in product(range(4), repeat=2):
            fixed = representative(core_fixed, sizes)
            if fixed.bit_count() > 7 or not (fixed & at_u and fixed & at_v):
                continue
            checked += 1
            checked_labeled += comb(3, sizes[0]) * comb(3, sizes[1])
            if constrained(fixed):
                constrained_sets += 1
                assert any(constrained(fixed ^ (1 << i)) for i in indexes(fixed))
    return {'holders after dropping knot 8 and its loose distinctions': reduced.holders,
            'representatives of sets meeting both members up to size seven': checked,
            'sets represented': checked_labeled,
            'constrained representatives, all failing K2': constrained_sets,
            'allowed states in the reduced pattern': rows.bit_count()}


def main():
    core = complete_three_by_three()
    simple = Pattern(8, core + loose_at(6, 8, 2) + loose_at(7, 8, 2))
    record = {}
    simple_checks = scan(simple, record)
    assert record['undefined NAE minimum with finite W']['members'] == [6, 7]

    full = Pattern(9, core + ((6, 8), (7, 8)) + loose_at(6, 9, 2) + loose_at(7, 9, 2) + loose_at(8, 9, 6))
    tables = PackedStates(len(full.holders))
    rows = full_nae_table(full, tables)
    q = full.incidence()[8]
    projected = tables.project(rows, tables.all_distinctions ^ q)
    assert projected.bit_count() == 254
    assert all(tables.erase_one(projected, i).bit_count() == 128 for i in indexes(q))
    reduced_checks = search_reduced_truth_tables()

    output = {
        'members': [6, 7],
        'interpretation': 'A holder pair naming the outside records a loose distinction of the other holder.',
        'finite W with no NAE bond between the members': {
            'holders': simple.holders, 'outside': simple.real_knots, **paths_and_rests(simple),
            'B_NAE': None, 'full enumeration': dict(simple_checks),
        },
        'finite NAE minimum above W + 1': {
            'holders': full.holders, 'outside': full.real_knots, **paths_and_rests(full),
            'B_NAE': q.bit_count() - 1, 'distinctions of the certifying knot': list(indexes(q)),
            'allowed states of the full pattern': rows.bit_count(),
            'projected states of the certifying knot': projected.bit_count(),
            'projected states on forgetting one distinction of the certifying knot, each choice': 128,
            'why the reduced projection check suffices': (
                'Any set with at most seven distinctions holding a distinction of each member fixes at most five of '
                'the six loose distinctions of knot 8. A free one can satisfy knot 8 for any values of its other '
                'distinctions. Any fixed loose distinction of knot 8 therefore varies independently and cannot '
                'belong to a K1–K3 knot. The distinctions held by knots 6 and 8 or 7 and 8 then act as loose '
                'distinctions of the member in the reduced pattern.'
            ),
            'reduced projection check': reduced_checks,
        },
    }
    destination = Path(__file__).with_name('pattern_path_cases.json')
    destination.write_text(json.dumps(output, indent=2, sort_keys=True) + '\n')
    print('No NAE minimum in the first pattern. W + 1 = 6 and B_NAE = 7 in the second.')
    print(reduced_checks)


if __name__ == '__main__':
    main()
