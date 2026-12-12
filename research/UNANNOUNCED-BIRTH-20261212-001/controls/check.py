"""Independent tests on physical records used by the two arguments."""

import argparse
from collections import Counter
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, product
import json
from pathlib import Path

source = Path(__file__).resolve().parents[2] / 'CHOOSING-PARTNERS-20261212-001/replay/check.py'
spec = spec_from_file_location("prior", source)
old = module_from_spec(spec)
spec.loader.exec_module(old)


def add(tape, pair):
    return old.advance(tape, pair, "control")


def across(tape, x, y):
    assert set(x).isdisjoint(y) and set(x) | set(y) <= tape.live
    direct = tape.projection((x[0], y[0]))[1] != 1
    assert direct == old.groups_can_meet(tape, x, y)
    return len(x) * len(y) * direct


def fresh_weights(tape, group):
    return sorted({sum(w) for w in old.WRITER.missing_words(tape, group)})


def first_slot(seven, f, g, pilot):
    # Keep both physical doubles distinct even when their exchange is a symmetry.
    a = tuple(seven.roster[3][2:])
    groups = [tuple(sorted(set(row) & seven.live)) for row in seven.roster[1:]]
    assert tuple(map(len, groups)) == (3, 5, 6, 6, 6, 6)
    assert groups[2] == a and groups[-2:] == [f, g]
    assert seven.offers(seven.live) == set(combinations(sorted(seven.live), 2))
    totals = {3: Counter(), 6: Counter()}
    cases = []
    for i, left in enumerate(groups, 1):
        for j, right in enumerate(groups, 1):
            if i > j or (pilot and (i, j) != (3, 6)):
                continue
            literal = list(combinations(left, 2) if i == j else product(left, right))
            t = seven.copy()
            add(t, literal[0])
            fields = {}
            for chosen, other, k in ((3, 6, a), (6, 3, g)):
                remaining = [tuple(sorted(set(z) & t.live)) for z in (f, k)]
                count = across(t, *remaining)
                expected = i == j or other not in (i, j)
                assert bool(count) == expected, (i, j, chosen, count)
                totals[chosen]['available' if count else 'barred'] += len(literal)
                fields[chosen] = count
            cases.append(dict(suppliers=[i, j], size=len(literal), available_crosses=fields))
    if not pilot:
        assert all(ct == Counter(available=340, barred=156) for ct in totals.values())
    return dict(named_counts=totals, classes_with_doubles_distinguished=cases)


def return_three(source, r, t):
    assert across(source, r, t) == 0
    counts = []
    for one, two in ((t, r), (r, t)):
        tape = source.copy()
        add(tape, one[:2])
        v = add(tape, two[:2])
        w = add(tape, two[2:4])
        assert across(tape, v, w) == 36
        # Realize the newly allowed cross and check the next projected binding.
        add(tape, (v[0], w[0]))
        counts.append(dict(doubled_twice=two, possible_weights=fresh_weights(source, two),
                           meeting_offers=36, next_cross_K1_K2_K3=tape.stages[-1]['K1_K2_K3']))
    return counts


def ordinary_controls(seven, f, g, pilot):
    t = seven.copy()
    u, v, i, j, last = [add(t, p) for p in old.plan(t, f, g, crosses=True)]
    assert across(t, j, last) == 0
    assert fresh_weights(t, last) == [2, 4]
    out = {'ordinary_refusal': return_three(t, j, last)}
    if pilot:
        return out
    grown = t.copy()
    l = add(grown, j[:2])
    m = add(grown, last[:2])
    assert fresh_weights(grown, l) == fresh_weights(grown, m) == [1, 2, 3, 4, 5]
    assert across(grown, l, j[2:]) == across(grown, m, last[2:]) == 24
    out['refusal_inside_larger_parts'] = return_three(grown, l, m)
    # Adviser control. Start at the apparent ordinary completion. Both I and
    # J descend from U. V is untouched. The two physical choices can exchange.
    for earlier in (i, j):
        branch = t.copy()
        r = add(branch, (earlier[0], v[0]))
        s = add(branch, last[:2])
        assert across(branch, r, s) == 0
        assert 1 in fresh_weights(branch, r)
        outputs = [add(branch, step) for step in old.plan(branch, r, s, crosses=False)]
        assert across(branch, *outputs[-2:]) == 36
    out['after_matching_fifth_with_supplied_roles'] = dict(further_births=7, alternatives=2,
                                                          refusal=0, meeting=36)
    return out


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--pilot', action='store_true')
    pilot = parser.parse_args().pilot
    (_, tape), (f, g) = old.union_initial()
    output = dict(first=first_slot(tape, f, g, pilot), controls=ordinary_controls(tape, f, g, pilot))
    print(json.dumps(output, indent=2))
