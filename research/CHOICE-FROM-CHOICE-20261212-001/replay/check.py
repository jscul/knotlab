"""Exact immediate and postponed trials with names fixed by birth role."""

import argparse
import importlib.util
import json
from dataclasses import dataclass
from itertools import combinations, count, permutations, product
from pathlib import Path


HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / "FIXED-PARENTS-20261212-001/replay/check.py"
SPEC = importlib.util.spec_from_file_location("fixed_parents_replay", SOURCE)
PRIOR = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PRIOR)
PHYSICAL = PRIOR.PHYSICAL
MATCHED = PRIOR.PREVIOUS.MATCHED
WRITER = PRIOR.PREVIOUS.WRITER
PRIMITIVE = json.loads((HERE.parent / "primitive.json").read_text())
assert set(WRITER.FORBIDDEN) == set(product((0, 1), repeat=8)) - {
    tuple(map(int, w)) for w in PRIMITIVE["allowed"]}
assert all(PRIMITIVE[key] for key in ("binding", "loss_on_erasure", "coexistence"))


@dataclass(frozen=True)
class Birth:
    role: str
    pair: tuple[int, int]
    output: tuple[int, ...]

    @property
    def row(self):
        return self.pair + self.output


@dataclass(frozen=True)
class State:
    roster: tuple[tuple[int, ...], ...]
    live: frozenset[int]
    dd: object
    allowed: int

    @classmethod
    def initial(cls, tape):
        return cls(tuple(tape.roster), frozenset(tape.live), tape.dd, tape.allowed)

    def attempt(self, birth):
        pair = set(birth.pair)
        receipt = {"role": birth.role, "inputs": birth.pair, "fresh_output": birth.output}
        if not pair <= self.live:
            return None, {**receipt, "status": "unavailable", "unavailable_names": sorted(pair - self.live)}

        fresh = set(birth.output)
        assert len(pair) == 2 and len(fresh) == 6
        assert all(fresh.isdisjoint(row) for row in self.roster)
        d = PHYSICAL.Diagram()
        old = self.dd.copy_to(self.allowed, d)
        outcome = d.both(old, d.weight(birth.row, WRITER.PHYSICAL))
        for name in birth.pair:
            outcome = d.hide(outcome, name)
        live = (self.live - pair) | fresh
        assert len(live) == len(self.live) + 4
        knots = len(self.roster) + 1
        no_wrong_parity = not d.both(d.negate(outcome), d.parity(live, knots % 2))
        verdicts = [outcome != 1, no_wrong_parity, d.evaluate(outcome, dict.fromkeys(live, 0))]
        assert verdicts[1:] == [True, True], (receipt, verdicts)
        receipt["whole_K1_K2_K3"] = verdicts
        if not verdicts[0]:
            return None, {**receipt, "status": "refused"}
        compact = PHYSICAL.Diagram()
        new = State((*self.roster, birth.row), live, compact, d.copy_to(outcome, compact))
        return new, {**receipt, "status": "written"}


@dataclass(frozen=True)
class Side:
    intact_S: tuple[int, ...]
    offer: tuple[int, int]


def names_from(n):
    return (tuple(range(k, k + 6)) for k in count(n, 6))


def prepare(root, first_fresh, label):
    names = names_from(first_fresh)
    steps = []

    def add(role, pair):
        step = Birth(f"{label}.{role}", tuple(pair), next(names))
        steps.append(step)
        return step.output

    a = add("A", root[:2])
    b = add("B", root[2:4])
    add("C", a[:2])
    d = add("D", root[4:])
    add("E", a[2:4])
    sides = {}
    for label_side, group in (("B", b), ("D", d)):
        p = add(f"{label_side}.P", group[:2])
        s = add(f"{label_side}.S", group[2:4])
        t = add(f"{label_side}.T", p[:2])
        add(f"{label_side}.W", (group[4], p[2]))
        sides[label_side] = Side(s, (s[0], t[0]))
    assert len(steps) == 13
    return steps, sides


def write_all(state, births):
    receipts = []
    for birth in births:
        state, receipt = state.attempt(birth)
        receipts.append(receipt)
        assert state is not None, receipt
    return state, receipts


def read_intact(state, names):
    assert set(names) <= state.live
    d = PHYSICAL.Diagram()
    missing = d.negate(state.dd.copy_to(state.allowed, d))
    assert not d.both(missing, d.weight(names, (0, 6)))
    parities = [p for p in (0, 1) if d.both(missing, d.parity(names, p))]
    assert 0 in parities
    return {"wholly_available": names, "parities_in_full_missing_words": parities}


