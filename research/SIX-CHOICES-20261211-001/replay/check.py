"""Compare the proposed compressed rule with exact physical projections."""

import argparse
import importlib.util
import json
from collections import Counter
from functools import cache
from itertools import combinations, product
from pathlib import Path
from time import monotonic

from pysat.solvers import Solver

from model import Description, even, pair, paired


DIAGRAM_PATH = Path(__file__).resolve().parents[2] / "LIVE-READING-20261211-001" / "replay" / "diagram.py"
SPEC = importlib.util.spec_from_file_location("live_reading_physical_diagram", DIAGRAM_PATH)
PHYSICAL = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PHYSICAL)
Diagram = PHYSICAL.Diagram


def common_residual(diagram, first_root, second_root, u, v, x, y):
    """Find a residual word in two specified, opposite input branches."""
    def choose(node, a, b):
        while diagram.nodes[node][0] in (u, v):
            name, low, high = diagram.nodes[node]
            node = high if (a if name == u else b) else low
        return node

    @cache
    def visit(first, second):
        first = choose(first, x, y)
        second = choose(second, 1 - x, 1 - y)
        if first == 0 or second == 0:
            return False
        if first == second == 1:
            return True
        a, lo_a, hi_a = diagram.nodes[first]
        b, lo_b, hi_b = diagram.nodes[second]
        if a < b:
            lo_b = hi_b = second
        elif b < a:
            lo_a = hi_a = first
        return visit(lo_a, lo_b) or visit(hi_a, hi_b)

    answer = visit(first_root, second_root)
    visit.cache_clear()
    return answer


def physical_offer(diagram, missing, a, b):
    return (common_residual(diagram, missing, missing, a, b, 0, 0)
            or common_residual(diagram, missing, missing, a, b, 0, 1))


def cliques(names, links):
    left = set(names)
    groups = []
    while left:
        first = min(left)
        group = frozenset({first} | {n for n in left if pair(first, n) in links})
        groups.append(group)
        left.difference_update(group)
    assert {pair(a, b) for group in groups for a, b in combinations(group, 2)} == links
    return groups


