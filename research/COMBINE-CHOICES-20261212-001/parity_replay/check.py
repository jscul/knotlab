"""Physical replay of the two-copy running parity prescription."""

import argparse
import importlib.util
import json
from dataclasses import dataclass
from itertools import product
from pathlib import Path


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
SPEC = importlib.util.spec_from_file_location(
    "physical_replacement_replay", RESEARCH / "WHICH-CHOICE-20261212-001/combination/replay.py"
)
R = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(R)
OPENING = ((1, 2), (3, 9), (4, 10), (5, 11), (15, 21), (16, 22), (17, 23))


class Layout:
    def __init__(self, round_number):
        self.next_name = 1000 + 400*round_number

    def birth(self, role, *pair):
        result = R.step(role, pair, self.next_name)
        self.next_name += 6
        return result


@dataclass(frozen=True)
class Plan:
    pre: tuple
    marker: object
    input_pair: tuple
    copies: tuple
    two_gates: tuple
    to_last_gate: tuple
    last_gate: tuple
    reports: tuple
    keep: tuple
    ten: tuple


def make_plan(reserves, n):
    reserve, other, a_one, a_zero = reserves
    new = Layout(n)
    r_cross = [new.birth(f"reserve cross {i+1}", reserve[i], other[i]) for i in range(3)]
    b_one, b_zero, spare = [b.output for b in r_cross]
    r_prime = new.birth("kept reserve", other[3], spare[0])

    def prepare_source(label, p_one, p_zero):
        f = new.birth(f"F_{label}", p_one[1], p_zero[1])
        t = new.birth(f"T_{label}", p_one[2], p_zero[2])
        d_zero = new.birth(f"D_{label}^0", p_one[4], p_one[5])
        d_one = new.birth(f"D_{label}^1", p_zero[4], p_zero[5])
        return f, t, d_zero, d_one

    memory = prepare_source("A", a_one, a_zero)
    entering = prepare_source("B", b_one, b_zero)
    pre = (*r_cross, r_prime, *memory, *entering)
    marker = new.birth("ten marker", *entering[2].output[2:4])
    inputs = (new.birth("input zero", reserve[4], b_zero[0]), new.birth("input one", reserve[3], b_one[0]))
    destinations = [(source[0].output, source[1].output) for source in (memory, entering)]
    copies = []
    for i, (h, j) in enumerate(destinations):
        for k, source in enumerate((memory, entering)):
            options = []
            for value in (0, 1):
                emitted = value ^ i
                target = h if emitted else j
                options.append(new.birth(f"copy {'AB'[k]} {i+1} from {value}", source[2+value].output[i], target[k]))
            copies.append(tuple(options))

    def prepare_gate(i, h, j, extra):
        return (new.birth(f"F{i}", h[2], j[2]), new.birth(f"T{i}", extra, j[3]),
                new.birth(f"W{i}", h[4], h[5]), new.birth(f"V{i}", j[4], j[5]))

    first, second = [prepare_gate(i+1, *groups, spare[i+1]) for i, groups in enumerate(destinations)]
    h, j = first[0].output, first[1].output
    to_last = []
    for i, gate in enumerate((first, second)):
        w, v = gate[2].output, gate[3].output
        to_last.append((new.birth(f"feed gate {i+1} from zero", w[0], h[i]),
                        new.birth(f"feed gate {i+1} from one", v[0], j[i])))
    last = prepare_gate(3, h, j, second[0].output[0])
    f3, t3, w3, v3 = [b.output for b in last]
    reports = (new.birth("pay result zero", w3[0], f3[0]), new.birth("pay result one", v3[0], t3[0]))
    decisions = (*inputs, *(b for pair in copies for b in pair), *(b for pair in to_last for b in pair), *reports)
    earlier_inputs_or_outputs = {x for b in decisions for x in b.pair + b.output}
    assert all(earlier_inputs_or_outputs.isdisjoint(b.pair) for b in (*pre, marker, *first, *second, *last))
    quiet = entering[2].output[:2] + entering[2].output[4:] + marker.output
    return Plan(pre, marker, inputs, tuple(copies), (first, second), tuple(to_last), last, reports,
                (r_prime.output, second[1].output, t3, f3), quiet)


def write(state, birth):
    assert set(birth.pair) <= state.live, (birth.role, birth.pair, sorted(state.live))
    return R.write(state, birth)


def consecutive(state, births):
    taken = []
    for birth in births:
        state, receipt = write(state, birth)
        taken.append(receipt)
    return state, taken


def permission(state, births):
    d, h = R.missing_diagram(state)
    assert all(set(birth.pair) <= state.live for birth in births)
    return [R.POLICY.joint(d, h, [b.pair]) for b in births]


def choose(state, options, value, free=False):
    actual = permission(state, options)
    expected = [True, True] if free else [value == 0, value == 1]
    assert actual == expected, ([(b.role, b.pair) for b in options], value, expected, actual)
    if free:
        d, h = R.missing_diagram(state)
        assert not R.POLICY.joint(d, h, [b.pair for b in options])
    after, receipt = write(state, options[value])
    return after, {"options": [b.pair for b in options], "observed": actual, "paid": receipt}