def compare_whole(a, b):
    assert a.live == b.live
    assert set(map(frozenset, a.roster)) == set(map(frozenset, b.roster))
    d = PHYSICAL.Diagram()
    assert a.dd.copy_to(a.allowed, d) == b.dd.copy_to(b.allowed, d)
    return {"available_names": len(a.live), "physical_knots": len(a.roster),
            "whole_relations_equal_on_identical_names": True, "unordered_physical_rosters_equal": True}


def check_orders(state, offered, next_sources=None):
    known = {frozenset(): state}
    outcomes = []
    successful_subsets = set()
    same_subset_comparisons = 0
    for order in permutations(offered):
        current = state
        receipts = []
        support = None
        for i, tag in enumerate(order):
            current, receipt = current.attempt(offered[tag])
            receipts.append(receipt)
            if current is None:
                break
            written = frozenset(order[:i + 1])
            successful_subsets.add(written)
            if written in known:
                compare_whole(known[written], current)
                same_subset_comparisons += 1
            else:
                known[written] = current
            if i == 0 and next_sources:
                unchosen = order[1]
                support = {"untouched_side": unchosen, **read_intact(current, next_sources[unchosen])}
        outcomes.append({"order": order, "trials": receipts, "intact_S_after_first_write": support})
    return outcomes, known, successful_subsets, same_subset_comparisons


def flip_offsets(tags):
    masks = dict(zip("XYZ", (48, 12, 3)))
    offsets = [0]
    for tag in tags:
        offsets.extend(n ^ masks[tag] for n in offsets[:])
    return offsets


def cube_rows(present, offsets):
    return [w for w in sorted(present) if all(w ^ p in present for p in offsets)]


def joint_reading(state, offers, supported):
    """Hold all other physical names fixed while testing one, two and three writes."""
    names = tuple(n for k in "XYZ" for n in offers[k].pair)
    assert len(set(names)) == 6 and set(names) <= state.live
    outside = sorted(state.live - set(names))
    d = PHYSICAL.Diagram()
    missing = d.negate(state.dd.copy_to(state.allowed, d))
    conditions = [WRITER.fixed(d, missing, dict(zip(names, map(int, f"{w:06b}")))) for w in range(64)]
    support = {}
    for size in (1, 2, 3):
        for tags in combinations("XYZ", size):
            offsets = flip_offsets(tags)
            support[tags] = d.any(d.all(conditions[w ^ p] for p in offsets)
                                  for w in range(64) if all(w <= w ^ p for p in offsets))
    assert {frozenset(tags) for tags, decision in support.items() if decision} == supported
    shared_exterior = d.all(test for tags, test in support.items() if len(tags) == 2)
    assert shared_exterior
    # Retain a setting that shows a triple when possible, and all three pairs otherwise.
    pin_word = d.example(support[tuple("XYZ")] or shared_exterior, outside)
    pins = dict(zip(outside, map(int, pin_word)))
    present = {w for w, condition in enumerate(conditions) if d.evaluate(condition, pins)}
    assert present
    words = lambda rows: [f"{w:06b}" for w in rows]
    centers = {"".join(tags): words(cube_rows(present, flip_offsets(tags))) for tags in support}
    single_centers = words(cube_rows(present, (0, 48, 12, 3)))
    joint_pair_centers = words(cube_rows(present, (0, 48, 12, 3, 48 ^ 12, 48 ^ 3, 12 ^ 3)))
    assert all(centers["".join(k)] for k in combinations("XYZ", 2))
    return {"input_order_X_then_Y_then_Z": names, "fixed_outside_names": outside,
            "fixed_outside_word": pin_word, "missing_words_at_that_setting": words(sorted(present)),
            "missing_word_count_at_that_setting": len(present),
            "word_has_every_orientation_of_given_writes": centers,
            "one_word_with_all_three_single_flip_neighbors": single_centers,
            "one_word_supporting_all_three_two_write_faces": joint_pair_centers,
            "some_exterior_supports_a_cube_for_these_writes": {"".join(k): bool(v) for k, v in support.items()},
            "deliberately_wrong_accept_three_from_separate_offers": all(centers[k] for k in "XYZ"),
            "actual_three_write_cube_at_that_setting": bool(centers["XYZ"])}


