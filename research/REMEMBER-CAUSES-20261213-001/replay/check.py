"""Physical histories with identical present states and different omission answers."""

import argparse
import importlib.util
import json
import sys
from dataclasses import dataclass, replace
from itertools import product
from pathlib import Path

from knotlab.knots import check_knot
from knotlab.relations import Relation


HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parents[1] / "REBUILD-SPLITS-20261213-001/replay/check.py"
SPEC = importlib.util.spec_from_file_location("previous_named_replay", PREVIOUS)
BASE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(BASE)
R = BASE.R


@dataclass(frozen=True)
class Mark:
    high_slot: int
    loss_watch: tuple[int, int]
    settled_slot: int
    odd_families: tuple


@dataclass(frozen=True)
class Plan:
    bits: tuple[int, ...]
    rows: tuple
    marks: tuple[Mark, ...]
    final_sixes: tuple
    final_watch: tuple[int, int]


def seed_check():
    seed = R.POLICY.seed()
    names = tuple(sorted(seed.live))
    allowed = frozenset(
        word for word in product((False, True), repeat=len(names))
        if seed.dd.evaluate(seed.allowed, dict(zip(names, word)))
    )
    assert allowed == {word for word in product((False, True), repeat=8) if sum(word) in (0, 1, 3, 5, 7, 8)}
    relation = Relation(tuple(map(str, names)), allowed)
    report = check_knot(relation, relation.variables[:-1], relation.variables[-1])
    assert report.is_knot
    return {"names": names, "allowed_words": len(allowed),
            "KnotLab_K1_K2_K3": [report.binding, report.loss_on_erasure, report.coexistence]}


def plan(bits):
    add = BASE.birth_factory()
    rows = []

    def emit(label, pair):
        step = add(label, pair)
        rows.append(step)
        return step.output

    q = emit("opening double", (1, 2))

    def high(source, label):
        b = emit(f"{label} B", source[:2])
        d = emit(f"{label} D", source[2:4])
        c = emit(f"{label} C", source[4:])
        p = emit(f"{label} P", b[:2])
        s = emit(f"{label} S", b[2:4])
        t = emit(f"{label} T", p[:2])
        w = emit(f"{label} W", (b[4], p[2]))
        emit(f"{label} row eight", (t[0], w[0]))
        emit(f"{label} high", (s[0], p[3]))
        return d, c, s, t, (p[4], w[2])

    def filter_odd(source, label):
        x = emit(f"{label} X", source[:2])
        y = emit(f"{label} Y", source[2:4])
        z = emit(f"{label} cross its outputs", (x[0], y[0]))
        h = emit(f"{label} pay the odd-only pair", (source[4], x[1]))
        return source[5:] + x[2:] + y[1:] + z + h

    q, reserve, _, _, _ = high(q, "common parent")
    marks = []
    for i, bit in enumerate(bits, 1):
        label = f"marked cell {i}"
        q, collateral, s, t, watch = high(q, label)
        high_slot = len(rows)
        pair_u, pair_v = (s[1:3], t[1:3]) if bit else ((s[1], t[1]), (s[2], t[2]))
        u = emit(f"{label} pair for U", pair_u)
        v = emit(f"{label} pair for V", pair_v)
        u_family = filter_odd(u, f"{label} U")
        v_family = filter_odd(v, f"{label} V")
        assert len(rows) - high_slot == 10
        marks.append(Mark(high_slot, watch, len(rows), (u_family, v_family)))

    emit("final loss", (reserve[0], 3))
    assert len(rows) == 11 + 19 * len(bits)
    return Plan(bits, tuple(rows), tuple(marks), (q, collateral), (q[0], collateral[0]))


def legal_tape(seed, rows, omitted=()):
    cuts, receipts = BASE.turn(seed, rows, omitted)
    assert len(cuts) == len(rows) + 1, (omitted, len(cuts), receipts[-1])
    return cuts


def watch(cuts, slot, pair, after):
    verdict = [BASE.read(cuts[slot - 1], pair, "written"), BASE.read(cuts[slot], pair, after)]
    return {"slot": slot, "pair": pair, "before_after": verdict}


def parity_support(state, groups):
    d, missing = R.missing_diagram(state)
    assert set().union(*map(set, groups)) <= state.live
    result = []
    for bits in product((0, 1), repeat=len(groups)):
        constraint = d.all(d.parity(group, b) for group, b in zip(groups, bits))
        if d.both(missing, constraint):
            result.append("".join(map(str, bits)))
    return result


def settled_filters(cuts, marks):
    support = [parity_support(cuts[mark.settled_slot], mark.odd_families) for mark in marks]
    assert support == [["11"] for _ in marks]
    return support


def same_supplier(before, pair):
    suppliers = [next(i for i, row in enumerate(before.roster) if n in row) for n in pair]
    assert set(pair) <= before.live
    return len(set(suppliers)) == 1


def check_opening(state):
    q, spare_group = tuple(range(9, 15)), tuple(range(3, 9))
    d, missing = R.missing_diagram(state)
    expected = d.all((d.weight(q, range(1, 6)), d.weight(spare_group, range(1, 6)), d.parity(state.live, 1)))
    assert expected == missing