def test_two(state, first, second, expected, joint):
    assert len(set(first.pair + second.pair)) == 4
    assert permission(state, (first, second)) == expected
    d, h = R.missing_diagram(state)
    assert R.POLICY.joint(d, h, [first.pair, second.pair]) == joint
    orders = []
    destinations = []
    for a, b, good in ((first, second, expected[0]), (second, first, expected[1])):
        at, one = R.attempt(state, a)
        assert (at is not None) == good
        verdicts = [one["whole_K1_K2_K3"]]
        end = None
        if at is not None:
            end, two = R.attempt(at, b)
            verdicts.append(two["whole_K1_K2_K3"])
        assert (end is not None) == joint
        orders.append(verdicts)
        destinations.append(end)
    if joint:
        assert R.exact_equality(*destinations)
    return {"proposals": [first.pair, second.pair], "individual": expected, "joint": joint, "orders": orders}


def part_reading(state, expected):
    d, h = R.missing_diagram(state)
    offered = R.FIRST.READER.meeting_pairs(d, h, tuple(sorted(state.live)))
    parts = R.FIRST.READER.components(state.live, offered)
    tens = {tuple(sorted(p)) for p in parts if len(p) == 10}
    by_names = {tuple(sorted(g)): g for g in expected}
    assert tens == by_names.keys(), (sorted(map(len, parts)), sorted(tens), sorted(by_names))
    for group in by_names.values():
        inside, exterior = h, h
        selected = set(group)
        for n in sorted(state.live):
            if n in selected:
                exterior = d.hide(exterior, n)
            else:
                inside = d.hide(inside, n)
        four, six = group[:4], group[4:]
        pattern = d.all((d.weight(four, (1, 2, 3)), d.weight(six, (1, 2, 3, 4, 5)), d.parity(group, 1)))
        assert inside == pattern and h == d.both(exterior, inside)
        assert d.count(inside, selected) == 432
    return {"component_sizes": sorted(map(len, parts), reverse=True), "ten_count": len(tens),
            "ten_names": sorted(tens)}


def opening(bit):
    state, prep = R.opening(OPENING)
    a, b = R.fresh(27), R.fresh(33)
    options = (R.step("opening zero", (6, b[0]), 60), R.step("opening one", (7, a[0]), 66))
    state, decision = choose(state, options, bit, free=True)
    child, rival = R.attempt(state, options[1-bit])
    assert child is None
    return state, (R.fresh(39), R.fresh(45), a, b), {"preparation": prep, "choice": decision, "refused_rival": rival}


def copy_values(board, plan, a, b, reverse_check):
    stage = board
    receipts = []
    for options, value in zip(plan.copies, (a, b, a, b)):
        stage, used = choose(stage, options, value)
        receipts.append(used)
    if reverse_check:
        reversed_board, _ = consecutive(board, [pair[value] for pair, value in reversed(list(zip(plan.copies, (a, b, a, b))))])
        assert R.exact_equality(stage, reversed_board)
    return stage, receipts


def conflict_after_omission(without, with_value, first, second, actual_value):
    responses = []
    for v in (0, 1):
        a, b = first[v], second[1-v]
        lost = test_two(with_value, a, b, [v == actual_value, 1-v == actual_value], False)
        restored = test_two(without, a, b, [True, True], True)
        responses.append({"inconsistent_source_values": [v, 1-v], "upstream_paid": lost, "upstream_withheld": restored})
    return responses


def final_omissions(before, plan, results):
    omitted = []
    for leave_out in ((0,), (1,), (0, 1)):
        kept = [i for i in range(2) if i not in leave_out]
        stage, _ = consecutive(before, [plan.to_last_gate[i][results[i]] for i in kept])
        stage, _ = consecutive(stage, plan.last_gate)
        h = sum(1-results[i] for i in kept)
        j = sum(results[i] for i in kept)
        expected = [h <= 1, j == 0]
        omitted.append({"omitted_deliveries": [i+1 for i in leave_out],
                        "reports": test_two(stage, *plan.reports, expected, all(expected))})
    return omitted


