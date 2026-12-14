"""Same whole prepared ten, with different answers to a literal earlier omission."""

import argparse
import json
import sys
from itertools import combinations, count, product
from pathlib import Path


RESEARCH = Path(__file__).resolve().parents[2]
PREDECESSOR = RESEARCH / "COMPETING-RETURNS-20261213-001"
sys.path[:0] = [str(PREDECESSOR / "replay"), str(PREDECESSOR / "review")]
try:
    from advance import BASE, R, READER, Cut, legal, literal_watch, lost_pairs, pair
    from occurrence_control import MissingQuery
finally:
    del sys.path[:2]


def payments():
    rows, numbers = [], count(9, 6)

    def pay(role, inputs, start=None):
        row = R.step(role, inputs, next(numbers) if start is None else start)
        rows.append(row)
        return row.output

    return rows, pay


def matched_plan(bit, early=True):
    rows, pay = payments()
    for index, inputs in enumerate(BASE.SHORT_OPEN, 1):
        q = pay(f"opening {index}", inputs)
    b = pay("initial B", q[:2])
    d = pay("initial D", q[2:4])
    c = pay("initial C", q[4:])
    i = pay("initial I", b[:2])
    s = pay("initial S", b[2:4])
    t = pay("initial T", i[:2])
    w = pay("initial W", (b[4], i[2]))
    pay("initial J", (t[0], w[0]))
    q = pay("prepare ten", c[1:3])
    receipt = pay("earlier loss", (s[0], i[3]))

    crossed, doubled = (t, s) if bit else (s, t)
    pay("private R", (crossed[1], w[1]))
    v = pay("private V", doubled[1:3])
    pay("private L", (crossed[2], w[2]))
    u = pay("private U", v[:2])
    k = pay("private K", v[2:4])
    pay("private N", (u[0], k[0]))
    pay("private finishing payment", (v[4], u[1]))

    y = pay("second double", c[3:5])
    pay("later loss", (q[0], y[0]))
    if not early:
        late = rows.pop(next(i for i, row in enumerate(rows) if row.role == "prepare ten"))
        rows.insert(next(i for i, row in enumerate(rows) if row.role == "second double"), late)
    return tuple(rows), {"remainder": (c[0], *c[3:]), "first_double": q,
                         "earlier_watch": pair(c[0], d[0]), "earlier_receipt": receipt,
                         "later_watch": pair(c[0], q[1])}


def singles_plan(four):
    rows, pay = payments()
    for slot, inputs in enumerate(((1, 2), (9, 3), (10, 4), (5, 15)), 1):
        pay(f"opening {slot}", inputs)
    receipt = pay("earlier loss", (11, 6))
    if four:
        pay("fourth single", (12, 21), start=45)
    original = pay("redeem", (13, 14) if four else (12, 13), start=39)
    q = pay("prepare ten", original[:2], start=51)
    y = pay("second double", original[2:4], start=57)
    pay("later loss", (q[0], y[0]), start=63)
    return tuple(rows), {"remainder": original[2:], "first_double": q, "earlier_watch": (7, 14),
                         "earlier_receipt": receipt, "later_watch": pair(original[4], q[1])}


def slot_of(rows, role):
    return next(i for i, row in enumerate(rows, 1) if row.role == role)


def equal_allowed(a, b):
    assert a.live == b.live
    diagram, missing_a = R.missing_diagram(a)
    other, missing_b = R.missing_diagram(b)
    return missing_a == other.copy_to(missing_b, diagram)


def prepared_ten(state, names):
    old, receipt = names["remainder"], names["first_double"]
    present = old + receipt
    diagram, missing = BASE.FAN.local_factor(state, present)
    assert missing == diagram.all((diagram.weight(old, (1, 2, 3)), diagram.weight(receipt, (1, 2, 3, 4, 5)),
                                   diagram.parity(present, 1)))
    return diagram.count(missing, present)


def entrance_parities(state, names):
    # One internal payment has toggled the sum on the descendants of the original six.
    present = names["remainder"] + names["first_double"]
    diagram, missing = R.missing_diagram(state)
    return [q for q in (0, 1) if diagram.both(missing, diagram.parity(present, 1 ^ q))]


def raw_payments(rows, omitted_slot):
    retained = []
    for i, row in enumerate(rows, 1):
        if i == omitted_slot:
            continue
        raw = MissingQuery(retained)
        assert set(row.pair) <= raw.live and raw.offered(row.pair), (i, row)
        retained.append(row)
    return len(retained)