def trace(plan, actual):
    final_parities = [parity_support(state, plan.final_sixes) for state in actual[-2:]]
    assert final_parities == [["00", "01", "10"], ["00"]]
    records = {"actual_rows": [row.row for row in plan.rows],
               "actual_retained_births_passing_K1_K2_K3": len(plan.rows),
               "earlier_watched_losses": [watch(actual, m.high_slot, m.loss_watch, "refused") for m in plan.marks],
               "actual_filter_effective_parity_support": settled_filters(actual, plan.marks),
               "actual_final_six_parities_before_after": final_parities,
               "actual_final_loss": watch(actual, len(plan.rows), plan.final_watch, "refused"),
               "single_omission_answers": []}
    omissions = []
    for mark, bit in zip(plan.marks, plan.bits):
        start = mark.high_slot - 1
        high = plan.rows[start]
        pair_u = plan.rows[start + 1].pair
        identity = same_supplier(actual[mark.high_slot], pair_u)
        assert identity == bool(bit)
        omission_tail = legal_tape(actual[start], plan.rows[start:], (high.role,))
        omitted = actual[:start] + omission_tail
        BASE.row_correspondence(actual[-1], omitted[-1], (high,))
        assert set(high.pair) <= omitted[-1].live
        read = watch(omitted, len(plan.rows), plan.final_watch, "written" if bit else "refused")
        support = parity_support(omitted[-1], plan.final_sixes)
        assert support == (["00", "01", "10"] if bit else ["00"]), (bit, support)
        receipt_pair = high.output[:2]
        BASE.read(actual[-1], receipt_pair, "written")
        BASE.read(omitted[-1], receipt_pair, "unavailable")
        records["single_omission_answers"].append({
            "earlier_slot": mark.high_slot, "earlier_row": high.row,
            "pairing_first_two_names_have_same_physical_supplier": identity,
            "all_other_rows_retained": True, "final_trial": read, "final_six_parities": support,
            "actual_receipt_meeting": receipt_pair, "same_trial_if_omitted": "unavailable",
            "omitted_filter_effective_parity_support": settled_filters(omitted, plan.marks),
        })
        omissions.append(omitted)
    return records, omissions


def matches_after_renaming(source, target, names):
    def rename(n):
        return names.get(n, n)

    assert {rename(n) for n in source.live} == target.live
    prior, prior_missing = R.missing_diagram(source)
    current, current_missing = R.missing_diagram(target)
    transferred = {0: 0, 1: 1}
    for root in prior.reachable(prior_missing):
        n, lo, hi = prior.nodes[root]
        variable = current.node(rename(n), 0, 1)
        transferred[root] = current.either(current.both(current.negate(variable), transferred[lo]),
                                           current.both(variable, transferred[hi]))
    return transferred[prior_missing] == current_missing


def renamed(plan):
    names = {a: b for row in plan.rows for a, b in zip(row.output, reversed(row.output))}

    def mapped(group):
        return tuple(names.get(n, n) for n in group)

    rows = tuple(replace(row, pair=mapped(row.pair), output=mapped(row.output)) for row in plan.rows)
    marks = tuple(replace(mark, loss_watch=mapped(mark.loss_watch),
                          odd_families=tuple(mapped(group) for group in mark.odd_families)) for mark in plan.marks)
    return Plan(plan.bits, rows, marks, tuple(mapped(six) for six in plan.final_sixes), mapped(plan.final_watch)), names


def rename_control(plan, actual, omitted):
    renamed_plan, names = renamed(plan)
    renamed_actual = legal_tape(R.POLICY.seed(), renamed_plan.rows)
    readings, renamed_omitted = trace(renamed_plan, renamed_actual)
    slots = [mark.settled_slot for mark in plan.marks] + [len(plan.rows)]
    assert all(matches_after_renaming(actual[i], renamed_actual[i], names) for i in slots)
    assert all(matches_after_renaming(a[-1], b[-1], names) for a, b in zip(omitted, renamed_omitted))
    return {"receipt_slot_reversal": names, "matched_full_actual_cuts": slots,
            "matched_full_final_relations_under_each_omission": True, "renamed_replay": readings}


def run(bits):
    seed = R.POLICY.seed()
    actual_records = {}
    reference_board = None
    reference_plan = None
    rename_result = None
    for word in product((0, 1), repeat=bits):
        labelled = "".join(map(str, word))
        case = plan(word)
        actual = legal_tape(seed, case.rows)
        slots = [m.settled_slot for m in case.marks] + [len(case.rows)]
        if reference_board is None:
            reference_board, reference_plan = actual, case
            check_opening(actual[1])
        assert [row.output for row in case.rows] == [row.output for row in reference_plan.rows]
        assert case.final_watch == reference_plan.final_watch and case.rows[-1] == reference_plan.rows[-1]
        for mark, fixed in zip(case.marks, reference_plan.marks):
            assert mark == fixed and case.rows[mark.high_slot - 1] == reference_plan.rows[fixed.high_slot - 1]
        assert all(R.exact_equality(reference_board[i], actual[i]) for i in slots)
        assert R.exact_equality(reference_board[-2], actual[-2])
        for mark, bit in zip(case.marks, word):
            assert R.exact_equality(reference_board[mark.high_slot + 1], actual[mark.high_slot + 1]) == (bit == 0)

        record, omissions = trace(case, actual)
        record["whole_relation_equal_to_all_crosses_on_identical_names_at_cuts"] = slots
        if bits <= 2 and word == (0,) * (bits - 1) + (1,):
            rename_result = rename_control(case, actual, omissions)
        actual_records[labelled] = record
    return {"bits": bits, "physical_seed": seed_check(), "births_after_seed": len(reference_board)-1,
            "all_actual_histories": actual_records, "pure_renaming_control": rename_result}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bits", type=int, choices=(1, 2, 3), default=2)
    args = parser.parse_args()
    sys.setrecursionlimit(max(sys.getrecursionlimit(), 6000))
    print(json.dumps(run(args.bits), indent=2))