def execute_round(state, plan, a, b, prior_marks, initial, marked=True, controls=True, prior_without=None):
    pre, prep = consecutive(state, plan.pre)
    before_free = pre
    marker = None
    if marked:
        before_free, marker = write(pre, plan.marker)
    board, input_receipt = choose(before_free, plan.input_pair, b, free=True)
    designated = prior_marks + ((plan.ten,) if marked and b else ())
    after_input = part_reading(board, designated) if marked else None
    if marked:
        after_input["running_value_from_tens_and_initial"] = initial ^ (after_input["ten_count"] % 2)
        assert after_input["running_value_from_tens_and_initial"] == a ^ b
    copied, receipts = copy_values(board, plan, a, b, controls)
    response = {"preparation": prep, "marker": marker, "input": input_receipt,
                "copy_receipts": receipts, "reverse_copy_order_has_same_relation": controls,
                "after_free_input": after_input}
    if controls:
        # The input can precede all of its preparations and the marker using these same names.
        early, _ = consecutive(state, plan.pre[:4])
        early, _ = write(early, plan.input_pair[b])
        early, _ = consecutive(early, plan.pre[4:])
        if marked:
            early, _ = write(early, plan.marker)
        assert R.exact_equality(board, early)
        response["input_before_preparations_and_marker_same_relation"] = True

        keep_other = [plan.copies[i][a] for i in (0, 2)]
        omitted, _ = consecutive(before_free, keep_other)
        intact, _ = consecutive(board, keep_other)
        response["new_input_omitted"] = conflict_after_omission(omitted, intact, plan.copies[1], plan.copies[3], b)
        if prior_without is not None:
            held, _ = consecutive(prior_without, plan.pre)
            if marked:
                held, _ = write(held, plan.marker)
            held, _ = write(held, plan.input_pair[b])
            keep_other = [plan.copies[i][b] for i in (1, 3)]
            held, _ = consecutive(held, keep_other)
            intact, _ = consecutive(board, keep_other)
            response["earlier_running_receipt_omitted"] = conflict_after_omission(held, intact, plan.copies[0], plan.copies[2], a)

    parts, ready = consecutive(copied, (*plan.two_gates[0], *plan.two_gates[1]))
    results = (a & b, (1-a) & (1-b))
    response["first_two_gate_preparations"] = ready
    stage = parts
    deliveries = []
    for options, value in zip(plan.to_last_gate, results):
        stage, used = choose(stage, options, value)
        deliveries.append(used)
    response["complements_delivered"] = [1-x for x in results]
    response["deliveries_to_last_gate"] = deliveries
    if controls:
        response["withheld_delivery_controls"] = final_omissions(parts, plan, results)
    before_last, preceding = consecutive(stage, plan.last_gate)
    finished, report = choose(before_last, plan.reports, a ^ b)
    assert len(finished.roster) - len(state.roster) == 32 + int(marked)
    response.update(last_preparation=preceding, final_report=report)
    if marked:
        response["at_end"] = part_reading(finished, designated)
        response["running_value_from_tens_and_initial"] = initial ^ (response["at_end"]["ten_count"] % 2)
        assert response["running_value_from_tens_and_initial"] == a ^ b
    return finished, before_last, designated, response


def fixed_common_names(cases):
    def rows(record):
        births = [*record["preparation"], record["marker"], *record["first_two_gate_preparations"], *record["last_preparation"]]
        return [(birth["inputs"], birth["fresh_output"]) for birth in births]

    def alternatives(record):
        decisions = [record["input"], *record["copy_receipts"], *record["deliveries_to_last_gate"], record["final_report"]]
        return [offered["options"] for offered in decisions]

    reference = rows(cases[0])
    assert all(rows(case) == reference for case in cases)
    assert all(alternatives(case) == alternatives(cases[0]) for case in cases)


def pivotal_cases(reports):
    sole = {k: v["final_report"]["observed"].index(True) for k, v in reports.items()}
    pairs = 0
    for word, answer in sole.items():
        for i, bit in enumerate(word):
            if bit == "0":
                other = word[:i] + "1" + word[i+1:]
                assert sole[other] == 1-answer
                pairs += 1
    return {"actual_single_permissions": sole, "single_bit_changes_checked": pairs}


def run(depth, pilot):
    results = {}
    for initial in ((0,) if pilot else (0, 1)):
        state, reserves, opened = opening(initial)
        plan = make_plan(reserves, 1)
        for first in ((1,) if pilot else (0, 1)):
            finished, before_result, tens, receipt = execute_round(state, plan, initial, first, (), initial, controls=not pilot)
            entry = {"opening": opened, "round_one": receipt}
            if not pilot:
                _, _, _, no_marker = execute_round(state, plan, initial, first, (), initial, marked=False)
                entry["unmarked_reversal_has_same_relation"] = no_marker["reverse_copy_order_has_same_relation"]
                entry["unmarked_final_report"] = no_marker["final_report"]
            if depth == 2 and not pilot:
                next_plan = make_plan(plan.keep, 2)
                entry["round_two"] = {}
                for second in (0, 1):
                    _, _, _, report = execute_round(finished, next_plan, initial ^ first, second, tens, initial,
                                                    prior_without=before_result)
                    entry["round_two"][second] = report
            results[f"{initial}{first}"] = entry
    result = {"histories": results, "depth": 1 if pilot else depth, "pilot": pilot}
    if not pilot:
        first = {word: entry["round_one"] for word, entry in results.items()}
        fixed_common_names(list(first.values()))
        result["first_round_truth_table"] = pivotal_cases(first)
        if depth == 2:
            second = {word+str(b): receipt for word, entry in results.items() for b, receipt in entry["round_two"].items()}
            fixed_common_names(list(second.values()))
            result["second_round_truth_table"] = pivotal_cases(second)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--depth", choices=(1, 2), type=int, default=2)
    args = parser.parse_args()
    print(json.dumps(run(args.depth, args.pilot), indent=2))
