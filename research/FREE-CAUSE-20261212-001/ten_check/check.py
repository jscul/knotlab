"""Prepay the next round's first double and test the ensuing ten-name release."""

import argparse
import importlib.util
import json
from itertools import combinations, count, product
from pathlib import Path


HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("earlier_release_controls", HERE.parent / "cube_check/check.py")
CUBE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CUBE)
BASE, R = CUBE.BASE, CUBE.R


def pairs(state, first, second, want):
    assert set(first + second) <= state.live
    proposals = tuple(product(first, second))
    for pair in proposals:
        trial = BASE.try_pair(state, pair)
        assert trial["status"] == ("written" if want else "refused"), trial
        assert trial["whole_K1_K2_K3"] == [want, True, True], trial
    return {"first_names": first, "second_names": second, "offers": len(proposals) * want,
            "named_pair_trials": len(proposals), "K1_K2_K3": [want, True, True]}


def separation(state, survivors, prepaid):
    ten = set(survivors + prepaid)
    offers, sizes = BASE.complete_menu(state)
    assert {p for p in offers if ten.intersection(p)} == set(combinations(sorted(ten), 2))

    full, missing = R.missing_diagram(state)
    internal, local = R.FIRST.project(full, missing, ten)
    external, exterior = R.FIRST.project(full, missing, state.live - ten)
    assert missing == full.both(internal.copy_to(local, full), external.copy_to(exterior, full))

    predicted = internal.all((internal.weight(prepaid, range(1, 6)),
                              internal.either(internal.weight(survivors, (1, 2, 3)), internal.parity(prepaid, 0)),
                              internal.parity(ten, 1)))
    assert local == predicted and internal.count(local, ten) == 432
    return {"ten_names": sorted(ten), "part_sizes_at_cut": sorted(sizes),
            "internal_offers": 45, "external_offers_from_the_ten": 0,
            "whole_relation_product_verified": True, "missing_words_on_the_ten": 432}


def after(state, survivors, c, prepaid, receipt, restored):
    # Change one member of a watched pair to a name made by the current e.
    # That receipt is present in both matched histories.
    fresh = receipt[:1]
    return {"B_survivors_to_C": pairs(state, survivors, c, restored),
            "prepayment_output_to_C": pairs(state, prepaid, c, restored),
            "B_survivors_to_prepaid_output": pairs(state, survivors, prepaid, True),
            "fresh_receipt_name_to_C": pairs(state, fresh, c, True),
            "B_survivors_to_fresh_receipt_name": pairs(state, survivors, fresh, restored)}


def check(round_count):
    state, q = CUBE.start()
    BASE.RAW(state)
    first_name = count(45, 6)

    def birth(role, pair):
        return R.step(role, pair, next(first_name))

    a = birth("first double on the initial Q", q[:2])
    state, first_double = R.write(state, a)
    previous = None
    records = []
    for i in range(1, round_count + 1):
        b = birth("B from Q3 and Q4", q[2:4])
        c = birth("C from A1 and A2", a.output[:2])
        advance = birth("next A prepaid on B1 and B2", b.output[:2])
        decisive = birth("e on Q5 and A3", (q[4], a.output[2]))
        preparation = (b, c, advance)
        # Every new input is in the previous ten or was made since entering it.
        local = set(q[2:] + a.output)
        assert local <= state.live
        for step in (*preparation, decisive):
            assert set(step.pair) <= local
            local.difference_update(step.pair)
            local.update(step.output)

        before, prep = CUBE.write_all(state, preparation)
        paid, current_write = R.write(before, decisive)
        for cut in (before, paid):
            BASE.RAW(cut)

        survivors, c_names, prepaid = b.output[2:], c.output, advance.output
        record = {"round": i, "Q": q, "A": a.output, "preparation": prep, "e_write": current_write,
                  "actual_before_e": pairs(before, survivors, c_names, True),
                  "prepayment_output_to_C_before_e": pairs(before, prepaid, c_names, True),
                  "actual_after_e": after(paid, survivors, c_names, prepaid, decisive.output, False),
                  "separated_ten": separation(paid, survivors, prepaid)}
        if previous is not None:
            earlier_before, earlier_e = previous
            without_before, retained_preparation = CUBE.write_all(earlier_before, preparation)
            without_after, retained_current = R.write(without_before, decisive)
            assert retained_preparation == prep and retained_current == current_write
            assert set(earlier_e.output) <= paid.live
            assert set(earlier_e.pair) <= without_after.live
            assert set(earlier_e.output).isdisjoint(without_after.live)
            for actual, omitted in ((before, without_before), (paid, without_after)):
                assert tuple(row for row in actual.roster if row != earlier_e.row) == omitted.roster
                BASE.RAW(omitted)
            record["previous_e_omitted"] = {
                "removed_knot": earlier_e.row,
                "before_current_e": pairs(without_before, survivors, c_names, True),
                "prepayment_output_to_C_before_current_e": pairs(without_before, prepaid, c_names, True),
                "after_current_e": after(without_after, survivors, c_names, prepaid, decisive.output, True),
            }

        records.append(record)
        state, previous = paid, (before, decisive)
        q, a = b.output, advance
    return {"start": "actual earlier-cross preparation", "first_double": first_double, "rounds": records}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true", help="check the first release and all its actual trials")
    args = parser.parse_args()
    print(json.dumps(check(1 if args.pilot else 3), indent=2))
