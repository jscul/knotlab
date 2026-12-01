"""Check the target catalogue, stored assignments and projected search independently.

The search is over roles, as in the study. Outside roles are anonymous.
The constraints do not specify the roster or reconstruct a growth history.
"""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
from time import perf_counter

import z3


STUDY = Path(__file__).resolve().parent.parent
RESEARCH = STUDY.parent
ARCHIVE = STUDY / 'out' / 'targets2.json'
CROSSINGS_16 = ((0, 2, 4), (0, 3, 5), (1, 2, 5), (1, 3, 4))
CROSSINGS_LARGE = tuple(
    (i, 3 + i, 6 + (i + shift) % 3) for shift in (0, 1) for i in range(3)
)
FOUR_LAW_SELECTORS = tuple(s for s in product(range(2), repeat=3) if sum(s) % 2 == 0)


def read_json(path):
    return json.loads(path.read_bytes())


def target_laws():
    targets = {}
    archived_layouts = read_json(RESEARCH / 'LAY-TWO-20261201-001/out/binding16.json')
    layout_laws = {row['layout']: row['laws'] for row in archived_layouts}
    assert len(layout_laws) == len(archived_layouts) == 16
    for digits in product(range(2), repeat=4):
        first_use = set()
        laws = []
        for crossing, private in zip(CROSSINGS_16, digits, strict=True):
            private_members = [3 * b + (2 if b in first_use else 1) for b in crossing]
            first_use.update(crossing)
            available = tuple(zip((3 * b for b in crossing), private_members, strict=True))
            selectors = sorted(FOUR_LAW_SELECTORS if not private else
                               tuple(tuple(1 - bit for bit in s) for s in FOUR_LAW_SELECTORS))
            laws.extend(tuple(members[bit] for members, bit in zip(available, s, strict=True))
                        for s in selectors)
        layout = ''.join(map(str, digits))
        assert laws == [tuple(law) for law in layout_laws[layout]]
        targets['L16-' + layout] = tuple(laws)

    # These three records give the raw laws in their deposited order.
    tower = RESEARCH / 'TWO-STACK-20261130-001'
    for name, path, field in (
        ('C24', tower / 'out/four.json', 'knots'),
        ('C27', tower / 'referee-R1/three_carrier.json', 'laws'),
        ('C36', tower / 'out/six.json', 'knots'),
    ):
        targets[name] = tuple(map(tuple, read_json(path)[field]))
    return targets


def holders_of(laws):
    assert all(len(law) == len(set(law)) == 3 for law in laws)
    assert len({frozenset(law) for law in laws}) == len(laws)
    holders = defaultdict(list)
    for k, law in enumerate(laws):
        for distinction in law:
            holders[distinction].append(k)
    return dict(sorted(holders.items()))


def key(row):
    return tuple(row[field] for field in ('stage', 'law', 'mode', 'floor', 'census'))


def key_name(row):
    return ':'.join(map(str, key(row)))


