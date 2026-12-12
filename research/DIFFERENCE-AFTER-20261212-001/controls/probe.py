"""Check the unbounded proof's construction on short histories, with physical projection."""
import argparse
from collections import Counter
import json

from preservation import Diagram, PHYSICAL, run


def extend(d, allowed, row):
    a, b = row[:2]
    new = Diagram()
    constraint = new.weight(row, PHYSICAL)
    return new, [new.hide(new.hide(new.both(d.copy_to(h, new), constraint), a), b)
                 for h in allowed]


def can_force_odd(piece):
    child = piece[0][2:]
    d = Diagram()
    tables = [d.negate(d.weight(child, (2, 4)))]
    for row in piece[1:]:
        d, tables = extend(d, tables, row)
    return tables[0] != 1


def pieces(q, rows):
    # The original six is omitted. Group knots by actual shared names.
    todo = set(range(len(rows)))
    result = []
    while todo:
        part = {min(todo)}
        todo -= part
        names = set(rows[min(part)])
        while more := {i for i in todo if names.intersection(rows[i])}:
            part.update(more)
            todo -= more
            names.update(n for i in more for n in rows[i])
        result.append((len(names.intersection(q)), [rows[i] for i in sorted(part)]))
    return result


def write(rows, a, b):
    new = 6 * (1 + len(rows))
    fresh = tuple(range(new, new + 6))
    rows.append((a, b, *fresh))
    return fresh


def expose(rows, q):
    u = write(rows, q[0], q[1])
    t = write(rows, q[2], u[0])
    w = write(rows, q[3], t[0])
    v = write(rows, q[4], q[5])
    write(rows, w[0], v[0])


def proposal(q, history, extra):
    original = len(extra)
    if not history:
        expose(extra, q)
        return

    used = {n for row in history for n in row[:2]}
    spare = [i for i in q if i not in used]
    while len(spare) > 1:
        write(extra, spare.pop(), spare.pop())
    parts = pieces(q, history + extra[original:])
    sizes = sorted(n for n, _ in parts)
    assert sizes in ([2, 2, 2], [2, 4], [2, 3]), sizes
    active = [part for n, part in parts if n == 2 and can_force_odd(part)]
    if sizes == [2, 2, 2]:
        assert len(active) >= 2
        active.pop()
    else:
        assert len(active) == 1
    assert sum(len(part) - 1 for part in active) < len(history)
    for part in active:
        proposal(part[0][2:], part[1:], extra)
    assert len(extra) - original <= 7 * len(history) + 5


def test(depth):
    lengths = [Counter() for _ in range(depth + 1)]
    largest = {}

    def check(q, prefix, d, tables):
        path = list(prefix)
        proposal(q, prefix, path)
        n = len(prefix)
        assert len(path) - n <= 7 * n + 5
        live = set(q)
        for row in prefix:
            live.difference_update(row[:2])
            live.update(row[2:])
        first = None
        for k, row in enumerate(path[n:], 1):
            assert set(row[:2]) <= live and not live.intersection(row[2:])
            live.difference_update(row[:2])
            live.update(row[2:])
            before, old = d, tables
            d, tables = extend(d, tables, row)
            assert tables[1] != 1
            if first is None and tables[0] == 1:
                first = k
                # First differential attempt uses the two most recent
                # outputs, both supplied strictly within the extension.
                assert k >= 5
                w, v = (u[2:] for u in path[n + k - 3:n + k - 1])
                assert row[:2] == (w[0], v[0])
                assert set(w + v) <= live | set(row[:2])
                # Leave that comparison unspent. Check a second one
                # inside V by the same physical four writes.
                other = path[:n + k - 1]
                expose(other, v)
                for i, trial in enumerate(other[-5:]):
                    before, old = extend(before, old, trial)
                    assert old[1] != 1 and (old[0] == 1) == (i == 4)
        assert first and tables[0] == 1
        lengths[n][first] += 1
        if first > largest.get('test', 0):
            largest.update(initial_length=n, test=first, rows=path[:n + first])

    totals = run(depth, check)
    for i, c in enumerate(totals):
        assert c['live'] == sum(lengths[i].values())
    return dict(first_difference_in_proposed_path_by_length=lengths,
                first_fresh_and_second_reproduced=sum(sum(x.values()) for x in lengths),
                longest_example=largest)


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('--pilot', action='store_true')
    print(json.dumps(test(2 if cli.parse_args().pilot else 4), indent=2, sort_keys=True))
