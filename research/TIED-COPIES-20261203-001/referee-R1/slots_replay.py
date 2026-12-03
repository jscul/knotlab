"""Independent slot-colouring census and exact allowed-state projections."""

import argparse
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

from pysat.solvers import Solver


RAW = Path(__file__).resolve().parents[1] / 'out'
COVERS = {
    'P6': ((0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 3, 7), (1, 4, 8), (2, 5, 6)),
    'S6': ((0, 3, 6), (0, 3, 7), (1, 4, 6), (1, 4, 7), (2, 5, 6), (2, 5, 8)),
    'F5': ((0, 3, 6), (0, 4, 7), (0, 5, 8), (1, 3, 7), (2, 4, 6)),
    'C7': ((0, 3, 6), (0, 3, 7), (0, 4, 6), (1, 4, 7), (2, 4, 8), (2, 5, 7), (2, 5, 8)),
}
PATTERN_SOURCES = set()


def load(name):
    PATTERN_SOURCES.add(name)
    return json.loads((RAW / name).read_text())


def holders(knots):
    return set().union(*map(set, knots))


def divide(knots, selected):
    part, rest = [], []
    for index, knot in enumerate(knots):
        (part if selected & (1 << index) else rest).append(knot)
    return part, rest


def outside_constraints(part, rest):
    held = holders(part)
    return [set(knot) - held for knot in rest]


def colouring_holds(one, constraints):
    return all(slots & one and slots - one for slots in constraints)


def outside_colourings(part, rest):
    constraints = outside_constraints(part, rest)
    slots = sorted(set().union(*constraints))
    return [dict(zip(slots, values)) for values in product(range(2), repeat=len(slots))
            if colouring_holds({slot for slot, bit in zip(slots, values) if bit}, constraints)]


def enumerate_slots(cover, record):
    full = (1 << len(cover)) - 1
    raw_rows = {tuple(map(tuple, row['part'])): row for row in record['rows']}
    rows = {}
    for selected in range(1, full):
        part, rest = divide(cover, selected)
        witnesses = outside_colourings(part, rest)
        rows[selected] = (part, rest, witnesses)

    least, supported, two_way = [], [], []
    details = []
    for selected, (part, rest, witnesses) in rows.items():
        back = rows[full ^ selected][2]
        raw = raw_rows.pop(tuple(part), None)
        assert bool(raw) == bool(witnesses or back), part
        if raw:
            assert raw['not reached (one-way)'] == bool(witnesses), part
            assert raw['two-way'] == bool(witnesses and back), part
            certificate = raw['colouring']
            assert (certificate is not None) == bool(witnesses), part
            if certificate is not None:
                decoded = {int(slot): bit for slot, bit in certificate.items()}
                assert decoded in witnesses, (part, decoded)
        if witnesses:
            supported.append(selected)
            if not any(other != selected and other & selected == other and data[2]
                       for other, data in rows.items()):
                least.append(part)
        if witnesses and back and selected & 1:
            two_way.append(part)
        details.append({'part': part, 'outside colourings': len(witnesses),
                        'complement colourings': len(back),
                        'witness': witnesses[0] if witnesses else None})
    assert not raw_rows, raw_rows
    assert record['parts not reached'] == len(supported)
    assert record['two-way splits'] == len(two_way)
    assert {tuple(part) for part in least} == {tuple(map(tuple, p)) for p in record['least parts not reached']}
    return {'parts tested': len(rows), 'parts not reached': len(supported), 'least parts': least,
            'two-way splits': len(two_way), 'two-way parts': two_way, 'rows': details}


def allowed(word, knot):
    a, b, c = (word >> index & 1 for index in knot)
    return a != b or b != c


def truth_projection(knots, shared):
    return {sum((word >> index & 1) << pos for pos, index in enumerate(shared))
            for word in range(512) if all(allowed(word, knot) for knot in knots)}


def clauses(constraints):
    for knot in constraints:
        yield [index + 1 for index in knot]
        yield [-index - 1 for index in knot]


def solve_projection(knots, shared):
    # The global exchange of 0 and 1 preserves every law. Test one word
    # from each complementary pair and restore the other if supported.
    if not shared:
        with Solver(bootstrap_with=clauses(knots)) as solver:
            return {0} if solver.solve() else set()
    full = (1 << len(shared)) - 1
    projection = set()
    with Solver(bootstrap_with=clauses(knots)) as solver:
        for word in range(1 << (len(shared) - 1)):
            assumptions = [index + 1 if word >> pos & 1 else -index - 1
                           for pos, index in enumerate(shared)]
            if solver.solve(assumptions=assumptions):
                projection.update((word, word ^ full))
    return projection


def split_read(part, rest, projection):
    shared = sorted(holders(part) & holders(rest))
    p = projection(part, shared)
    q = projection(rest, shared)
    return {'shared': len(shared), 'S states on I': len(p), 'T states on I': len(q),
            'T does not reach S': p <= q, 'S does not reach T': q <= p, 'two-way': p == q}