def numerical_check(laws, row):
    """Check a complete saved assignment without calling the search solver."""
    rounds = row['rounds_of']
    roles = {tuple(map(int, label.split(':'))): role for label, role in row['roles'].items()}
    outside = {int(d): tuple(flags) for d, flags in row['outside'].items()}
    inside_gives = [tuple(map(int, text.split(':'))) for text in row['given']]
    outside_gives = [tuple(map(int, text.split(':'))) for text in row['given_outside']]
    whole = row['mode'] == 'whole'
    floor = int(row['floor'] == 'FLOOR1')
    index = range(len(laws))
    H = holders_of(laws)
    expected_roles = {(k, d) for d, held in H.items() for k in held}
    assert len(rounds) == len(laws) and all(type(r) is int and r >= 0 for r in rounds)
    assert set(roles) == expected_roles and set(roles.values()) <= {1, 2, 3}
    assert set(outside) == set(H)
    assert all(len(flags) == 2 and all(type(flag) is bool for flag in flags)
               for flags in outside.values())
    assert not whole or (not any(any(flags) for flags in outside.values()) and not outside_gives)
    assert row['law'] == 'short' or not (inside_gives or outside_gives)
    assert all((k, d) in roles and (w, d) in roles and k != w for k, d, w in inside_gives)
    assert all((k, d) in roles for k, d in outside_gives)
    givers = {(k, d): w for k, d, w in inside_gives}
    givers.update({(k, d): None for k, d in outside_gives})
    assert len(givers) == len(inside_gives) + len(outside_gives)
    assert len(set((d, w, rounds[k]) for k, d, w in inside_gives)) == len(inside_gives)

    first = {}
    second = {}
    for d, held in H.items():
        for role, who in ((1, first), (2, second)):
            local = [k for k in held if roles[k, d] == role]
            assert len(local) + outside[d][role - 1] == 1
            who[d] = local[0] if local else None
        origin, receiver = first[d], second[d]
        if origin is not None and receiver is not None:
            assert (rounds[origin] == rounds[receiver] == 0 or
                    rounds[receiver] == rounds[origin] + 1)
        for k in held:
            if roles[k, d] != 3:
                continue
            if receiver is not None:
                assert rounds[k] > rounds[receiver]
            elif origin is not None and rounds[origin] > 0:
                assert rounds[k] >= rounds[origin] + 2

    starts = [k for k in index if rounds[k] == 0]
    assert row['start_knots'] == len(starts)
    assert row['outside_roles'] == sum(sum(flags) for flags in outside.values()) + len(outside_gives)
    if row['census']:
        assert len(starts) <= 5
        for k in starts:
            assert sum(first[d] == k and second[d] is not None and rounds[second[d]] > 0
                       for d in laws[k]) <= 2
        assert all(len(set(laws[k]) & set(laws[w])) <= 2 for k, w in combinations(starts, 2))
        if whole:
            assert len({d for k in starts for d in laws[k]}) <= 12

    rule_takes = 0
    parents_by_birth = []
    for k in index:
        held = laws[k]
        if rounds[k] == 0:
            assert all(roles[k, d] in (1, 2) and (k, d) not in givers for d in held)
            continue
        loose = [d for d in held if roles[k, d] == 2]
        given = [d for d in held if (k, d) in givers]
        takes = {d for d in held if roles[k, d] == 3 and d not in given}
        assert all(roles[k, d] == 3 for d in given)
        supplies = [first[d] for d in loose] + [givers[k, d] for d in given]
        parents = {w for w in supplies if w is not None}
        assert len(parents) == len(supplies) - supplies.count(None)
        assert supplies and (len(supplies) > 1 or len(loose) == 1)
        assert all(rounds[w] == rounds[k] - 1 for w in parents)
        assert len(takes) <= 1 and all(d not in laws[w] for d in takes for w in parents)
        assert sum(roles[k, d] == 1 for d in held) == max(3 - len(supplies) - len(takes), floor)
        for d in given:
            giver = givers[k, d]
            assert all(d not in laws[w] for w in parents - {giver})
            if giver is not None:
                assert any(first[y] == giver and (second[y] is None or rounds[second[y]] > 0)
                           for y in laws[giver])
        if whole:
            candidates = set()
            for d, receiver in second.items():
                if rounds[receiver] >= rounds[k] or any(d in laws[w] for w in parents):
                    continue
                if any(rounds[h] < rounds[k] and all(h != w and set(laws[h]) & set(laws[w])
                                                    for w in parents) for h in H[d]):
                    candidates.add(d)
            assert takes <= candidates and bool(takes) == bool(candidates)
        rule_takes += len(takes)
        parents_by_birth.append(len(supplies))
    return {
        'start_knots': len(starts),
        'maximum_round': max(rounds),
        'known_givers': len(inside_gives),
        'outside_givers': len(outside_gives),
        'outside_holder_roles': sum(sum(flags) for flags in outside.values()),
        'rule_takes': rule_takes,
        'parents_per_birth': dict(sorted(Counter(parents_by_birth).items())),
    }


def exactly_one(options):
    return z3.PbEq([(option, 1) for option in options], 1)


