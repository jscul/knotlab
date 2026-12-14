"""Check the two distinct odd-section watches with physical names, starting at birth 35."""

import argparse
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path


PREVIOUS = Path(__file__).resolve().parents[2] / "CARRY-CAUSES-20261213-001/replay/check.py"
SPEC = spec_from_file_location("physical_odd_sections", PREVIOUS)
CHECK = module_from_spec(SPEC)
SPEC.loader.exec_module(CHECK)


def opening():
    prefix, _, original = CHECK.ADV.plan(3)
    rows = list(prefix)

    def pay(role, pair):
        row = CHECK.R.step(role, tuple(pair), 9 + 6*len(rows))
        rows.append(row)
        return row.output

    return rows, pay, pay("redeem source pair", original["ten"]["remainder"][2:])


def prepare(pay, entering, label, split):
    def write(role, pair):
        return pay(f"{label} {role}", pair)

    first = write("first", entering[:2])
    second = write("second", entering[2:4])
    third = write("third", entering[4:])
    if not split:
        return first, (), second, third
    private = write("private", first[:2])
    left = write("left", first[2:4])
    right = write("right", first[4:])
    i = write("I", private[:2])
    j = write("J", private[2:4])
    n = write("N", (i[0], j[0]))
    write("enforce odd", (private[4], n[1]))
    return left, right, second, third


def check_controls(rows, skipped_role, meetings):
    for omit, expected in (((), ["written", "refused"]), ((skipped_role,), ["written", "written"])):
        tape = CHECK.raw_tape(rows, omit)
        assert tape[1] is None
        for slot, watch in meetings:
            actual = CHECK.raw_comparison(tape, slot, watch)["watch_before_after"]
            assert actual == expected, (slot, watch, omit, actual)


def case(split, equal_labels):
    rows, pay, entering = opening()
    left, right, second, third = prepare(pay, entering, "opening", split)
    if equal_labels:
        pair = (left[0], right[0])
        watch = (second[1], third[1])
    else:
        pair = (left[0], second[0])
        watch = (third[1], left[1])
    pay("target", pair)
    check_controls(rows, "f", [(len(rows), watch)])
    return len(rows), pair, watch


def two_copies():
    rows, pay, entering = opening()
    left, right, first, second = prepare(pay, entering, "opening", True)
    pay("source X4", (left[0], right[0]))
    source_slot = len(rows)
    check_controls(rows, "f", [(source_slot, (first[1], second[1]))])
    watches, copies = [], []
    for label, released in (("A", first), ("B", second)):
        left, right, first_leaf, second_leaf = prepare(pay, released, label, True)
        fresh = pay(f"{label} matching X4", (left[0], right[0]))
        watches.append((len(rows), (first_leaf[1], second_leaf[1])))
        names = set((*fresh, *left[1:], *right[1:], *first_leaf, *second_leaf))
        assert len(names) == 28
        copies.append((len(rows), names))
    check_controls(rows, "source X4", watches)
    assert copies[0][1].isdisjoint(copies[1][1]) and len(rows)-source_slot == 22
    for slot, names in copies:
        assert all(names.isdisjoint(row.pair) for row in rows[slot:])
    return source_slot, watches


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--two", action="store_true")
    args = parser.parse_args()
    if args.two:
        print("source, both copy births and watches:", *two_copies())
    else:
        examples = [(False, False)] if args.pilot else [(False, False), (True, False), (True, True)]
        for split, equal in examples:
            print("birth, paid, surviving watch:", *case(split, equal))