def check_branch(first_prepared, first_sides, selected, earlier_crosses):
    sibling = "D" if selected == "B" else "B"
    x = Birth("X", first_sides[selected].offer, tuple(range(123, 129)))
    old_alternative = Birth("old_alternative", first_sides[sibling].offer, tuple(range(219, 225)))
    after_x, x_receipt = first_prepared.attempt(x)
    assert after_x is not None
    _, alternative_before = first_prepared.attempt(old_alternative)
    _, alternative_after = after_x.attempt(old_alternative)
    assert alternative_before["status"] == "written"
    assert alternative_after["status"] == ("refused" if earlier_crosses else "written")
    intact_transfer = read_intact(after_x, first_sides[sibling].intact_S)

    next_births, next_sides = prepare(first_sides[sibling].intact_S, 129, "second")
    immediate, immediate_preparation = write_all(after_x, next_births)
    deferred, deferred_preparation = write_all(first_prepared, next_births)
    assert set(x.pair) <= deferred.live
    _, obsolete = deferred.attempt(old_alternative)
    assert obsolete["status"] == "unavailable"
    assert obsolete["unavailable_names"] == [old_alternative.pair[0]]
    assert old_alternative.pair[0] in next_births[0].pair
    assert all(n in deferred.live for n in old_alternative.pair[1:])

    y = Birth("Y", next_sides["B"].offer, tuple(range(207, 213)))
    z = Birth("Z", next_sides["D"].offer, tuple(range(213, 219)))
    immediate_choices = {"Y": y, "Z": z}
    next_sources = {"Y": next_sides["B"].intact_S, "Z": next_sides["D"].intact_S}
    immediate_orders, immediate_states, _, immediate_equal = check_orders(immediate, immediate_choices, next_sources)
    deferred_orders, deferred_states, supported, deferred_equal = check_orders(deferred, {"X": x, **immediate_choices})
    moved = compare_whole(immediate, deferred_states[frozenset("X")])
    for written, state in immediate_states.items():
        compare_whole(state, deferred_states[written | {"X"}])
    assert all(len(case["trials"]) == 2 and case["trials"][0]["status"] == "written" for case in immediate_orders)
    assert all(len(case["trials"]) == 3 and [t["status"] for t in case["trials"][:2]] == ["written"] * 2 for case in deferred_orders), [
        (case["order"], [(t["inputs"], t["status"]) for t in case["trials"]]) for case in deferred_orders]
    final_status = "refused" if earlier_crosses else "written"
    assert all(case["trials"][-1]["status"] == final_status for case in immediate_orders + deferred_orders)
    for state in (first_prepared, immediate, deferred, deferred_states[frozenset("XYZ" if not earlier_crosses else "YZ")]):
        PHYSICAL.raw_agreement(state)
    joint = joint_reading(deferred, {"X": x, **immediate_choices}, supported)
    assert joint["actual_three_write_cube_at_that_setting"] == (not earlier_crosses)

    return {"first_selected_side": selected, "old_alternative_side": sibling,
            "first_X": x_receipt, "old_alternative_before_X": alternative_before,
            "old_alternative_after_X": alternative_after, "intact_other_side_S_after_X": intact_transfer,
            "old_alternative_after_postponing_X_and_preparing": obsolete,
            "immediate_preparation": immediate_preparation, "deferred_preparation": deferred_preparation,
            "moving_X_past_thirteen_births": moved, "equal_relations_at_repeated_immediate_subsets": immediate_equal,
            "equal_relations_at_repeated_deferred_subsets": deferred_equal,
            "immediate_orders": immediate_orders, "deferred_orders": deferred_orders, "deferred_joint_reading": joint}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true", help="check the earlier crosses and the first offer on B")
    args = parser.parse_args()
    start = MATCHED.start()
    assert start.Q == tuple(range(39, 45))
    first_births, first_sides = prepare(start.Q, 45, "first")
    output = {}
    cases = (("earlier_crosses", True, start.tapes[0]), ("earlier_doubles", False, start.tapes[1]))
    for label, crosses, initial in cases[:1] if args.pilot else cases:
        first, receipt = write_all(State.initial(initial), first_births)
        selected = ("B",) if args.pilot else ("B", "D")
        output[label] = {"first_preparation": receipt, "branches": [check_branch(first, first_sides, side, crosses)
                                                                   for side in selected]}
    print(json.dumps(output, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