def projected_search(laws, row, timeout):
    """Construct a fresh Boolean-role and difference-inequality encoding."""
    H = holders_of(laws)
    supports = list(map(set, laws))
    n = len(laws)
    knots = range(n)
    uses = [(k, d) for k in knots for d in laws[k]]
    s = z3.Solver()
    s.set(timeout=timeout)
    age = [z3.Int(f'age_{k}') for k in knots]
    start = [a == 0 for a in age]
    whole = row['mode'] == 'whole'
    short = row['law'] == 'short'
    false = z3.BoolVal(False)
    first = {(k, d): z3.Bool(f'origin_{k}_{d}') for k, d in uses}
    second = {(k, d): z3.Bool(f'loose_{k}_{d}') for k, d in uses}
    old = {use: z3.Not(z3.Or(first[use], second[use])) for use in uses}
    outside_first = {d: false if whole else z3.Bool(f'outside_origin_{d}') for d in H}
    outside_second = {d: false if whole else z3.Bool(f'outside_loose_{d}') for d in H}
    give = {(k, d, parent): z3.Bool(f'given_{k}_{d}_{parent}')
            for k, d in uses if short for parent in H[d] if parent != k}
    external_give = {(k, d): z3.Bool(f'outside_giver_{k}_{d}') if short and not whole else false
                     for k, d in uses}
    s.add(*(a >= 0 for a in age))
    for k, d in uses:
        s.add(z3.Not(z3.And(first[k, d], second[k, d])))
        s.add(z3.Implies(old[k, d], z3.Not(start[k])))
    for d, holders in H.items():
        s.add(exactly_one([first[k, d] for k in holders] + [outside_first[d]]))
        s.add(exactly_one([second[k, d] for k in holders] + [outside_second[d]]))
        for a, b in product(holders, repeat=2):
            if a == b:
                continue
            s.add(z3.Implies(z3.And(first[a, d], second[b, d]),
                             z3.Or(z3.And(start[a], start[b]), age[b] - age[a] == 1)))
            s.add(z3.Implies(z3.And(second[a, d], old[b, d]), age[b] > age[a]))
            s.add(z3.Implies(z3.And(first[a, d], old[b, d], outside_second[d], z3.Not(start[a])),
                             age[b] - age[a] >= 2))

    spent_loose = {(k, d): z3.And(first[k, d], z3.Or(*(
        z3.And(second[w, d], z3.Not(start[w])) for w in H[d] if w != k))) for k, d in uses}
    live = [z3.Or(*(z3.Or(spent_loose[k, d], z3.And(first[k, d], outside_second[d]))
                     for d in laws[k])) for k in knots]
    got = {}
    met_take = {}
    parent = {}
    for k in knots:
        by_parent = defaultdict(list)
        for d in laws[k]:
            givers = [external_give[k, d]]
            for w in H[d]:
                if w == k:
                    continue
                by_parent[w].append(z3.And(first[w, d], second[k, d]))
                if (k, d, w) in give:
                    givers.append(give[k, d, w])
                    by_parent[w].append(give[k, d, w])
            got[k, d] = z3.Or(*givers)
            if len(givers) > 1:
                s.add(z3.AtMost(*givers, 1))
            s.add(z3.Implies(got[k, d], old[k, d]))
            met_take[k, d] = z3.And(old[k, d], z3.Not(got[k, d]))
        for w, receipts in by_parent.items():
            parent[k, w] = z3.Or(*receipts)
            s.add(z3.Implies(z3.Not(start[k]), z3.AtMost(*receipts, 1)))
        takes = [met_take[k, d] for d in laws[k]]
        positive = [second[k, d] for d in laws[k]]
        given = [got[k, d] for d in laws[k]]
        s.add(z3.AtMost(*takes, 1))
        # A completed birth has at least one parent. A sole parent deals loose.
        s.add(z3.Implies(z3.Not(start[k]), z3.Or(z3.Or(*positive), z3.AtLeast(*given, 2))))
        # The three occurrences already partition into fresh, loose, given, and MET.
        if row['floor'] == 'FLOOR1':
            s.add(z3.Implies(z3.Not(start[k]), z3.Or(*(first[k, d] for d in laws[k]))))

    for (k, d, w), given in give.items():
        s.add(z3.Implies(given, z3.And(age[k] - age[w] == 1, live[w])))
        for other in H[d]:
            if other not in (k, w):
                s.add(z3.Implies(given, z3.Not(parent[k, other])))
    for d, holders in H.items():
        if short:
            for w in holders:
                s.add(z3.AtMost(*(give[k, d, w] for k in holders if k != w), 1))
        for k in knots:
            holds_at_parent = z3.Or(*(parent[k, w] for w in holders if (k, w) in parent))
            if d in supports[k]:
                s.add(z3.Implies(z3.Or(met_take[k, d], external_give[k, d]), z3.Not(holds_at_parent)))
            if not whole:
                continue
            prior_pair = z3.Or(*(z3.And(second[w, d], age[w] < age[k]) for w in holders if w != k))
            witnesses = []
            for w in holders:
                if w == k:
                    continue
                missing = [p for p in knots if (k, p) in parent and
                           (p == w or not supports[p] & supports[w])]
                witnesses.append(z3.And(age[w] < age[k], *(z3.Not(parent[k, p]) for p in missing)))
            eligible = z3.And(prior_pair, z3.Not(holds_at_parent), z3.Or(*witnesses))
            if d in supports[k]:
                s.add(z3.Implies(met_take[k, d], eligible))
            took_any = z3.Or(*(met_take[k, t] for t in laws[k]))
            s.add(z3.Implies(z3.And(z3.Not(start[k]), eligible), took_any))

    if row['census']:
        s.add(z3.AtMost(*start, 5))
        for k in knots:
            s.add(z3.Implies(start[k], z3.AtMost(*(spent_loose[k, d] for d in laws[k]), 2)))
        for a, b in combinations(knots, 2):
            if len(supports[a] & supports[b]) > 2:
                s.add(z3.Not(z3.And(start[a], start[b])))
        if whole:
            s.add(z3.AtMost(*(z3.Or(*(start[k] for k in held)) for held in H.values()), 12))

    return s, age, first, second, outside_first, outside_second, give, external_give


