"""Check the disjoint sixteen and the first further ten on raw physical rosters."""

import argparse
from pathlib import Path
import sys

previous = Path(__file__).resolve().parents[2] / "COMPETING-RETURNS-20261213-001" / "review"
sys.path.insert(0, str(previous))
from occurrence_control import Birth, MissingQuery, fixture


def run(pilot, whole):
    opening, _, earlier, earlier_watch, _, _ = fixture()
    rows = list(opening[:earlier + 1])
    q = tuple(range(earlier_watch[1], earlier_watch[1] + 6))

    def pay(pair):
        start = 9 + 6 * len(rows)
        output = tuple(range(start, start + 6))
        rows.append(Birth(tuple(pair), output))
        return output

    def cut(end, omit=None):
        return MissingQuery([row for i, row in enumerate(rows[:end]) if i != omit])

    def watch(index, pair, omit=None):
        return tuple(cut(end, omit).offered(pair) for end in (index, index + 1))

    a = pay(q[:2])
    b = pay(q[2:4])
    c = pay(a[:2])
    middle = len(rows)
    w = pay((q[4], a[2]))
    assert watch(middle, (b[0], c[0])) == (True, False)
    assert watch(middle, (b[0], c[0]), earlier) == (True, True)
    if pilot:
        print("opening", earlier + 1, "first restored loss", middle + 1)
        return

    j = q[5]
    x = a[5]
    u = pay(a[3:5])
    # Both branches really act. The three B services are exterior to the sixteen.
    left = pay(b[:2])
    right = pay(b[2:4])
    pay((left[0], right[0]))
    z = pay((j, u[0]))
    six_cut = len(rows)
    i = pay(c[:2])
    ten_cut = len(rows)
    second = pay(c[2:4])
    last = len(rows)
    pay((i[0], second[0]))

    for end, expected in ((middle + 1, (j, *a[3:], *c, *w)),
                          (middle + 2, (j, x, *u, *c, *w)),
                          (six_cut, c), (ten_cut, (*c[2:], *i)),
                          (last, (*c[4:], *i, *second))):
        query = cut(end)
        anchor, *others = expected
        assert all(query.offered((anchor, name)) for name in others)
        if whole:
            assert all(not query.offered((anchor, name)) for name in query.live - set(expected))
    final_watch = (c[4], i[1])
    assert watch(last, final_watch) == (True, False)
    assert watch(last, final_watch, middle) == (True, True)
    assert cut(six_cut, middle).offered((c[0], x))
    assert not cut(six_cut).offered((c[0], x))
    assert cut(six_cut).offered((x, z[0]))
    for omit, stop in ((None, last), (earlier, middle), (middle, last)):
        for n, row in enumerate(rows[:stop + 1]):
            if n != omit:
                query = cut(n, omit)
                assert set(row.pair) <= query.live and query.offered(row.pair)
    print("actual and two individual omissions", earlier + 1, middle + 1, last + 1)
    print("named final watch", final_watch, "whole sizes", (16, 20, 6, 10, 14))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--whole", action="store_true")
    args = parser.parse_args()
    run(args.pilot, args.whole)
