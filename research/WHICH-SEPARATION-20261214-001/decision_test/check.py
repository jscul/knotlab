"""Cross-check the finite criterion on small tables and one physical link."""

import argparse
from dataclasses import replace
from fractions import Fraction
from itertools import product
import json
from math import prod
from pathlib import Path
import sys

from decision import MissingTable, Shape, candidates, labelled_shapes, scan, scores


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "sole"))
from runs import baseline, build
from prepare import Decisions, Payment, apply, each, exact_factor, mixed, offers, ordinary, parity, six
from replay import Stage


def model_words(diagram, node, names):
    """Enumerate finite models as little-endian bit words on ordered names."""
    def visit(current, i, partial):
        if current == 0:
            return
        if current == 1:
            for end in range(1 << (len(names) - i)):
                yield partial | (end << i)
            return
        assert diagram.nodes[current][0] >= names[i]
        low, high = diagram.branches_at(current, names[i])
        yield from visit(low, i + 1, partial)
        yield from visit(high, i + 1, partial | (1 << i))

    yield from visit(node, 0, 0)


def from_primitive(diagram, stage, common):
    names = tuple(sorted(stage.live))
    return MissingTable.from_words(names, common, model_words(diagram, diagram.negate(stage.allowed), names))


def bdd_pass(diagram, stage, shape):
    """Find an exterior after excluding every bad filling of a whole fiber."""
    common = {n for cell in shape.cells for n in cell}
    options = [tuple(parity(diagram, cell, p) for p in ((0,) if cell in shape.zero_only else (0, 1))) for cell in shape.cells]
    for constraints in product(*options):
        fiber = each(diagram, constraints)
        assert fiber != 0
        bad_exteriors = diagram.forget(diagram.conjoin(fiber, stage.allowed), common)
        if bad_exteriors != 1:
            return True
    return False


def shape_from_tape(common, tape):
    """Compute physical ancestry cells and their free-input parity supports."""
    parent = {n: n for n in common}
    source = parent.copy()
    attached = []

    def root(n):
        while parent[n] != n:
            n = parent[n]
        return n

    for row in tape:
        a, b = (root(source[n]) for n in row.pair)
        parent[b] = a
        source.update(dict.fromkeys(row.issue, a))
        attached.append(a)
    groups = {}
    for n in common:
        groups.setdefault(root(n), []).append(n)
    cells, zero = [], []
    for key, labels in groups.items():
        cell = tuple(sorted(labels))
        part = [row for row, attachment in zip(tape, attached, strict=True) if root(attachment) == key]
        diagram = Decisions()
        state = Stage((), cell, 0)
        for row in part:
            assert offers(diagram, state, row.pair)
            state = apply(diagram, state, row.pair, row.issue)
            # In the free-input test an exterior can admit old words of both
            # parities. Require fresh mixing explicitly, as in formal fillings.
            source_missing = diagram.conjoin(diagram.negate(state.allowed), mixed(diagram, row.issue))
            state = replace(state, allowed=diagram.negate(source_missing))
        missing = diagram.negate(state.allowed)
        possible = tuple(p for p in (0, 1) if diagram.conjoin(missing, parity(diagram, state.live, (p + len(part)) % 2)))
        assert possible in ((0,), (0, 1))
        cells.append(cell)
        if possible == (0,):
            zero.append(cell)
    return Shape.make(cells, zero)


def table_stage(diagram, names, words):
    """Embed an abstract truth table for a primitive growth check."""
    def build(i, suffix):
        if i == len(names):
            return int(suffix in words)
        return diagram.node(names[i], build(i + 1, suffix), build(i + 1, suffix | (1 << i)))

    return Stage((), names, diagram.negate(build(0, 0)))


def add(diagram, stage, tape):
    for row in tape:
        assert offers(diagram, stage, row.pair), row
        stage = apply(diagram, stage, row.pair, row.issue)
    return stage


def watch_status(diagram, at_cut, prep, birth, watch):
    ready = add(diagram, at_cut, prep)
    after = add(diagram, ready, (birth,))
    assert set(watch) <= set(after.live)
    return offers(diagram, ready, watch), offers(diagram, after, watch)