def independent_status(laws, row, timeout):
    begin = perf_counter()
    s, age, first, second, outside_first, outside_second, give, external_give = projected_search(laws, row, timeout)
    result = s.check()
    elapsed = perf_counter() - begin
    details = {'independent_result': str(result), 'elapsed_seconds': round(elapsed, 4)}
    if result == z3.unknown:
        details['unknown_reason'] = s.reason_unknown()
    if result != z3.sat:
        return details
    m = s.model()

    def yes(clause):
        return z3.is_true(m.eval(clause, model_completion=True))

    rounds = [m.eval(a).as_long() for a in age]
    roles = {f'{k}:{d}': 1 if yes(first[k, d]) else 2 if yes(second[k, d]) else 3 for k, d in first}
    outside = {str(d): [yes(outside_first[d]), yes(outside_second[d])] for d in outside_first}
    given = [f'{k}:{d}:{w}' for (k, d, w), v in give.items() if yes(v)]
    given_outside = [f'{k}:{d}' for (k, d), v in external_give.items() if yes(v)]
    certificate = {
        **row,
        'rounds_of': rounds,
        'roles': roles,
        'outside': outside,
        'given': given,
        'given_outside': given_outside,
        'start_knots': rounds.count(0),
        'outside_roles': sum(sum(flags) for flags in outside.values()) + len(given_outside),
    }
    details['independent_certificate'] = numerical_check(laws, certificate)
    return details


