"""Compare the full sets of original outside settings on which a meeting works."""
import argparse
import json
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

root = Path(__file__).resolve().parents[1]


def load(name, p):
    spec = spec_from_file_location(name, p)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


base = load('matched', root.parent / 'CHOOSING-PARTNERS-20261212-001/replay/check.py')
reader = load('reader', root / 'selection/read.py')


def project(d, node, keep):
    """Existentially forget every bit except the original exterior."""
    cache = {0: 0, 1: 1}
    for r in d.reachable(node):
        n, a, b = d.nodes[r]
        a, b = cache[a], cache[b]
        cache[r] = d.node(n, a, b) if n in keep else d.either(a, b)
    return cache[node]


def flip_predicate(d, holes, a, b):
    # Intersect at identical values of all other letters before projecting.
    rows = [[d.fix(d.fix(holes, a, i), b, j) for j in (0, 1)] for i in (0, 1)]
    return d.either(d.both(rows[0][0], rows[1][1]), d.both(rows[0][1], rows[1][0]))


def masks(d, arms):
    return [d.negate(t.dd.copy_to(t.allowed, d)) for t in arms]


def audit(arms, starting, outside, q, left, right, expected=True):
    # Compare entire Boolean functions of all 26 exterior letters.
    d = base.Diagram()
    starts, holes = masks(d, starting), masks(d, arms)
    supported = [project(d, h, outside) for h in starts]
    common = d.both(*supported)
    odd = [project(d, d.both(h, d.parity(q, 1)), outside) for h in starts]
    assert common and common == supported[0] and not odd[0] and odd[1]
    assert not d.both(common, odd[1])
    assert [project(d, h, outside) for h in holes] == supported
    assert d.both(holes[0], common) == d.both(holes[1], common)
    targets = [project(d, flip_predicate(d, h, left[0], right[0]), outside) for h in holes]
    available = [project(d, d.both(h, d.parity(right, 1)), outside) for h in holes]
    # On two untouched groups the physical permutations within each group
    # witness the other 35 pairs without changing any exterior name.
    assert targets == available == (odd if expected else supported)
    return [d.count(x, outside) for x in targets]


def add(arms, pair):
    row = base.WRITER.both_add(arms, pair, 'paired control')
    for t in arms:
        base.compact(t)
    return row


def renew(arms, source):
    u = add(arms, source[:2])
    first = add(arms, (source[2], u[0]))
    last = add(arms, (source[3], first[0]))
    return last, add(arms, source[4:])


def trials(prefix, q, outside, initial, label, alternate=False):
    choose = reader.control if alternate else reader.read
    pending = [(prefix, [])]
    while pending:
        arms, records = pending.pop()
        t = arms[0]
        rows = [q] + t.roster[7:]
        step = choose(reversed(rows))
        assert step == choose(rows)
        if step['comparisons']:
            left, right = t.roster[-2][2:], t.roster[-1][2:]
            assert step['comparisons'] == {tuple(sorted((left, right)))}
            assert set(left + right) <= t.live
            assert len(rows) - 1 >= 4
            if label != 'untouched':
                assert len(rows) - 2 > int(label[0])
            records = records + [dict(at=len(rows) - 1, exterior_hits=audit(
                arms, initial, outside, q, left, right))]
            if len(records) == 1:
                # Keep every surviving knot. Change only which fresh six
                # supplies the next four births. Check the entire exterior.
                other = tuple(t.copy() for t in arms)
                wrong = renew(other, left)
                records[0]['next_with_other_group'] = audit(
                    other, initial, outside, q, *wrong, expected=False)
        if not step['offers']:
            n = 3 if alternate else 2
            assert len(records) == n and records[-1]['at'] - records[0]['at'] == 4 * (n - 1)
            yield dict(extra=label, alternate=alternate,
                       pairs=[row[:2] for row in arms[0].roster[7:]], reports=records)
            continue
        assert len(rows) <= 18
        owners = {v: i for i, group in enumerate(rows) for v in group if v in t.live}
        grouped = {}
        for pair in sorted(step['offers']):
            key = tuple(sorted(owners[v] for v in pair))
            grouped.setdefault(key, pair)
        for pair in grouped.values():
            branch = tuple(t.copy() for t in arms) if len(grouped) > 1 else arms
            add(branch, pair)
            pending.append((branch, records))


def run(pilot):
    initial, (_, q) = base.union_initial()
    for t in initial:
        base.raw_agreement(t)
    outside = initial[0].live - set(q)
    assert len(outside) == 26
    pins, certificate = base.WRITER.cases_of_slice(initial, q)
    assert pins[0] == pins[1]
    clean = tuple(t.copy() for t in initial)
    results = []
    def both(branch, label):
        for alternate in (False, True):
            results.extend(trials(tuple(t.copy() for t in branch), q, outside, initial, label, alternate))

    if not pilot:
        both(initial, "untouched")
    # Q, U, T, W are indexed 0,1,2,3. T and W exchange only before write 4.
    groups = [q]
    for slot, ordinary in enumerate(((0, 0), (0, 1), (0, 1), (0, 0)), 1):
        t = clean[0]
        free = sorted(t.live - outside)
        common = t.offers(free) & clean[1].offers(free)
        classes = {}
        suppliers = {n: i for i, g in enumerate(groups) for n in g}
        for x, y in sorted(common):
            i, j = sorted((suppliers[x], suppliers[y]))
            if slot == 4 and j == 3 and i != 2:
                i, j = min(i, 2), 2
            classes.setdefault((i, j), (x, y))
        assert len(classes) == [1, 3, 6, 5][slot - 1]
        for (i, j), pair in classes.items():
            if pilot and (slot, i, j) != (2, 0, 0):
                continue
            copy = tuple(t.copy() for t in clean)
            add(copy, pair)
            both(copy, f'{slot}:{"QUTW"[i]}{"QUTW"[j]}')
        groups.append(add(clean, classes[ordinary]))
    assert len(results) == (5 if pilot else 35)
    # Change only the six carried into the next four births.
    diverted = []
    for role, source in (('last V', groups[-1]), ('previous W', groups[-2])):
        b = tuple(t.copy() for t in clean)
        path = []
        for _ in range(2):
            last, source = renew(b, source)
            path.append(audit(b, initial, outside, q, last, source, role == 'last V'))
        diverted.append(dict(start_with=role, exterior_hits=path))
    return dict(exterior=certificate, paths=results, same_four_uses_twice=diverted)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--pilot', action='store_true')
    print(json.dumps(run(parser.parse_args().pilot), indent=2))
