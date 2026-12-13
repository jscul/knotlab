"""Check two consecutive twelve-name returns on the literal physical tape."""

import argparse
import importlib.util
from itertools import combinations
from pathlib import Path


SOURCE = Path(__file__).resolve().parents[2] / "WHICH-CHOICE-20261212-001/combination/replay.py"
SPEC = importlib.util.spec_from_file_location("physical_twelve_replay", SOURCE)
R = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(R)

PAIRS = ((1, 2), (3, 9), (4, 10), (5, 6), (7, 27),
         (8, 28), (29, 30), (31, 45), (32, 46), (47, 48), (49, 63))
WATCH = {5: (8, 15), 8: (32, 39), 11: (50, 57)}
TWELVES = {5: (8, 28, 33), 8: (32, 46, 51), 11: (50, 64, 69)}


def watch(state, pair):
    child, receipt = R.attempt(state, R.step("watched trial", pair, 101))
    assert receipt["whole_K1_K2_K3"] == [child is not None, True, True]
    return child is not None


def separate_twelve(state, single, first_five, first_six):
    five, six = tuple(range(first_five, first_five + 5)), R.fresh(first_six)
    names = (single, *five, *six)
    d, missing = R.missing_diagram(state)
    expected = d.all([d.weight(five, range(1, 5)), d.weight(six, range(1, 6)), d.parity(names, 1)])
    outside, rest = R.FIRST.project(d, missing, state.live - set(names))
    assert expected and rest and d.both(expected, outside.copy_to(rest, d)) == missing


def check_early_menus():
    state, _ = R.opening(PAIRS[:5])
    outside = state.live - {8, *range(28, 39)}

    def complete(child, size):
        local = child.live - outside
        d, missing = R.missing_diagram(child)
        offered = R.FIRST.READER.meeting_pairs(d, missing, child.live)
        assert len(local) == size
        assert {pair for pair in offered if local.intersection(pair)} == set(combinations(sorted(local), 2))

    complete(state, 12)
    for first, seconds in (
        ((8, 28), ((29, 30), (29, 39), (39, 40))),
        ((28, 29), ((8, 30), (8, 39), (30, 31), (30, 39), (39, 40))),
    ):
        child, _ = R.write(state, R.step("first receipt-avoiding pair", first, 39))
        complete(child, 16)
        for second in seconds:
            grandchild, _ = R.write(child, R.step("second receipt-avoiding pair", second, 45))
            complete(grandchild, 20)
    print("complete isolated menus: one twelve, two sixteens, eight twenties")


def run(limit, omitted):
    state = R.POLICY.seed()
    readings = {}
    for slot, pair in enumerate(PAIRS[:limit], 1):
        if slot in WATCH:
            before = watch(state, WATCH[slot])
            assert before
        if slot != omitted:
            state, _ = R.write(state, R.step(f"slot {slot}", pair, 9 + 6*(slot - 1)))
        if slot in WATCH:
            after = watch(state, WATCH[slot])
            readings[slot] = (int(before), int(after))
            assert after == (slot == omitted or slot - 3 == omitted)
            if not after:
                separate_twelve(state, *TWELVES[slot])
                assert watch(state, (TWELVES[slot][0], TWELVES[slot][2]))
    print(f"omitted {omitted}, before/after {readings}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    for omit in ((None,) if args.pilot else (None, 5, 8, 11)):
        run(5 if args.pilot else 11, omit)
    if not args.pilot:
        check_early_menus()