def verify_tapes(diagram, actual, rival, prep, birth, watch, spent=(), *, include_merges=True):
    common = tuple(sorted(set(actual.live).intersection(rival.live)))
    actual_table = from_primitive(diagram, actual, common)
    rival_table = from_primitive(diagram, rival, common)
    tested_birth = Payment("watched_trial", watch, six(901))
    tapes = {"before": prep, "birth_alone": [*prep, birth], "watch_alone": [*prep, tested_birth],
             "both": [*prep, birth, tested_birth]}
    shapes, results = {}, {}
    for label, tape in tapes.items():
        shape = shape_from_tape(common, tape)
        verdict = scores(actual_table, rival_table, shape)
        flags = tuple(verdict[k] is not None for k in ("actual", "rival"))
        assert flags == tuple(bdd_pass(diagram, stage, shape) for stage in (actual, rival))
        shapes[label] = shape
        results[label] = {"cells": shape.cells, "zero_only": sorted(shape.zero_only), **verdict}
    assert set(spent).isdisjoint(add(diagram, actual, prep).live)
    assert set(spent).isdisjoint(add(diagram, rival, prep).live)
    actual_watch = watch_status(diagram, actual, prep, birth, watch)
    rival_watch = watch_status(diagram, rival, prep, birth, watch)
    assert tuple(results["watch_alone"][side] is not None for side in ("actual", "rival")) == (actual_watch[0], rival_watch[0])
    assert tuple(results["both"][side] is not None for side in ("actual", "rival")) == (actual_watch[1], rival_watch[1]), (
        results, actual_watch, rival_watch)
    found = list(candidates(actual_table, rival_table, shapes["before"], spent, include_merges=include_merges))
    return {"common": common, "exterior_names": {"actual": actual_table.exterior, "rival": rival_table.exterior},
            "spent": spent, "watch": watch, "primitive_watch": {"actual": actual_watch, "rival": rival_watch},
            "shapes": results, "supplied_shape_candidates": found}, actual_table, rival_table


def abstract_positive(name, names, actual_words, rival_words, prep, birth_pair, watch, spent, anticipated):
    d = Decisions()
    actual = table_stage(d, names, actual_words)
    rival = table_stage(d, names, rival_words)
    birth = Payment("actual_test", birth_pair, six(801))
    record, actual_table, rival_table = verify_tapes(d, actual, rival, prep, birth, watch, spent)
    assert record["primitive_watch"] == {"actual": (True, False), "rival": (True, True)}
    assert any(r["kind"] == anticipated for r in record["supplied_shape_candidates"])
    searched = scan(actual_table, rival_table, spent)
    assert searched["counts"][anticipated] > 0
    return {"name": name, "abstract": True, "input_word_sets": {"actual": sorted(actual_words), "rival": sorted(rival_words)},
            "preparation": [(row.pair, row.issue) for row in prep], "paid_pair": birth_pair, "exhaustive": searched, **record}


def shared_cell(n):
    names = tuple(range(1, n + 3))
    even = {w for w in range(1 << len(names)) if w.bit_count() % 2 == 0}
    words = {w for w in even if (w >> n) != 3}
    prep = [Payment("central_first", (1, 2), six(21))]
    start = 21
    if n == 3:
        prep.append(Payment("central_second", (3, 21), six(27)))
        start = 27
    return abstract_positive(f"shared_cell_size_{n}", names, words, even, prep,
                             (start, n + 1), (start + 1, n + 2), names[:n], "two_shared")


def disjoint():
    return abstract_positive("disjoint_cells", (1, 2, 3, 4), {0, 3, 12}, {0, 3, 12, 15}, [],
                             (1, 2), (3, 4), (), "two_disjoint")


def exterior_trap():
    pieces = MissingTable.from_words((1, 2, 3), (1, 2), {1, 6})
    rival = MissingTable.from_words((1, 2, 4), (1, 2), {1, 6})
    wrong_union = MissingTable.from_words((1, 2), (1, 2), {1, 2})
    shape = Shape.make(((1, 2),))
    assert pieces.witness(shape) is None
    assert wrong_union.witness(shape)["cell_parities"] == (1,)
    no_change = scan(pieces, rival)
    assert not no_change["first_witnesses"]
    assert not list(labelled_shapes((1,), (1,)))
    return {"name": "fixed_exterior_negative", "abstract": True, "matched_common": (1, 2),
            "actual_exterior": (3,), "rival_exterior": (4,), "words_each_side": [1, 6],
            "one_cell_passes": False, "wrong_union_witness": wrong_union.witness(shape), "exhaustive": no_change}


