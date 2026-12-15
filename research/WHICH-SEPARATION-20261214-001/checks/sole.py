"""Enumerate every named alternative on the two three-loss schedules."""

import argparse
from collections import Counter
from fractions import Fraction
from itertools import combinations
import json
from math import comb, prod
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "KEPT-CHANGES-20261214-001/referee-R1"))
from law import State


def status(state, pair):
    if any(state.part_of(n) is None for n in pair):
        return "missing"
    return "offered" if state.can_meet(*pair) else "refused"


def complete(record, watches):
    state = State.seed()
    snapshots = []
    prices = []
    for label, step in record["prices"].items():
        snapshots.append(state.copy())
        names = step["pair"]
        group = state.part_of(names[0])
        old = group.names.difference(names)
        assert status(state, names) == "offered"
        total = sum(map(len, state.parts))
        price = Fraction(2, total * (len(group)-1))
        assert step["paid_part_size"] == len(group) and step["whole_size"] == total
        assert price == Fraction(step["price"])
        prices.append(price)
        before = status(state, watches[label]) if label in watches else None
        state.step(*names, step["issue"])
        losses = comb(len(old), 2) - sum(comb(len(old & p.names), 2) for p in state.parts)
        assert losses == step["losses"]
        if before is not None:
            assert [before, status(state, watches[label])] == step["watch"]
    if record["stop"]:
        stop = record["stop"]
        assert status(state, stop["pair"]) == stop["kind"]
        assert stop["rank"] == len(prices) + 1
    else:
        assert prod(prices) == Fraction(record["price"])
    return snapshots


def replay(snapshot, rows, offset, rival, target, watch):
    state = snapshot.copy()
    for index in range(offset, target + 1):
        row = rows[index]
        pair = rival if index == offset else row["pair"]
        permission = status(state, pair)
        if permission != "offered":
            return "first " + permission + " physical inputs"
        if index == target:
            start = status(state, watch)
        state.step(*pair, row["issue"])
    result = status(state, watch)
    if "missing" in (start, result):
        return "missing watch endpoint"
    if start != "offered":
        return "watch refused before test"
    return "watch preserved" if result == "offered" else "watch lost at test"


def audit(case, controls, pilot):
    watches = case["watch_pairs"]
    actual = case["actual"]
    snapshots = complete(actual, watches)
    for tests in controls["controls"].values():
        for record in tests.values():
            complete(record, watches)
    rows = list(actual["prices"].values())
    labels = list(actual["prices"])
    for dropped, expected in case["literal_omissions"].items():
        state = State.seed()
        for row, label in zip(rows, labels, strict=True):
            if label == dropped:
                continue
            permission = status(state, row["pair"])
            if permission != "offered":
                assert label == expected["label"] and row["rank"] == expected["rank"]
                assert permission == expected["kind"]
                assert [n for n in row["pair"] if state.part_of(n) is None] == expected["missing"]
                break
            state.step(*row["pair"], row["issue"])
        else:
            raise AssertionError("the whole altered history completed")
    for name in ("J_2", "J_3"):
        target = labels.index(name)
        totals = Counter()
        winners = Counter()
        for index, (row, snapshot) in enumerate(zip(rows[:target], snapshots)):
            if pilot and index < target - 2:
                continue
            oldpair = row["pair"]
            group = snapshot.part_of(oldpair[0]).names
            for pair in combinations(sorted(group), 2):
                if set(pair) == set(oldpair):
                    continue
                result = replay(snapshot, rows, index, pair, target, watches[name])
                totals[result] += 1
                if result == "watch preserved":
                    winners[labels[index]] += 1
        if not pilot:
            expected = case["by_target"][name]
            assert totals == expected["counts"]
            expected_winners = Counter()
            for r in expected["kept"]:
                expected_winners[r["changed"]] += r["multiplicity"]
            assert winners == expected_winners
        print(case["mode"], name, sum(totals.values()), totals["watch preserved"], dict(winners))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    p = HERE.parent / "sole"
    cases = (p / "results.jsonl").read_text().splitlines()
    controls = (p / "controls.jsonl").read_text().splitlines()
    for c, t in zip(cases, controls, strict=True):
        audit(json.loads(c), json.loads(t), args.pilot)