def raw_watch(rows, slot, watched, omitted_slot=None):
    result = []
    for end in (slot - 1, slot):
        retained = [row for i, row in enumerate(rows[:end], 1) if i != omitted_slot]
        answer = MissingQuery(retained).offered(watched)
        result.append("written" if answer else "refused")
    return result


def inspect(seed, rows, names, carries):
    actual, physical = legal(seed, rows)
    e, f = (slot_of(rows, role) for role in ("earlier loss", "later loss"))
    cut_ten = slot_of(rows, "second double")-1
    deleted = rows[e-1]
    other, _ = BASE.turn(seed, rows, (deleted.role,))
    assert len(other) == len(actual)
    BASE.row_correspondence(actual[-1], other[-1], (deleted,))
    ten = names["remainder"] + names["first_double"]
    first_ten = max(e, slot_of(rows, "prepare ten"))
    expected_omitted = ["written", "written" if carries else "refused"]
    tests = ((actual, e, names["earlier_watch"], None, ["written", "refused"]),
             (actual, f, names["later_watch"], None, ["written", "refused"]),
             (other, f, names["later_watch"], e, expected_omitted))
    for tape, slot, watch, omitted, expect in tests:
        assert [literal_watch(state, watch) for state in tape[slot-1:slot+1]] == expect
        assert raw_watch(rows, slot, watch, omitted) == expect
    sat_counts = [raw_payments(rows, omission) for omission in (None, e)]
    assert set(names["earlier_receipt"]) <= actual[-1].live
    assert literal_watch(actual[-1], names["earlier_receipt"][:2]) == "written"
    assert literal_watch(other[-1], names["earlier_receipt"][:2]) == "unavailable"
    before_f, after_f = (Cut.of(state) for state in actual[f-1:f+1])
    omitted_before, omitted_after = (Cut.of(state) for state in other[f-1:f+1])
    losses = lost_pairs(before_f, after_f)
    restored = losses & omitted_before.offers & omitted_after.offers
    assert (names["later_watch"] in restored) == carries
    assert entrance_parities(actual[cut_ten], names) == [0]
    assert entrance_parities(other[cut_ten], names) == ([0, 1] if carries else [0])
    for slot in {first_ten, cut_ten}:
        at_ten = Cut.of(actual[slot])
        assert frozenset(ten) in map(frozenset, READER.components(at_ten.state.live, at_ten.offers))
        assert prepared_ten(at_ten.state, names) == 432
    loss_part = next(group for group in READER.components(before_f.state.live, before_f.offers)
                     if set(rows[f-1].pair) <= set(group))
    assert len(loss_part) == 14
    return actual, other, {"rows": {row.role: row.row for row in rows}, "earlier_loss": e,
                           "earlier_watch": names["earlier_watch"], "earlier_receipt": names["earlier_receipt"],
                           "later_loss": f, "later_watch": names["later_watch"],
                           "actual_earlier_and_later_verdicts": [tests[0][-1], tests[1][-1]],
                           "later_verdict_on_omission": expected_omitted,
                           "all_actual_births_pass_K1_K2_K3": all(r["whole_K1_K2_K3"] == [True, True, True] for r in physical),
                           "raw_SAT_actual_and_retained_payments": sat_counts,
                           "first_prepared_ten_cut": first_ten, "cut_ten": cut_ten, "prepared_ten": ten,
                           "missing_words_on_prepared_ten": prepared_ten(actual[cut_ten], names),
                           "omitted_ten_entrance_parities": entrance_parities(other[cut_ten], names),
                           "actual_receipt_pair_omitted_receipt_pair": ["written", "unavailable"],
                           "actual_lost_pairs": len(losses), "restored_pairs": len(restored)}


def census_ten(state, rows, names, pilot):
    before = Cut.of(state)
    old, receipt = names["remainder"], names["first_double"]
    patterns = {"within four": tuple(combinations(old, 2)), "within six": tuple(combinations(receipt, 2)),
                "cross four and six": tuple(product(old, receipt))}
    summary = {}
    for kind, choices in patterns.items():
        recorded = []
        for i, inputs in enumerate(choices[:1] if pilot else choices):
            row = R.step("first service of ten", inputs, 7900)
            paid, verdict = R.attempt(state, row)
            assert paid is not None and verdict["whole_K1_K2_K3"] == [True, True, True]
            assert not lost_pairs(before, Cut.of(paid))
            raw_checks = 0
            if i == 0:
                raw = MissingQuery((*rows, row))
                pairs = tuple(combinations((set(old + receipt) - set(inputs)), 2))
                assert all(raw.offered(watch) for watch in pairs)
                raw_checks = len(pairs)
            recorded.append({"inputs": inputs, "actual_survivor_losses": 0, "independent_local_SAT_trials": raw_checks})
        summary[kind] = recorded
    return summary