def duplicate_edge():
    names = (1, 2, 3, 4)
    d = Decisions()
    actual = table_stage(d, names, {w for w in range(16) if w.bit_count() % 2 == 1})
    rival = table_stage(d, names, {w for w in range(16) if w.bit_count() % 2 == 0})
    prep = [Payment("left", (1, 2), six(21)), Payment("right", (3, 4), six(27))]
    g, h = Payment("first_cross", (21, 27), six(801)), (22, 28)
    trial, _, _ = verify_tapes(d, actual, rival, prep, g, h, names)
    assert trial["primitive_watch"] == {"actual": (True, True), "rival": (True, True)}
    assert trial["shapes"]["birth_alone"]["cells"] == trial["shapes"]["both"]["cells"]
    assert trial["shapes"]["birth_alone"]["zero_only"] == trial["shapes"]["both"]["zero_only"] == []
    assert not trial["supplied_shape_candidates"]
    return {"name": "repeated_edge_same_two_cells", "abstract": True, "paid_pair": g.pair, **trial}


def insufficient_capacity():
    names = (1, 2, 3)
    d = Decisions()
    actual = table_stage(d, names, {0, 3, 5})
    rival = table_stage(d, names, {0, 3, 5, 6})
    one, two = from_primitive(d, actual, names), from_primitive(d, rival, names)
    shape = Shape.make(((1,), (2,), (3,)))
    a, b, c = shape.cells
    a_b, a_c = (a, b), (a, c)
    assert scores(one, two, shape.merge((a_b,)))["actual"] is not None
    assert scores(one, two, shape.merge((a_c,)))["actual"] is not None
    both = scores(one, two, shape.merge((a_b, a_c)))
    assert both["actual"] is None and both["rival"] is not None
    assert not list(candidates(one, two, shape))
    following = add(d, actual, (Payment("pay_first", (1, 2), six(801)),))
    assert set((1, 3)).difference(following.live) == {1}
    return {"name": "one_physical_slot_cannot_pay_twice", "abstract": True, "nominal_joint_test": both,
            "candidate_admitted": False, "missing_second_payer": 1}