def projected_clauses(knots, shared):
    """Eliminate each hidden distinction by retaining both signs' resolvents."""
    from itertools import chain

    projected = {frozenset(clause) for clause in clauses(knots)}
    hidden = {variable + 1 for variable in holders(knots) - set(shared)}
    while hidden:
        def elimination_cost(variable):
            return sum(variable in c for c in projected) * sum(-variable in c for c in projected)

        variable = min(hidden, key=lambda v: (elimination_cost(v), v))
        hidden.remove(variable)
        positive = {c for c in projected if variable in c}
        negative = {c for c in projected if -variable in c}
        retained = projected - positive - negative
        resolved = {(p - {variable}) | (n - {-variable}) for p in positive for n in negative}
        projected = set()
        for clause in sorted(chain(retained, resolved), key=len):
            if not any(-lit in clause for lit in clause) and not any(c <= clause for c in projected):
                projected.add(clause)
    return projected


def implies(premise, conclusion):
    with Solver(bootstrap_with=premise) as solver:
        return all(not solver.solve(assumptions=[-lit for lit in clause]) for clause in conclusion)


def symbolic_split(part, rest):
    shared = sorted(holders(part) & holders(rest))
    p = projected_clauses(part, shared)
    q = projected_clauses(rest, shared)
    t_free, s_free = implies(p, q), implies(q, p)
    result = {'shared': len(shared), 'T does not reach S': t_free, 'S does not reach T': s_free,
              'two-way': t_free and s_free}
    if len(shared) <= 12:
        exact = split_read(part, rest, solve_projection)
        assert result == {key: exact[key] for key in result}, (part, rest, result, exact)
        return exact
    return result


def two_layer(cover):
    return {parent: [tuple(3 * slot + child_slot % 3 for slot, child_slot in zip(parent, child))
                     for child in cover] for parent in cover}


def flatten(copies, parents):
    return [knot for parent in parents for knot in copies[parent]]


def paired_copy_embedding(part, rest):
    """Does the pair-partner renaming extend from part into rest at any height?"""
    source = {law[:2]: law[2] for law in part}
    shared = holders(part) & holders(rest)
    rename = {}
    for law in rest:
        key, target = law[:2], law[2]
        if key not in source:
            continue  # Both copies in this pair can use opposite constants.
        original = source[key]
        if target in shared or target in rename and rename[target] != original:
            return False
        rename[target] = original
    assert set(rename) <= holders(rest)
    return True


def exact_splits(cover, copies, read_split, raw=None, pair_structure=False):
    rows, mismatched_embeddings = [], []
    full = (1 << len(cover)) - 1
    raw_rows = {tuple(map(tuple, row['S'])): row for row in raw['rows']} if raw else None
    for selected in range(1, full, 2):
        part, rest = divide(cover, selected)
        observed = read_split(flatten(copies, part), flatten(copies, rest))
        row = {'S': part, **observed}
        if raw_rows is not None:
            expected = raw_rows.pop(tuple(part))
            assert observed == {key: expected[key] for key in observed}, (part, observed, expected)
        if pair_structure:
            by_renaming = (paired_copy_embedding(part, rest), paired_copy_embedding(rest, part))
            if by_renaming != (observed['T does not reach S'], observed['S does not reach T']):
                mismatched_embeddings.append(part)
        rows.append(row)
    two_way = [row['S'] for row in rows if row['two-way']]
    one_way = sum(row['T does not reach S'] or row['S does not reach T'] for row in rows)
    if raw:
        assert not raw_rows
        assert raw['splits'] == len(rows)
        assert raw['one-way (some part not reached)'] == one_way
        assert {tuple(map(tuple, part)) for part in raw['two-way']} == {tuple(part) for part in two_way}
    return {'splits tested': len(rows), 'one-way or two-way splits': one_way,
            'two-way splits': len(two_way), 'two-way parts': two_way, 'rows': rows,
            'partnership renaming disagreements': mismatched_embeddings if pair_structure else None}


def read_named_splits(copies, cover, record):
    results = {}
    pairs = [(0, 3), (1, 4), (2, 5)]
    for label, selected in [(f'copy {i}', (i,)) for i in (0, 3, 1)] + [
            (f'pair {i}', pair) for i, pair in enumerate(pairs)]:
        part, rest = divide(cover, sum(1 << i for i in selected))
        results[label] = split_read(flatten(copies, part), flatten(copies, rest), solve_projection)
        assert results[label] == record[label], (label, results[label], record[label])
    return results


