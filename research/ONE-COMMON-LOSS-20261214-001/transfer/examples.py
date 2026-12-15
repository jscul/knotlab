"""Three literal seed replays for the four-, five- and six-name conclusions."""

import argparse
from fractions import Fraction
import gc
from math import prod
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "PASS-THE-ODDS-20261214-001/repeat"))
from replay import Decisions, apply, degree, offers, reading, seed, six


def tape(size):
    rows = []

    def pay(label, x, y):
        issue = six(9 + 6 * len(rows))
        rows.append((label, (x, y), issue))
        return issue

    def odd_filter(group):
        a = pay("filter-1", group[0], group[1])
        b = pay("filter-2", group[2], group[3])
        pay("filter-3", a[0], b[0])
        pay("filter-4", group[4], a[1])

    seed_issue = pay("start", 1, 2)
    stock = [pay("cross-old", 3 + j, seed_issue[j]) for j in range(3)]
    target = stock[0]
    helper = stock[1]
    for j in range(6 - size):
        pay("shorten", target[j], helper[j])
    r = target[6 - size:]
    z = (6, 7, 8)
    w = pay("f", r[0], z[0])
    rival = stock[2][:2] if size == 5 else z[:2]
    if size == 5:
        pay("additional-single", r[1], w[0])
    if size == 6:
        u = pay("extra-double", r[1], r[2])
        odd_filter(u)
    d = pay("D", r[-3], r[-2])
    a = pay("J-first", d[0], d[1])
    b = pay("J-second", d[2], d[3])
    pay("J", a[0], b[0])
    return rows, rival, (r[-1], z[-1]), (d[4], a[1])


def verify(size, changed):
    rows, rival, first_watch, common_watch = tape(size)
    diagram = Decisions()
    stage = seed(diagram)
    prices = []
    watches = {}
    for label, actual, issue in rows:
        pair = rival if changed and label == "f" else actual
        assert offers(diagram, stage, pair), (size, changed, label, pair)
        eligible = len(stage.live)
        partners = degree(diagram, stage, pair[0])
        prices.append(Fraction(2, eligible * partners))
        if label == "f":
            prefix = len(prices)
        after = apply(diagram, stage, pair, issue)
        if label in ("f", "J"):
            watch = first_watch if label == "f" else common_watch
            assert set(watch) <= set(after.live)
            watches[label] = (offers(diagram, stage, watch), offers(diagram, after, watch))
            assert watches[label] == (True, changed), (size, label, watches)
        if label == "D":
            result = reading(diagram, after, issue)
            assert result["parities"] == ((0, 1) if changed else (0,)), result
            assert result["words"] == (62 if changed else 30), result
            assert result["product_with_exterior"] == (not changed), result
        stage = after
    print(size, "rival" if changed else "actual", "global births", len(rows),
          "seed", prod(prices), "after f", prod(prices[prefix:]),
          "f", first_watch, "J", common_watch, "parities", result["parities"],
          "watches", watches)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("sizes", type=int, nargs="*", default=[4, 5, 6])
    parser.add_argument("--actual-only", action="store_true")
    args = parser.parse_args()
    for size in args.sizes:
        assert size in (4, 5, 6)
        for changed in ((False,) if args.actual_only else (False, True)):
            verify(size, changed)
            gc.collect()