def check_siblings(diagram, actual, rival, prep, first_j, first_watch, t_pair, actual_table, rival_table):
    receipt = next(row for row in prep if row.tag == "B_second_1")
    k = receipt.issue
    u, v = six(801), six(807)
    k_tape = Payment("K_double_1", k[:2], u), Payment("K_double_2", k[2:4], v), Payment("K_cross", (u[0], v[0]), six(813))
    second_watch = (k[4], u[2])
    common = actual_table.common
    before = shape_from_tape(common, prep)
    individually = {"T": scores(actual_table, rival_table, before.force(t_pair)),
                    "K": scores(actual_table, rival_table, before.force(receipt.pair))}
    jointly = scores(actual_table, rival_table, before.force(t_pair).force(receipt.pair))
    assert all(w["actual"] is None and w["rival"] is not None for w in individually.values())
    assert jointly == {"actual": None, "rival": None}
    cut_a, cut_r = (add(diagram, side, prep) for side in (actual, rival))
    assert exact_factor(diagram, cut_a, k, ordinary(diagram, (k,), 0)) == 30
    # Read both whole receipts just after T's redemption and before either is used.
    r_index = next(i for i, row in enumerate(prep) if row.tag == "redeem_T_1")
    r = prep[r_index].issue
    cuts = [add(diagram, side, prep[:r_index + 1]) for side in (actual, rival)]
    for group in (r, k):
        assert exact_factor(diagram, cuts[0], group, ordinary(diagram, (group,), 0)) == 30
    sectors = {}
    for side, state in zip(("actual", "rival"), cuts, strict=True):
        missing = diagram.negate(state.allowed)
        sectors[side] = [(p, q) for p, q in product((0, 1), repeat=2)
                         if each(diagram, (missing, parity(diagram, r, p), parity(diagram, k, q)))]
    assert sectors == {"actual": [(0, 0)], "rival": [(0, 0), (0, 1), (1, 0)]}
    h_t, h_k = Payment("T_watch_trial", first_watch, six(901)), Payment("K_watch_trial", second_watch, six(907))
    # Let each sibling's two preparatory doubles move with its cross.
    t_tape = (*prep[r_index + 1:], first_j)
    assert len(t_tape) == 3
    order_results = {}
    final_literals = {}
    sibling_tapes = {"T_then_K": (*t_tape, *k_tape), "K_then_T": (*k_tape, *t_tape)}
    switch_types = {first_j.tag: (r, t_tape[0].issue, t_tape[1].issue), "K_cross": (k, u, v)}
    for order, tape in sibling_tapes.items():
        legs = {}
        for side, stage in zip(("actual", "rival"), cuts, strict=True):
            history = {}
            for row in tape:
                prev = stage
                stage = add(diagram, stage, (row,))
                if row.tag in (first_j.tag, k_tape[-1].tag):
                    watch = first_watch if row.tag == first_j.tag else second_watch
                    history[row.tag] = offers(diagram, prev, watch), offers(diagram, stage, watch)
                    if side == "actual":
                        ready, a, b = switch_types[row.tag]
                        names = (*ready[4:], *a, *b)
                        forbidden = diagram.conjoin(parity(diagram, a, 1), parity(diagram, b, 1))
                        predicate = each(diagram, (mixed(diagram, a), mixed(diagram, b), parity(diagram, names, 0),
                                                   diagram.negate(forbidden)))
                        assert exact_factor(diagram, prev, names, predicate) == 5640
            assert all(x == (True, side == "rival") for x in history.values())
            at_end = tuple(offers(diagram, stage, row.pair) for row in (h_t, h_k))
            assert at_end == (side == "rival",) * 2
            other_after = None
            if side == "rival":
                other_after = tuple(offers(diagram, add(diagram, stage, (first,)), second.pair)
                                    for first, second in ((h_t, h_k), (h_k, h_t)))
                assert other_after == (False, False)
            end = stage.allowed, tuple(sorted(stage.live))
            assert final_literals.setdefault(side, end) == end
            legs[side] = {"immediate_watches": history, "each_watch_at_end": at_end, "other_after_paying_each": other_after}
        order_results[order] = legs

    # The actual individual results are still untouched at the common cut.
    last = add(diagram, cuts[0], sibling_tapes["T_then_K"])
    for branch, ready in ((t_tape, r), (k_tape, k)):
        a, b, w = (row.issue for row in branch)
        two, sixteen = ready[4:], (*a[1:], *b[1:], *w)
        assert exact_factor(diagram, last, two, ordinary(diagram, (two,), 1)) == 2
        assert exact_factor(diagram, last, sixteen, ordinary(diagram, (a[1:], b[1:], w), 0)) == 27900

    # Change the actual B2 service, in the same prepayment part, independently of f.
    service_i = next(i for i, row in enumerate(prep) if row.tag == "B2_service_1")
    service = prep[service_i]
    i = next(row.issue for row in prep if row.tag == "B_first_1")
    service_watch = (k[0], i[1])
    w_replacement = next(row.issue for row in prep if row.tag == "retire_W_1_1")
    service_rival = w_replacement[:2]
    before_service = add(diagram, actual, prep[:service_i])
    actual_service = add(diagram, before_service, (service,))
    changed_service = add(diagram, before_service, (replace(service, pair=service_rival),))
    e_before_service = add(diagram, rival, prep[:service_i])
    e_service = add(diagram, e_before_service, (service,))
    service_outcomes = {
        "actual": (offers(diagram, before_service, service_watch), offers(diagram, actual_service, service_watch)),
        "change_service": (offers(diagram, before_service, service_watch), offers(diagram, changed_service, service_watch)),
        "change_e": (offers(diagram, e_before_service, service_watch), offers(diagram, e_service, service_watch)),
    }
    assert service_outcomes == {"actual": (True, False), "change_service": (True, True), "change_e": (True, True)}
    same_to_k = [*prep[service_i + 1:], first_j, *k_tape[:-1]]
    branch_states = {"actual": actual_service, "change_service": changed_service, "change_e": e_service}
    k_from_service = {title: watch_status(diagram, stage, same_to_k, k_tape[-1], second_watch)
                      for title, stage in branch_states.items()}
    assert k_from_service == service_outcomes
    retire = tuple(Payment(f"retire_service_{j + 1}", service.issue[2 * j:2 * j + 2], six(841 + 6 * j)) for j in range(3))
    k_after_retirement = {title: watch_status(diagram, stage, [*retire, *same_to_k], k_tape[-1], second_watch)
                          for title, stage in branch_states.items()}
    assert k_after_retirement == k_from_service
    return {"second_cell": receipt.pair, "receipts_R_K": (r, k), "receipt_parities_R_K": sectors,
            "second_issue_watch": second_watch, "second_issue_J": [(row.pair, row.issue) for row in k_tape],
            "single_zero_classes": individually, "both_zero_classes": jointly, "orders": order_results,
            "actual_pre_J_words_each": 5640, "actual_untouched_result_word_counts_each": (2, 27900),
            "service": {"actual_pair": service.pair, "rival_pair": service_rival, "watch": service_watch,
                        "first_watch": service_outcomes, "same_K_watch": k_from_service,
                        "spent_service_inputs": [row.pair for row in retire], "K_after_full_service_retirement": k_after_retirement}}, r_index, sibling_tapes


