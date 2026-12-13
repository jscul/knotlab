"""Literal seed replay of a common loss with jointly payable terminal tests."""

import argparse
import importlib.util
from itertools import combinations, permutations
from pathlib import Path


SOURCE = Path(__file__).resolve().parents[2] / "WHICH-CHOICE-20261212-001/combination/replay.py"
SPEC = importlib.util.spec_from_file_location("physical_growth", SOURCE)
R = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(R)


def plan(width, short_cells=False):
    rows = []

    def emit(pair):
        row = R.step(f"slot {len(rows) + 1}", pair, 9 + 6*len(rows))
        rows.append(row)
        return row.output

    for pair in ((1, 2), (3, 9), (4, 10), (5, 11), (6, 12), (7, 8),
                 (39, 40), (41, 42), (45, 51), (46, 52), (47, 53)):
        emit(pair)
    source = emit((48, 49))
    carrier = emit(source[:2])
    terminals = [emit(source[2:4])]
    entrance = emit(carrier[:2])
    for index in range(width - 1):
        private = emit(entrance[:2])
        terminals.append(emit(entrance[2:4]))
        tail = emit(entrance[4:])
        p = emit(private[:2])
        s = emit(private[2:4])
        if short_cells:
            emit((p[0], s[0]))
            emit((private[4], p[1]))
        else:
            t = emit(p[:2])
            w = emit((private[4], p[2]))
            emit((t[0], w[0]))
            emit((s[0], p[3]))
        if index < width - 2:
            entrance = emit(tail[:2])

    first = [emit(group[:2]) for group in terminals]
    emit((source[4], tail[0]))
    h = len(rows)
    watched = {9: (43, 46), h: (first[0][1], carrier[2])}
    emit((50, 63))
    children = []
    for group, a in zip(terminals, first):
        b = emit(group[2:4])
        emit((a[0], b[0]))
        children.append(len(rows))
        watched[len(rows)] = (group[4], a[1])
    saving = 2*(width - 1) if short_cells else 0
    assert h - 9 == 11*width - 4 - saving
    assert len(rows) - 9 == 13*width - 3 - saving
    return rows, h, children, watched, terminals, first


def offered(state, pair):
    child, _ = R.attempt(state, R.step("watched physical payment", pair, 1001))
    return child is not None


def check_tens(state, terminals, first):
    d, full = R.missing_diagram(state)
    tens = {n for group, a in zip(terminals, first) for n in (*group[2:], *a)}
    rest, h = R.FIRST.project(d, full, state.live - tens)
    expected = rest.copy_to(h, d)
    for group, a in zip(terminals, first):
        four = group[2:]
        expected = d.all([expected, d.weight(four, (1, 2, 3)), d.weight(a, range(1, 6)),
                          d.parity((*four, *a), 1)])
    assert expected == full and full


def run(width, skipped, short_cells):
    rows, h, children, watched, terminals, first = plan(width, short_cells)
    omitted = {"actual": (), "g": (9,), "h": (h,), "g and filter": (9, h + 1)}[skipped]
    state = R.POLICY.seed()
    after = []
    for slot, row in enumerate(rows, 1):
        if slot in watched:
            assert offered(state, watched[slot]), (skipped, slot)
        if slot == h and skipped == "actual":
            assert all(offered(state, (a[1], b[1])) for a, b in combinations(first, 2))
        if slot not in omitted:
            state, _ = R.write(state, row)
        if slot in watched:
            after.append(int(offered(state, watched[slot])))
        if slot == h and skipped == "actual":
            check_tens(state, terminals, first)

    tests = [watched[slot] for slot in children]
    expected = {"actual": [0]*(width + 2), "g": [1, 1] + [0]*width,
                "h": [0, 1] + [1]*width,
                "g and filter": [1, 1, 1] + [0]*(width - 1)}[skipped]
    assert after == expected, (skipped, after, expected)
    assert [int(offered(state, p)) for p in tests] == expected[2:]
    if skipped == "h":
        for order in permutations(range(width)):
            current = state
            for index in order:
                current, _ = R.write(current, R.step("joint physical payment", tests[index], 1001 + 6*index))
    print(f"width {width}, omit {skipped}, slots {list(watched)}, after {after}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--short-cells", action="store_true", help="use the seven-payment private selection")
    args = parser.parse_args()
    for omission in (("actual", "h") if args.pilot else ("actual", "g", "h", "g and filter")):
        run(2 if args.pilot else 3, omission, args.short_cells)
