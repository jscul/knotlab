"""Keep both earlier-four losses and test their common later division."""

import argparse
from pathlib import Path
import runpy


reader = Path(__file__).resolve().parents[2] / "REBUILD-SPLITS-20261213-001/inside/all.py"
physical = runpy.run_path(str(reader))
R = physical["R"]
offered = physical["offered"]


def plan(pilot):
    rows = []
    tests = {}
    fresh = {}

    def pay(pair):
        number = len(rows) + 1
        row = R.step(f"row {number}", pair, 9 + 6 * len(rows))
        rows.append(row)
        return row.output

    for pair in ((1, 2), (3, 9), (4, 10), (5, 11), (6, 12), (7, 8)):
        original = pay(pair)
    tip = pay(original[:2])
    second = pay(original[2:4])
    fours = []
    for _ in range(3):
        fours.append(tip[2:])
        tip = pay(tip[:2])
    source = pay((fours[2][0], second[0]))
    source_row = len(rows)
    tests[source_row] = (original[4], tip[2])
    fresh[source_row] = (source[0], tip[2])

    shared = pay(second[1:3])
    first = pay((fours[0][0], second[3]))
    h1 = pay((fours[0][1], shared[0]))
    left = len(rows)
    tests[left] = (fours[0][2], shared[2])
    fresh[left] = (h1[0], shared[2])
    pay((fours[1][0], first[0]))
    h2 = pay((fours[1][1], shared[1]))
    right = len(rows)
    tests[right] = (fours[1][2], shared[2])
    fresh[right] = (h2[0], shared[2])
    entrance = pay((shared[2], first[1]))
    terminals = [entrance]
    if not pilot:
        private = pay(entrance[:2])
        terminals = [pay(entrance[2:4]), pay(entrance[4:])]
        p = pay(private[:2])
        s = pay(private[2:4])
        t = pay(p[:2])
        w = pay((private[4], p[2]))
        pay((t[0], w[0]))
        pay((s[0], p[3]))
    preps = [pay(group[:2]) for group in terminals]
    receipt = pay((shared[3], preps[0][0]))
    split = len(rows)
    tests[split] = (shared[4], first[2])
    fresh[split] = (receipt[0], first[2])
    if not pilot:
        target = terminals[1]
        a = preps[1]
        b = pay(target[2:4])
        final = pay((a[0], b[0]))
        tests[len(rows)] = (target[4], a[1])
        fresh[len(rows)] = (final[0], a[1])
    return rows, tests, fresh, (source_row, left, right, split), terminals[1:], preps[1:]


def run(pilot):
    rows, tests, fresh, key, targets, preps = plan(pilot)
    g, h1, h2, f = key
    for omission in (None, g, h1, h2, f):
        state = R.POLICY.seed()
        after = []
        for index, row in enumerate(rows, 1):
            if index in tests:
                assert offered(state, tests[index]), (omission, index, "before")
            if index != omission:
                state, _ = R.write(state, row)
            if index in tests:
                actual = offered(state, tests[index])
                expected = index == omission
                if index in (h1, h2) and omission == g:
                    expected = True
                if index == f and omission in (h1, h2):
                    expected = True
                if index > f and omission == f:
                    expected = True
                assert actual == expected, (omission, index, tests[index], actual)
                after.append(int(actual))
                if omission is None:
                    assert offered(state, fresh[index]), (index, "fresh")
            if index == f and omission is None and targets:
                physical["check_tens"](state, targets, preps)
        print("omit", omission, "rows", list(tests), "after", after)


def tip_other_partner():
    rows = []

    def pay(pair):
        row = R.step(f"row {len(rows) + 1}", pair, 9 + 6 * len(rows))
        rows.append(row)
        return row.output

    for pair in ((1, 2), (3, 9), (4, 10), (5, 11), (6, 12), (7, 8)):
        original = pay(pair)
    tip = pay(original[:2])
    b = pay(original[2:4])
    fours = []
    for _ in range(4):
        fours.append(tip[2:])
        tip = pay(tip[:2])
    pay((tip[0], b[0]))
    g = len(rows)
    spoiler = pay((fours[0][0], fours[2][0]))
    pay((fours[1][0], spoiler[0]))
    u = pay(fours[3][:2])
    output = pay((fours[1][1], fours[3][2]))
    h = len(rows)
    watches = ((fours[1][2], b[1]), (u[0], b[1]))
    for omission in (None, g):
        state = R.POLICY.seed()
        for index, row in enumerate(rows, 1):
            if index == h:
                assert all(offered(state, w) for w in watches)
            if index != omission:
                state, _ = R.write(state, row)
        flags = tuple(int(offered(state, w)) for w in watches)
        assert flags == (0, int(omission == g))
        assert offered(state, (output[0], b[1]))
        print("tip omit", omission, "slots", (g, h), "watched", watches, "after", flags)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true", help="check the common cause without splitting a second terminal")
    parser.add_argument("--tip-control", action="store_true", help="compare a four-survivor watch with a loss in its other input")
    args = parser.parse_args()
    if args.tip_control:
        tip_other_partner()
    else:
        run(args.pilot)
