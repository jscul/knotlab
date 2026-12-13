"""Check the prescribed order after one bijection of all fresh names.

Only the decision diagram's variable order changes. Preserve the order of
payments, every paid pair, receipt slots, omissions and watched pairs.
"""
import argparse
import importlib.util
from pathlib import Path

source = Path(__file__).resolve().parents[1] / "returns/queue.py"
spec = importlib.util.spec_from_file_location("prescribed_queue", source)
schedule = importlib.util.module_from_spec(spec)
spec.loader.exec_module(schedule)


def relabel(rows, links, retirements):
    children = {}
    for h, f, _ in links:
        children.setdefault(h, []).append(f)

    def names_for(parent):
        if parent in children:
            left, right = children[parent]
            yield from range(left - 2, left + 1)
            yield from names_for(left)
            yield from range(right - 2, right + 1)
            yield retirements[parent]
            yield from names_for(right)

    order = [*range(14), *names_for(13)]
    assert sorted(order) == list(range(len(rows)))
    mapping = {k: k for k in range(1, 9)}
    for index, old in enumerate(order):
        for slot, name in enumerate(rows[old].output):
            assert name not in mapping
            mapping[name] = 9 + 6 * index + slot
    assert sorted(mapping) == sorted(mapping.values())

    def rename(names):
        return tuple(mapping[v] for v in names)

    new = [type(r)(r.role, rename(r.pair), rename(r.output)) for r in rows]
    return new, [(h, f, rename(pair)) for h, f, pair in links]

def check(depth):
    rows, links, retired = schedule.schedule(depth, "singleton")
    rows, links = relabel(rows, links, retired)
    actual = [schedule.R.POLICY.seed()]
    for payment in rows:
        actual.append(schedule.R.write(actual[-1], payment)[0])
    for parent, child, watch in links:
        assert schedule.offered(actual[child], watch)
        assert not schedule.offered(actual[child + 1], watch)
        omitted = actual[parent]
        for payment in rows[parent + 1:child]:
            omitted = schedule.R.write(omitted, payment)[0]
        assert schedule.offered(omitted, watch)
        assert schedule.offered(schedule.R.write(omitted, rows[child])[0], watch)
        assert child < retired[parent]
        old = set(rows[parent].output)
        assert old.issuperset(rows[retired[parent]].pair)
        assert all(old.isdisjoint(p.pair) for p in rows[parent + 1:retired[parent]])
        if child in retired:
            assert all(retired[parent] < g for h, g, _ in links if h == child)
    print(len(rows), "births,", len(links), "links,", len(retired), "retirements")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--depth", type=int, default=3, choices=(1, 2, 3))
    check(parser.parse_args().depth)