def recover_partition(diagram, allowed, shown, menu):
    """Find the active clique and transposition classes using physical words alone."""
    absent = diagram.negate(allowed)
    zones = cliques(shown, menu)
    live, = (names for names in zones if diagram.both(absent, diagram.negate(diagram.weight(names, (len(names) // 2,)))))
    groups = []
    for names in zones:
        symmetric = {pair(a, b) for a, b in combinations(names, 2)
                     if not common_residual(diagram, absent, allowed, a, b, 0, 1)
                     and not common_residual(diagram, absent, allowed, a, b, 1, 0)}
        groups.extend(cliques(names, symmetric))
    return live, groups


def literal_read(raw, allowed_names):
    diagram = Diagram()
    root = PHYSICAL.physical_read(diagram, {frozenset(knot) for knot in raw}, allowed_names)
    return diagram, root


class History:
    def __init__(self, raw=None, description=None):
        seed = tuple(range(1, 7))
        self.raw = list(raw) if raw is not None else [seed]
        self.description = description if description is not None else Description((even(seed),), ())
        self.steps = Counter()
        self.rebases = 0
        self.last = max(n for knot in self.raw for n in knot)
        self.diagram, self.allowed = literal_read(self.raw, self.visible())
        self.check()

    def visible(self):
        occurrences = PHYSICAL.occurrences(self.raw)
        assert set(occurrences.values()) <= {1, 2}
        return tuple(sorted(n for n, count in occurrences.items() if count == 1))

    def check(self):
        all_names = self.visible()
        assert tuple(sorted(self.description.names)) == all_names
        assert len(all_names) == 2 * len(self.raw) + 4
        assert self.allowed not in (0, 1)
        exact = self.diagram.negate(self.allowed)
        assert exact == self.description.missing(self.diagram)
        assert self.diagram.both(exact, self.diagram.parity(all_names, len(self.raw) % 2)) == 0
        assert sum(len(slot.groups) == 2 for slot in self.description.active) <= 1
        if len(self.raw) > 1:
            assert len(self.description.active) >= 2 and len(self.description.active_names) >= 6
            assert any([len(g) for g in slot.groups] == [4] for slot in self.description.active)

    def advanced(self, a, b):
        assert a != b and {a, b} <= set(self.visible())
        fresh = tuple(range(self.last + 1, self.last + 5))
        knot = (a, b, *fresh)
        projected_names = (set(self.visible()) - {a, b}) | set(fresh)
        joined = self.diagram.both(self.allowed, self.diagram.physical_knot(knot))
        root = self.diagram.hide(self.diagram.hide(joined, a), b)
        return knot, projected_names, root

    def append(self, a, b, kind=None):
        assert physical_offer(self.diagram, self.diagram.negate(self.allowed), a, b)
        knot, names, merged = self.advanced(a, b)
        target, description = self.description.transition(a, b, knot[2:])
        assert target is not None and kind in (None, description), (kind, description)
        self.steps[description] += 1
        self.raw.append(knot)
        self.description, self.allowed = target, merged
        self.last += 4
        assert set(self.visible()) == names
        self.check()
        if len(self.diagram.nodes) > 80000:
            copy = Diagram()
            self.allowed = self.diagram.copy_to(self.allowed, copy)
            self.diagram = copy
            self.rebases += 1
        return knot[2:]

    def proposal(self, a, b, wanted):
        exact = physical_offer(self.diagram, self.diagram.negate(self.allowed), a, b)
        assert exact == wanted
        knot, shown, root = self.advanced(a, b)
        literal, merged = literal_read(self.raw + [knot], shown)
        assert literal.copy_to(merged, self.diagram) == root
        target, mode = self.description.transition(a, b, knot[2:])
        if wanted:
            assert root not in (0, 1) and target.missing(self.diagram) == self.diagram.negate(root)
            for name in shown:
                assert literal.hide(merged, name) == 1
        else:
            assert root == 1 and target is None
        return {"pair": pair(a, b), "width_after_trial": len(shown), "mode": mode,
                "excluded": literal.count(literal.negate(merged), shown), "K1_K2_K3": [wanted, True, True]}

    def checkpoint(self):
        shown = self.visible()
        literal, current = literal_read(self.raw, shown)
        assert literal.copy_to(current, self.diagram) == self.allowed
        positive = self.description.menu()
        missing = literal.negate(current)
        found = {pair(a, b) for a, b in combinations(shown, 2) if physical_offer(literal, missing, a, b)}
        assert found == positive
        live, symmetry_groups = recover_partition(literal, current, shown, found)
        assert live == frozenset(self.description.active_names)
        expected = []
        for slot in self.description.active:
            if len(slot.names) == 2:
                expected.append(frozenset(slot.names))
            else:
                expected.extend(map(frozenset, slot.groups))
        for slot in self.description.outside:
            if len(slot.groups) == 2 and len(slot.names) == 6:
                expected.extend(map(frozenset, slot.groups))
            else:
                expected.append(frozenset(slot.names))
        assert set(symmetry_groups) == set(expected)
        return {"physical_knots": len(self.raw), "width": len(shown), "offers": len(positive),
                "all_pair_verdicts_compared": len(shown) * (len(shown) - 1) // 2,
                "missing": literal.count(literal.negate(current), shown),
                "active_names_recovered_from_words": sorted(live),
                "symmetric_name_classes_recovered": len(symmetry_groups),
                "active_sets": [slot.groups for slot in self.description.active],
                "outside_shape_counts": {str(shape): amount for shape, amount in sorted(Counter(
                    tuple(sorted(map(len, slot.groups))) for slot in self.description.outside).items())}}

    def renamed(self, mapping):
        roster = [tuple(mapping.get(n, n) for n in reversed(row)) for row in reversed(self.raw)]
        return History(roster, self.description.rename(mapping))

    def cuts(self, every=True):
        shown = self.visible()
        delete = list(range(len(self.raw))) if every else [0, len(self.raw) // 2, len(self.raw) - 1]
        for at in delete:
            _, root = literal_read(self.raw[:at] + self.raw[at + 1:], shown)
            assert root == 1
        return [at + 1 for at in delete]


def first_paired(history):
    a = tuple(range(1, 5))
    b = history.append(5, 6, "even_active")
    other = history.append(a[0], b[0], "cross_even_even")
    slot = history.description.owner(a[1])
    assert [len(group) for group in slot.groups] == [3, 3]
    return slot, other


def retire_paired(history, slot, other):
    fresh = history.append(*other[:2], "even_active")
    now = history.append(other[2], fresh[0], "cross_even_even")
    assert slot in history.description.outside
    return history.description.owner(other[3]), now


def restore_paired(history, live_pair, even_live):
    singleton, = (g for g in live_pair.groups if len(g) == 1)
    other = history.append(singleton[0], even_live[0], "cross_consumes_odd_1")
    current = history.description.owner(even_live[1])
    assert [len(group) for group in current.groups] == [3, 3]
    return current, other


def one_retired():
    history = History()
    old, other = first_paired(history)
    live, tip = retire_paired(history, old, other)
    return history, old, live, tip


def sat_check(history):
    shown = history.visible()
    clauses = [tuple(-n if bit else n for n, bit in zip(row, bits)) for row in history.raw
               for bits in product((0, 1), repeat=6) if sum(bits) in (2, 4)]
    holes = 0
    with Solver(name="cadical153", bootstrap_with=clauses) as solver:
        for word in product((0, 1), repeat=len(shown)):
            state = dict(zip(shown, word))
            actual = solver.solve(assumptions=[n if bit else -n for n, bit in state.items()])
            assert actual == history.diagram.evaluate(history.allowed, state)
            holes += not actual
    return {"words": 2 ** len(shown), "excluded": holes}


def more_inputs_trial(history, inputs, expected_exclusions):
    fresh = tuple(range(history.last + 1, history.last + 7 - len(inputs)))
    names = (set(history.visible()) - set(inputs)) | set(fresh)
    literal, root = literal_read(history.raw + [(*inputs, *fresh)], names)
    missing = literal.count(literal.negate(root), names)
    assert missing == expected_exclusions
    outcome = [root != 1, all(literal.hide(root, name) == 1 for name in names), root != 0]
    assert outcome == [bool(expected_exclusions), True, True]
    return {"inputs": inputs, "new_names": fresh, "observed_width": len(names), "excluded": missing,
            "K1_K2_K3": outcome, "used_as_growth": False}


def matching_collision():
    original, old, live, _ = one_retired()
    left, right = old.groups
    shown = original.visible()
    root = original.diagram.negate(original.allowed)
    choices = []
    for group in combinations(sorted(old.names)[1:], 2):
        first = (min(old.names), *group)
        other = tuple(n for n in old.names if n not in first)
        candidate = original.description.replace(old, paired(first, other))
        assert candidate.menu() == original.description.menu()
        if candidate.missing(original.diagram) == root:
            choices.append(first)
    assert choices == [tuple(sorted(next(side for side in old.groups if min(old.names) in side)))]

    # The active (1,3) has additional missing-word information beyond a simple four.
    naive = original.description.replace(live, even(live.names))
    too_many = original.diagram.both(naive.missing(original.diagram), original.allowed)
    assert too_many != 0
    witness = original.diagram.example(too_many, shown)

    swapped = original.renamed({left[1]: right[0], right[0]: left[1]})
    assert shown == swapped.visible() and original.description.menu() == swapped.description.menu()
    mapped = swapped.diagram.copy_to(swapped.allowed, original.diagram)
    assert mapped != original.allowed
    before = (original.checkpoint(), swapped.checkpoint())
    lexical = sat_check(original)
    original_cut = original.cuts()
    active = original.description.active_names
    extra_trials = [more_inputs_trial(History(), (1, 2, 3), 18),
                    more_inputs_trial(original, (left[0], *active[:2]), 0),
                    more_inputs_trial(original, (left[0], right[0], active[0]), 0),
                    more_inputs_trial(original, (left[0], *active[:3]), 0)]
    actual = pair(left[0], left[1])
    original.append(*actual, "within_odd_outside")
    swapped.append(*actual, "between_odd_outside")
    probe = pair(left[2], right[1])
    answers = (original.proposal(*probe, True), swapped.proposal(*probe, False))
    after = (original.checkpoint(), swapped.checkpoint())

    # The remaining ordinary (1,3) and a simple weight-two four read identically.
    compressed = original.description.owner(probe[0])
    assert sorted(map(len, compressed.groups)) == [1, 3]
    alternate = original.description.replace(compressed, even(compressed.names))
    assert alternate.missing(original.diagram) == original.diagram.negate(original.allowed)
    assert alternate.menu() == original.description.menu()
    for a, b in combinations(compressed.names, 2):
        knot, _, root = original.advanced(a, b)
        left_mode, _ = alternate.transition(a, b, knot[2:])
        assert left_mode.missing(original.diagram) == original.diagram.negate(root)
    return {"initial_matched_groups": old.groups, "same_current_menu": True, "distinct_current_allowed_words": True,
            "matching_representations_with_same_menu": 10, "matching_representations_with_same_words": choices,
            "claim_in_both": actual, "successor_probe": answers, "before": before, "after": after,
            "full_sat_check": lexical, "cuts_at_first_retirement": original_cut,
            "hypothetical_trials_outside_fixed_two_input_growth": extra_trials,
            "equivalent_ordinary_1_3_all_internal_successors_checked": 6,
            "inequivalent_active_1_3_as_simple_four": {"names": shown, "unexpected_missing_word": witness}}


def totals(history, names):
    missing = history.diagram.negate(history.allowed)
    return [n for n in range(len(names) + 1) if history.diagram.both(missing, history.diagram.weight(names, (n,)))]


def ambiguity():
    original, old, current_pair, other = one_retired()
    big, = (g for g in current_pair.groups if len(g) == 3)
    original.append(*big[:2], "within_odd_active")
    unit = original.description.owner(big[2])
    alternate = original.description.replace(unit, even(unit.names))
    assert sorted(map(len, unit.groups)) == [1, 1] and alternate.missing(original.diagram) == (
        original.diagram.negate(original.allowed))
    original.append(*other[:2], "even_active")
    next_names = original.append(unit.names[0], other[2], "cross_consumes_odd_1")
    active = tuple(sorted(original.description.active_names))
    quiet = tuple(sorted(old.names))
    assert len(active) == len(quiet) == 6 and old in original.description.outside
    mapping = dict(zip(active, quiet)) | dict(zip(quiet, active))
    swapped = original.renamed(mapping)
    assert original.description.menu() == swapped.description.menu()
    assert original.visible() == swapped.visible()
    readings = ((totals(original, active), totals(original, quiet)),
                (totals(swapped, active), totals(swapped, quiet)))
    assert readings == (([2, 4], [3]), ([3], [2, 4]))
    before = (original.checkpoint(), swapped.checkpoint())
    first = original.description.active[0].names[0]
    second = next_names[0]
    survivor = next(n for n in active if n not in (first, second))
    f = original.append(first, second, "cross_consumes_odd_1")
    assert f == swapped.append(first, second)
    after = (original.checkpoint(), swapped.checkpoint())
    cross = (original.proposal(survivor, f[0], True), swapped.proposal(survivor, f[0], False))
    return {"same_current_menu": True, "equivalent_active_1_1_and_even_2": True,
            "two_six_cliques": (active, quiet), "possible_totals_in_missing_words": readings,
            "claim_in_both": pair(first, second), "successor_probe": cross, "before": before, "after": after}


def long_mixed(depth):
    history, earlier, live, tip = one_retired()
    later, other = restore_paired(history, live, tip)
    live, tip = retire_paired(history, later, other)
    newest, live_tip = restore_paired(history, live, tip)
    initial = history.checkpoint()
    both_independent = history.proposal(earlier.names[0], later.names[0], False)
    separate_from_live = history.proposal(later.names[0], newest.names[0], False)
    alternate = history.renamed({})
    between = alternate.proposal(newest.groups[0][0], newest.groups[1][0], True)
    alternate.append(*between["pair"], "between_odd_active")
    alternate_record = alternate.checkpoint()

    quiet_tip = history.append(*earlier.groups[0][:2], "within_odd_outside")
    history.append(later.groups[0][0], later.groups[1][0], "between_odd_outside")
    active_remnant = history.append(*newest.groups[0][:2], "within_odd_active")
    assert history.description.owner(active_remnant[0]) in history.description.outside
    live_three = newest.groups[1]
    live_tip = history.append(live_three[0], live_tip[0], "cross_consumes_odd_3")

    old_live = []
    old_quiet = []
    for _ in range(depth):
        old_live.append(live_tip[:2])
        old_quiet.append(quiet_tip[:2])
        live_tip = history.append(*live_tip[2:], "even_active")
        quiet_tip = history.append(*quiet_tip[2:], "even_outside")
    before = history.checkpoint()
    new_cut = history.cuts(every=False)
    oldest = old_live[0][0]
    accepted = history.proposal(oldest, live_tip[0], True)
    refused = history.proposal(oldest, quiet_tip[0], False)
    retired_early, retired_late = old_live[1], old_live[-1]
    old_bridge = history.proposal(retired_early[0], retired_late[0], True)
    next_live = history.append(oldest, live_tip[0], "cross_even_even")
    assert len(history.description.active_names) == 8
    now_forbidden = history.proposal(*old_bridge["pair"], False)
    assert history.description.owner(quiet_tip[0]) in history.description.outside
    next_checkpoint = history.checkpoint()
    history.append(*retired_early, "even_outside")
    follow = history.proposal(next_live[0], retired_late[0], False)
    return {"simultaneous_earlier_and_later_independent": (earlier.groups, later.groups),
            "simultaneous_active_pairing": newest.groups, "at_joint_setup": initial,
            "separation_trials": (both_independent, separate_from_live), "steps_per_arm": depth,
            "alternate_active_between_blocks": {"trial": between, "after": alternate_record},
            "before_end_claim": before, "omitted_knots_at_end_claim": new_cut, "trials_at_end_claim": (accepted, refused),
            "earlier_later_offer_revoked": (old_bridge, now_forbidden), "after_end_claim": next_checkpoint,
            "unrelated_later_meeting_control": follow, "final": history.checkpoint(),
            "chosen_transitions": dict(sorted(history.steps.items())), "diagram_rebases": history.rebases}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--pilot", action="store_true")
    modes.add_argument("--stress", action="store_true")
    args = parser.parse_args()
    begin = monotonic()
    initial_collision = matching_collision()
    records = {"outside_matching_collision": initial_collision}
    if not args.pilot:
        records["active_family_ambiguity"] = ambiguity()
        records["long_mixed"] = long_mixed(18 if args.stress else 10)
    else:
        records["long_mixed"] = long_mixed(3)
    status = Path("/proc/self/status").read_text().splitlines()
    peak = int(next(row.split()[1] for row in status if row.startswith("VmHWM:")))
    records.update({"seconds": round(monotonic() - begin, 3), "peak_kib": peak})
    print(json.dumps(records, indent=2))


if __name__ == "__main__":
    main()