def recorded_ties(cover, record, limit):
    plain = two_layer(cover)
    output = {'plain': read_named_splits(plain, cover, record['plain'])}
    source = load('pairtie_P6_0_3_1.json')
    first, second = source['pairs'][0]
    a, b, c = cover[first]
    assert cover[second][:2] == (a, b)
    local = (a, b, c, cover[second][2])
    good_ids = [i for i, row in enumerate(source['rows']) if row['faithful'] and row['strict']
                and any(row['pairs'][0]['tied'])]
    for seq, sample in enumerate(good_ids[:limit]):
        copies = plain.copy()
        copies[cover[first]] = []
        copies[cover[second]] = []
        for row in source['rows'][sample]['pairs'][0]['sample']:
            knot = tuple(3 * local[slot // 3] + slot % 3 for slot in row)
            copies[tuple(index // 3 for index in knot)].append(knot)
        label = f'tied sample {seq}'
        output[label] = {'source row': sample, 'splits': read_named_splits(copies, cover, record[label])}
    return output


def read_autarkies(limit, cover):
    expected = {(row['stage'], row['row'], tuple(row['copy'])): row for row in load('autarky.json')}
    output = []
    for record in sorted(RAW.glob('joined_near_*.json')):
        source = record.name.removeprefix('joined_')
        stage_rows = load(source)['rows']
        for saved in load(record.name):
            row = saved['row']
            if len(stage_rows[row]['groups']) != 1:
                continue
            if len(output) >= limit * len(cover):
                break
            stage = list(map(tuple, stage_rows[row]['knots list']))
            for parent in cover:
                part = [knot for knot in stage if tuple(index // 3 for index in knot) == parent]
                rest = [knot for knot in stage if knot not in part]
                fields = split_read(part, rest, solve_projection)
                assert fields == saved['splits'][f'copy {list(parent)}']
                constraints = outside_constraints(part, rest)
                with Solver(bootstrap_with=clauses(constraints)) as solver:
                    autarky = solver.solve()
                key = (source, row, parent)
                old = expected.pop(key)
                assert old['unrestricted'] == fields['T does not reach S']
                assert old['autarky'] == autarky
                assert not autarky or fields['T does not reach S']
                expected_plain = two_layer(cover)
                partner = next(law for law in cover if law != parent and law[:2] == parent[:2])
                partner_knots = {knot for knot in rest if tuple(index // 3 for index in knot) == partner}
                output.append({'source': source, 'row': row, 'copy': parent, 'knots held by copy': len(part),
                               'original copy kept': set(part) == set(expected_plain[parent]),
                               'partner is a subset of the original partner': partner_knots <= set(expected_plain[partner]),
                               'outside autarky': autarky,
                               'rest knots with fewer than two outside distinctions': sum(len(c) < 2 for c in constraints),
                               **fields})
    if limit == 16:
        assert not expected, expected
    return output


def same_pair_control(cover):
    """Crossing the original copy's slots can restrict it while preserving its A/B pair."""
    copies = two_layer(cover)
    plain = flatten(copies, cover)
    added = []
    targets = []
    for first, second in ((0, 3), (1, 4), (2, 5)):
        a, b, c = cover[first]
        other_c = next(slot for slot in range(6, 9) if slot not in (c, cover[second][2]))
        new = [(3 * a, 3 * b + 1, 3 * other_c), (3 * a + 1, 3 * b, 3 * other_c)]
        added.extend(new)
        targets.append((first, second))
    stages = {}
    for label, stage in [('plain', plain), ('same-pair additions', plain + added)]:
        stages[label] = []
        with Solver(bootstrap_with=clauses(stage)) as solver:
            assert solver.solve(), label
        for first, second in targets:
            part = copies[cover[first]] + copies[cover[second]]
            rest = [knot for knot in stage if knot not in part]
            stages[label].append(symbolic_split(part, rest))
    assert all(row['T does not reach S'] for row in stages['plain'])
    assert not any(row['T does not reach S'] for row in stages['same-pair additions'])
    return {'added knots': added, 'pair projections': stages}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot', action='store_true')
    args = parser.parse_args()
    raw_slots = load('slots.json')
    raw_apart = load('apart.json')
    results = {}
    for name, cover in COVERS.items():
        if args.pilot and name not in ('P6', 'C7'):
            continue
        pair_structure = name in ('P6', 'S6')
        results[name] = {
            'slot census': enumerate_slots(cover, raw_slots[name]),
            'height 1 projections': exact_splits(cover, {law: [law] for law in cover},
                                                 lambda part, rest: split_read(part, rest, truth_projection),
                                                 raw_apart['height 1'][name], pair_structure),
            'height 2 projections': exact_splits(cover, two_layer(cover), symbolic_split,
                                                 pair_structure=pair_structure),
        }
    results['plain and tied apart projections'] = recorded_ties(COVERS['P6'], raw_apart['height 2'],
                                                                1 if args.pilot else 5)
    results['joined copy projections and autarkies'] = read_autarkies(1 if args.pilot else 16, COVERS['P6'])
    results['same-pair additions control'] = same_pair_control(COVERS['P6'])
    results['input digests'] = {name: sha256((RAW / name).read_bytes()).hexdigest() for name in sorted(PATTERN_SOURCES)}
    if args.pilot:
        print(json.dumps({name: {field: data['splits tested'] for field, data in values.items()
                                 if 'splits tested' in data}
                          for name, values in results.items() if name in COVERS}, indent=2))
    else:
        print(json.dumps(results, indent=2))


if __name__ == '__main__':
    main()