def sole_j():
    rows, watches, receipts, rounds = build("sole")
    cut, goal = (rounds[i]["rank"] - 1 for i in (0, 1))
    _, diagram, snapshots = baseline(rows[:cut + 1], watches, receipts)
    whole, native = snapshots[cut]
    source = rows[cut]
    family = native.part_of(source.pair[0]).names
    missing = diagram.negate(whole.allowed)
    local = diagram.forget(missing, set(whole.live).difference(family))
    assert diagram.conjoin(local, diagram.forget(missing, family)) == missing
    stage = replace(whole, live=tuple(sorted(family)), allowed=diagram.negate(local))
    actual = add(diagram, stage, (source,))
    rival_pair = rounds[0]["source_rival"]
    rival = add(diagram, stage, (replace(source, pair=rival_pair),))
    source_watch = watches[source.tag]
    assert tuple(offers(diagram, local_stage, source_watch) for local_stage in (stage, actual, rival)) == (True, False, True)
    mark = rows[goal]
    prep = rows[cut + 1:goal]
    record, actual_table, rival_table = verify_tapes(diagram, actual, rival, prep, mark, watches[mark.tag], source.issue, include_merges=False)
    assert record["primitive_watch"] == {"actual": (True, False), "rival": (True, True)}
    assert record["supplied_shape_candidates"] == [r for r in record["supplied_shape_candidates"] if r["kind"] == "one_zero"]
    assert rounds[0]["T"] in {r["cell"] for r in record["supplied_shape_candidates"]}, record
    assert record["shapes"]["before"]["cells"] == record["shapes"]["both"]["cells"]
    assert record["shapes"]["before"]["zero_only"] == [] and record["shapes"]["both"]["zero_only"] == [rounds[0]["T"]]
    siblings, r_index, orders = check_siblings(diagram, actual, rival, prep, mark, watches[mark.tag], rounds[0]["T"], actual_table, rival_table)
    for order, suffix in orders.items():
        all_rows = [*rows[:cut + 1], *prep[:r_index + 1], *suffix]
        full, _, _ = baseline(all_rows, {**watches, "K_cross": siblings["second_issue_watch"]}, receipts)
        assert full["stop"] is None
        family_rows = list(full["prices"].values())[cut + 1:]
        family_price = prod(Fraction(2, (18 + 4 * i) * (v["paid_part_size"] - 1)) for i, v in enumerate(family_rows))
        siblings["orders"][order].update({"family_births_after_source": len(family_rows), "global_birth_rank": len(all_rows),
                                           "named_whole_price_from_seed": str(full["price"]),
                                           "named_family_price_from_source": str(family_price)})
    siblings["expected_copies_lower_bound_from_two_orders"] = str(2 * sum(
        Fraction(value["named_family_price_from_source"]) for value in siblings["orders"].values()))
    record["second_issue"] = siblings
    return {"name": "physical_sole_J1_to_J2", "abstract": False, "source_rank": cut + 1, "target_rank": goal + 1,
            "source_pair": source.pair, "rival_pair": rival_pair, "target_pair": mark.pair,
            "enumeration": "one-zero tests on supplied physical preparation partition", **record}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    cases = (disjoint, exterior_trap) if args.pilot else (disjoint, lambda: shared_cell(2), lambda: shared_cell(3), exterior_trap,
                                                       duplicate_edge, insufficient_capacity, sole_j)
    for case in cases:
        print(json.dumps(case(), separators=(",", ":")), flush=True)


if __name__ == "__main__":
    main()