def first_intervention(seed, rows, names, e, f):
    row = R.step("pay from earlier receipt", names["earlier_receipt"][:2], 7900)
    real = rows[:f-1] + (row,) + rows[f-1:]
    actual, _ = legal(seed, real)
    assert [literal_watch(cut, names["later_watch"]) for cut in actual[-2:]] == ["written", "refused"]
    omitted, attempts = BASE.turn(seed, real, (rows[e-1].role,))
    assert len(omitted) == f and attempts[-1]["status"] == "unavailable" and attempts[-1]["role"] == row.role
    return {"row": row.row, "actual_later_watch_still_lost": True, "omission_block": attempts[-1]}


def shared_exterior(actual, positive, rows, names):
    local = set(names["remainder"] + names["first_double"])
    for birth in rows[-2:]:
        assert set(birth.pair) <= local
        local.difference_update(birth.pair)
        local.update(birth.output)
    fixed = sorted((actual.live & positive.live) - local)
    actual_diagram, actual_missing = R.missing_diagram(actual)
    exterior, actual_words = R.FIRST.project(actual_diagram, actual_missing, fixed)
    d, missing = R.missing_diagram(positive)
    a, b = names["later_watch"]
    for y in (0, 1):
        first = d.fix(d.fix(missing, a, 0), b, y)
        second = d.fix(d.fix(missing, a, 1), b, 1-y)
        witness_diagram, compatible = R.FIRST.project(d, d.both(first, second), fixed)
        common = exterior.both(actual_words, witness_diagram.copy_to(compatible, exterior))
        if common:
            return {"common_exterior_names": fixed, "word": exterior.example(common, fixed),
                    "pair_flip_on_positive_omission": [[0, y], [1, 1-y]]}
    return None


def run(pilot):
    seed = R.POLICY.seed()
    actual, omitted, rows_by_bit, report = {}, {}, {}, {}
    for bit in (0, 1):
        rows, names = matched_plan(bit)
        rows_by_bit[bit] = rows
        actual[bit], omitted[bit], answer = inspect(seed, rows, names, bool(bit))
        private = rows[slot_of(rows, "private V")-1]
        producer = next(row for row in rows if set(private.pair) <= set(row.output))
        source = rows[answer["earlier_loss"]-1]
        shares = len(set(producer.output) & set(source.pair))
        assert shares == bit
        answer["V_input_supplier_supplied_an_input_to_earlier_loss"] = bool(shares)
        if not pilot:
            answer["paid_receipt_control"] = first_intervention(seed, rows, names, answer["earlier_loss"], answer["later_loss"])
        report[str(bit)] = answer
    cut = report["0"]["cut_ten"]
    e = report["0"]["earlier_loss"]
    distinct = slot_of(rows_by_bit[0], "private L")
    assert not equal_allowed(actual[0][distinct], actual[1][distinct])
    matches = {i: equal_allowed(actual[0][i], actual[1][i]) for i in (e-1, e, cut, cut+1, cut+2)}
    assert all(matches.values())
    assert set(map(frozenset, actual[0][cut].roster)) != set(map(frozenset, actual[1][cut].roster))
    out = {"matched_preparations": report, "whole_actual_relations_equal_by_identity": matches,
           "whole_relations_differ_immediately_after_three_private_payments": True,
           "physical_rows_differ": True,
           "first_service_census": census_ten(actual[0][cut], rows_by_bit[0][:cut], names, pilot)}
    if pilot:
        return out
    out["fixed_common_exterior_after_later_loss"] = shared_exterior(actual[1][-1], omitted[1][-1], rows_by_bit[1], names)
    assert out["fixed_common_exterior_after_later_loss"] is not None
    alternate = {}
    for bit in (0, 1):
        late, labels = matched_plan(bit, early=False)
        states, _, receipts = inspect(seed, late, labels, bool(bit))
        k = receipts["cut_ten"]
        assert k == cut
        same = {slot: equal_allowed(actual[bit][slot], states[slot]) for slot in range(k, len(states))}
        assert all(same.values())
        alternate[str(bit)] = {"prepare_ten_at": slot_of(late, "prepare ten"), "matching_actual_cuts": same,
                               "same_later_omission_verdict": receipts["later_verdict_on_omission"],
                               "physical_order": [row.role for row in late]}
    out["delayed_first_double_control"] = alternate
    out["three_four_singles_local_control"] = {}
    for four in (False, True):
        local, labels = singles_plan(four)
        _, _, scored = inspect(seed, local, labels, not four)
        out["three_four_singles_local_control"]["four" if four else "three"] = scored
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.pilot), indent=2))
