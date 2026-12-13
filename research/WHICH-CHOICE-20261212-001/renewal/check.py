"""Replay the two interrupted returns by conjoining the primitive and forgetting inputs."""

import argparse
import importlib.util
import json
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path


HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / "CHOICE-FROM-CHOICE-20261212-001/replay/check.py"
SPEC = importlib.util.spec_from_file_location("named_eight_replay", SOURCE)
RAW = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(RAW)
Diagram, Birth, State = RAW.PHYSICAL.Diagram, RAW.Birth, RAW.State


def block(first, size=6):
    return tuple(range(first, first + size))


def birth(role, inputs, start):
    return Birth(role, tuple(inputs), block(start))


def run(state, steps):
    return RAW.write_all(state, steps)[0]


def opening():
    seed = block(1, 8)
    d = Diagram()
    state = State((seed,), frozenset(seed), d, d.weight(seed, RAW.WRITER.PHYSICAL))
    pairs = [(1, 2), (3, 9), (4, 10), (5, 11), (6, 12), (7, 8)]
    return run(state, [birth("open", pair, 9 + 6 * i) for i, pair in enumerate(pairs)])


def is_product(state, group, factor):
    d = Diagram()
    missing = d.negate(state.dd.copy_to(state.allowed, d))
    exterior = missing
    for name in group:
        exterior = d.hide(exterior, name)
    return missing == d.both(exterior, factor(d))


@dataclass(frozen=True)
class Round:
    kind: str
    root: tuple
    prepare: tuple
    trials: tuple
    next_six: tuple
    next_start: int


def plan(kind, root, start):
    a = birth("A", root[:2], start)
    if kind == "short":
        b = birth("B", root[2:4], start + 6)
        prep = (a, b)
        x = (root[4], a.output[0])
        y = (root[5], b.output[0])
        next_six = b.output
    elif kind == "three doubles":
        b = birth("B", root[2:4], start + 6)
        interrupt = birth("I", root[4:6], start + 12)
        prep = (a, b, interrupt)
        x = (interrupt.output[0], a.output[0])
        y = (interrupt.output[1], b.output[0])
        next_six = b.output
    elif kind == "grandchild":
        interrupt = birth("I", a.output[:2], start + 6)
        c = birth("C", root[2:4], start + 12)
        prep = (a, interrupt, c)
        x = (root[4], interrupt.output[0])
        y = (root[5], c.output[0])
        next_six = c.output
    else:
        raise ValueError(kind)
    x_start = start + 6 * len(prep)
    return Round(kind, root, prep, (birth("X", x, x_start), birth("Y", y, x_start + 6)),
                 next_six, x_start + 12)


def check_requests(before, requests):
    """Test every last move of each subset, comparing the whole named result for each order."""
    known = {frozenset(): before}
    written = refused = repeated = 0
    for size in range(1, len(requests) + 1):
        for items in combinations(range(len(requests)), size):
            chosen = frozenset(items)
            for i in items:
                state, receipt = known[chosen - {i}].attempt(requests[i])
                if size == len(requests):
                    assert state is None and receipt["status"] == "refused", (items, receipt)
                    refused += 1
                else:
                    assert state is not None, (items, receipt)
                    written += 1
                    if chosen in known:
                        RAW.compare_whole(known[chosen], state)
                        repeated += 1
                    else:
                        known[chosen] = state
    return {"number_of_requests": len(requests), "proper_subsets_including_empty": len(known),
            "written": written, "full_set_refused_in_all_last_moves": refused,
            "whole_state_order_comparisons": repeated}


def mixed(d, names):
    return d.weight(names, range(1, len(names)))


def local_formula(d, rd, t, chosen):
    """Predicted local named function for the two interrupted designs."""
    a, b, c = (step.output for step in rd.prepare)
    names = set(a + b + c) if rd.kind == "three doubles" else set(a[2:] + b + c + rd.root[4:])
    if chosen is not None:
        step = rd.trials[chosen]
        names.difference_update(step.pair)
        names.update(step.output)
    current_parity = 1 - t if chosen is None else t
    constraints = [d.parity(names, current_parity)]
    if rd.kind == "three doubles":
        groups = [a, b, c]
        if chosen is None:
            constraints.append(d.any(d.parity(group, 0) for group in groups))
        else:
            groups = [tuple(v for v in group if v not in step.pair) for group in groups]
            groups.append(step.output)
            if not t:
                constraints.append(d.parity(b if chosen == 0 else a, 0))
    else:
        f = a[2:]
        if chosen is None:
            groups = [b, c]
            constraints.append(d.either(d.parity(b, 0), mixed(d, f)))
            if not t:
                constraints.append(d.either(d.parity(c, 0), d.parity(rd.root[4:], 1)))
        elif chosen == 0:
            groups = [f, b[1:], c, step.output]
            if not t:
                constraints.append(d.parity(c, 0))
        else:
            groups = [b, c[1:], step.output]
            constraints.append(d.either(d.parity(b, 0), mixed(d, f)))
            if not t:
                constraints.append(d.parity(f + b, 1))
    return names, d.all([*constraints, *(mixed(d, g) for g in groups)])