def nonvacuity(laws, name, timeout):
    """Check the upper allowed words, top image, and all single-law deletions."""
    H = holders_of(laws)
    expected_laws = 16 if name.startswith('L16-') else int(name[1:])
    assert len(laws) == expected_laws
    held_blocks = 6 if name.startswith('L16-') else 9
    assert set(H) == set(range(3 * held_blocks))
    crossings = CROSSINGS_16 if held_blocks == 6 else CROSSINGS_LARGE
    assert all(tuple(d // 3 for d in law) in crossings for law in laws)
    raw = [z3.Bool(f'raw_{d}') for d in H]
    lower = [z3.AtLeast(*raw[3 * b:3 * b + 3], 2) for b in range(held_blocks)]
    if held_blocks == 6:
        free = [z3.Bool(f'free_majority_{i}') for i in range(3)]
        groups = [(lower[2 * i], lower[2 * i + 1], free[i]) for i in range(3)]
    else:
        groups = [lower[3 * i:3 * i + 3] for i in range(3)]
    top = [z3.AtLeast(*group, 2) for group in groups]

    def nae(bits):
        return z3.And(z3.Or(*bits), z3.Or(*(z3.Not(bit) for bit in bits)))

    upper = [nae([lower[b] for b in blocks]) for blocks in crossings]
    controls = [z3.Bool(f'activate_{k}') for k in range(len(laws))]
    s = z3.Solver()
    s.set(timeout=timeout)
    for control, law in zip(controls, laws, strict=True):
        s.add(z3.Implies(control, nae([raw[d] for d in law])))
    no_bad_lower_word = str(s.check(*controls, z3.Not(z3.And(*upper))))
    no_equal_top = str(s.check(*controls, z3.Not(nae(top))))
    allowed = sum(all(0 < sum(word[b] for b in crossing) < 3 for crossing in crossings)
                  for word in product(range(2), repeat=held_blocks))
    # Any allowed upper word is realized by making every held block constant.
    # Any unequal top word is realized by making each top group constant.
    deletions = Counter(str(s.check(*(controls[:k] + [z3.Not(controls[k])] + controls[k + 1:]),
                                    *(z3.Not(t) for t in top)))
                        for k in range(len(laws)))
    return {
        'law_count': len(laws),
        'distinction_count': len(H),
        'distinctions_by_holder_count': dict(sorted(Counter(map(len, H.values())).items())),
        'upper_words_realized_by_constant_blocks': allowed,
        'try_to_escape_upper_relation': no_bad_lower_word,
        'try_to_escape_top_relation': no_equal_top,
        'deletion_tests_requiring_equal_top': dict(deletions),
        'floor1_proof_applies': min(map(len, H.values())) >= 2 and max(map(len, H.values())) > 2,
    }


def run(args):
    all_targets = target_laws()
    raw = read_json(ARCHIVE)
    declared = set(product(all_targets, ('short', 'one'), ('out', 'whole'), ('FLOOR0', 'FLOOR1'), (True, False)))
    assert len(raw) == len(declared) and set(map(key, raw)) == declared
    assert all(row['result'] in ('sat', 'unsat') for row in raw)
    predecessor_rows = read_json(RESEARCH / 'LAY-TWO-20261201-001/out/targets.json')
    expected = {(r['stage'], 'one', r['mode'], r['floor'], r['census starts']): r['result']
                for r in predecessor_rows}
    predecessors = {key(row): row['result'] for row in raw if row['law'] == 'one'}
    assert len(predecessors) == len(predecessor_rows) == 152 and predecessors == expected

    pilot_targets = {'L16-0000', 'L16-1000', 'C24', 'C27', 'C36'}
    pilot_cases = {('short', 'out', 'FLOOR0', True), ('short', 'whole', 'FLOOR0', False),
                   ('one', 'out', 'FLOOR0', False), ('short', 'out', 'FLOOR1', False)}
    cases = [row for row in raw if not args.pilot or
             (row['stage'] in pilot_targets and key(row)[1:] in pilot_cases)]
    certainly = len(cases) if args.limit is None else min(args.limit, len(cases))
    cases = cases[:certainly]
    chosen = {row['stage'] for row in cases}
    timeout = args.timeout * 1000
    shapes = {name: nonvacuity(laws, name, timeout)
              for name, laws in all_targets.items() if name in chosen}
    assert all(shape['floor1_proof_applies'] for shape in shapes.values())
    independent = []
    recorded = []
    for row in cases:
        laws = all_targets[row['stage']]
        entry = {field: row[field] for field in ('stage', 'law', 'mode', 'floor', 'census')}
        entry['stored_result'] = row['result']
        if row['result'] == 'sat':
            entry['stored_certificate'] = numerical_check(laws, row)
        if row['floor'] == 'FLOOR1':
            entry['structural_verdict'] = 'unsat'
        recorded.append(entry)
        checked = independent_status(laws, row, timeout)
        independent.append({**entry, **checked})

    result = {
        'archive_sha256': sha256(ARCHIVE.read_bytes()).hexdigest(),
        'unique_archive_cells': len(declared),
        'one_take_archive_cells_matching_predecessor': len(predecessors),
        'tested_cells': len(independent),
        'untested_cells': len(declared) - len(independent),
        'stored_certificates_validated': sum('stored_certificate' in entry for entry in recorded),
        'independent_certificate_count': sum('independent_certificate' in entry for entry in independent),
        'independent_status_counts': dict(Counter(row['independent_result'] for row in independent)),
        'unresolved_cells': [key_name(row) for row in independent if row['independent_result'] == 'unknown'],
        'status_discrepancies': [key_name(row) for row in independent
                                 if row['independent_result'] != 'unknown' and
                                 row['independent_result'] != row['stored_result']],
        'floor1_argument': (
            'A target with some distinction held at least three times cannot consist wholly of starts. '
            'A latest target birth has at least one fresh distinction under FLOOR1. '
            'No other target knot in its round or an earlier round can hold that fresh distinction. '
            'Every distinction of each checked target has at least two target holders.'
        ),
        'target_checks': shapes,
        'cases': independent,
    }
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--timeout', type=int, default=6, help='seconds per solver query')
    parser.add_argument('--pilot', action='store_true')
    parser.add_argument('--limit', type=int)
    parser.add_argument('--out', type=Path)
    args = parser.parse_args()
    start = perf_counter()
    result = run(args)
    result['elapsed_seconds'] = round(perf_counter() - start, 4)
    if args.out:
        args.out.write_text(json.dumps(result, indent=2) + '\n')
        result = {field: val for field, val in result.items() if field not in ('target_checks', 'cases')}
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