def check_slice(state, rd, t, chosen):
    d = Diagram()
    local, expected = local_formula(d, rd, t, chosen)
    node = d.negate(state.dd.copy_to(state.allowed, d))
    # At the predecessor cut 44=0, L[1:] is mixed even, 45=0. The bit at 43 now sets t.
    pins = {43: t, 44: 0, 45: 0, 46: 1, 47: 1, 48: 0, 49: 0, 50: 0}
    for name, bit in pins.items():
        node = d.fix(node, name, bit)
    for name in sorted(state.live - local - set(pins), reverse=True):
        node = d.hide(node, name)
    assert node == expected and node != 0, (rd.kind, t, chosen)
    return d.count(node, local)


def one_round(first, predecessor, kind):
    rd = plan(kind, block(51), 63)
    before = run(first, rd.prepare)
    early = run(first, [predecessor, *rd.prepare])
    late = run(before, [predecessor])
    RAW.compare_whole(early, late)
    counts = {}
    for choice in (None, 0, 1):
        state = before if choice is None else run(before, [rd.trials[choice]])
        counts[{None: "before", 0: "after X", 1: "after Y"}[choice]] = [
            check_slice(state, rd, t, choice) for t in (0, 1)]
    constant_five = []
    for i, step in enumerate(rd.trials):
        state = run(early, [step])
        if kind == "grandchild":
            d = state.dd
            common_five = rd.prepare[1].output[1:]
            possible = d.both(d.negate(state.allowed), d.weight(common_five, (0,))) != 0
            constant_five.append(possible)
        if kind == "three doubles" or i == 0:
            group = rd.next_six if i == 0 else rd.prepare[0].output
            assert is_product(state, group, lambda d: d.weight(group, (2, 4)))
        else:
            f, g = rd.prepare[0].output[2:], rd.prepare[1].output
            assert is_product(state, f + g, lambda d: d.all(
                [mixed(d, f), mixed(d, g), d.parity(f + g, 1)]))
    result = {"preparations": [s.pair for s in rd.prepare], "trials": [s.pair for s in rd.trials],
              "named_missing_counts_at_even_odd_entrances": counts,
              "requests": check_requests(before, (predecessor, *rd.trials)),
              "early_and_late_predecessors_give_identical_named_relation": True,
              "both_actual_product_checks": True}
    if kind == "grandchild":
        assert constant_five == [False, True]
        result["common_five_all_zero_after_X_or_Y"] = constant_five
    return result


def mixed_rounds(start, kinds):
    prepared = actual = start
    six, fresh = block(39), 45
    requested = []
    for index, kind in enumerate(kinds):
        rd = plan(kind, six, fresh)
        prepared = run(prepared, rd.prepare)
        actual = run(actual, rd.prepare)
        if index == len(kinds) - 1:
            requested.extend(rd.trials)
        else:
            requested.append(rd.trials[0])
            actual = run(actual, [rd.trials[0]])
            group = rd.next_six
            assert is_product(actual, group, lambda d: d.weight(group, (2, 4)))
            six, fresh = group, rd.next_start
    RAW.compare_whole(actual, run(prepared, requested[:-2]))
    return {"rounds": kinds, "trials": [step.pair for step in requested],
            "requests": check_requests(prepared, requested)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    start = opening()
    assert is_product(start, block(39), lambda d: d.weight(block(39), (2, 4)))
    first = run(start, [birth("L", (39, 40), 45), birth("Q", (41, 42), 51)])
    predecessor = birth("P", (43, 45), 57)
    parent = run(first, [predecessor])
    assert is_product(parent, block(51), lambda d: d.weight(block(51), (2, 4)))
    if args.pilot:
        print(json.dumps(one_round(first, predecessor, "three doubles"), sort_keys=True))
        return
    result = {kind: one_round(first, predecessor, kind) for kind in ("three doubles", "grandchild")}
    recipes = [["short", "three doubles", "short", "three doubles"],
               ["three doubles", "short", "grandchild", "short"]]
    result["mixed_length_controls"] = [mixed_rounds(start, kinds) for kinds in recipes]
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
