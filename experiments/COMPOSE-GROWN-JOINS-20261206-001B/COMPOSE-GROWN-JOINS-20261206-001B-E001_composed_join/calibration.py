"""Exhaust the small local tables used by the original-input screen."""

from itertools import product
import json


BINARY = (0, 1)


def mixed(*values):
    return min(values) != max(values)


def source_states(old, anchor, close):
    left, left_other, right, right_other = old
    u = (left, left_other)[anchor]
    return tuple((a, b, o) for a, b, o in product(BINARY, repeat=3)
                 if mixed(left, left_other, a) and mixed(right, right_other, b) and mixed(u, a, o)
                 and (not close or mixed(a, b, o)))


def ordinary_four():
    controls = 0
    for old, anchor in product(product(BINARY, repeat=4), BINARY):
        pre = source_states(old, anchor, False)
        post = source_states(old, anchor, True)
        assert {o for a, b, o in pre} == {0, 1}
        assert {o for a, b, o in post} == set(old)
        if len(set(old)) == 1:
            t = old[0]
            assert post == ((1 - t, 1 - t, t),)
            assert (1 - t, 1 - t, 1 - t) in pre
            for cut in range(4):
                changed = list(old)
                changed[cut] = 1 - t
                flipped = tuple((a, b) for a, b, o in source_states(changed, anchor, True) if o == 1 - t)
                assert flipped == (((t, 1 - t) if cut < 2 else (1 - t, t)),)
                controls += 1
    return {"old_anchor_cases": 32, "crossed_cut_checks": controls}


def composition():
    cases = 0
    for left, right, la, ra, third in product(product(BINARY, repeat=4), product(BINARY, repeat=4), BINARY, BINARY, BINARY):
        l_states, r_states = source_states(left, la, True), source_states(right, ra, True)
        for p in (None, 0, 1):
            old_outputs = set()
            new_outputs = set()
            for (a, _, l), (b, _, r) in product(l_states, r_states):
                if p is not None and not mixed(third, (a, b)[p], (l, r)[p]):
                    continue
                old_outputs.add((l, r))
                if mixed(third, l, r):
                    new_outputs.add((l, r))
            assert old_outputs
            assert bool(new_outputs) == any(value != third for value in left + right)
            if len(old_outputs) == 4:
                assert new_outputs == old_outputs - {(third, third)}
            cases += 1
    return {"old_truth_assignments_times_anchor_and_sponsor_choices": cases}


def known_five():
    forced_after = {name: [] for name in (27, 28, 29, 30)}
    newly_forced_28 = []
    for u, shared, v, w in product(BINARY, repeat=4):
        before = tuple((a, o, b, k) for a, o, b, k in product(BINARY, repeat=4)
                       if mixed(u, shared, a) and mixed(u, a, o) and mixed(v, w, b) and mixed(v, b, k))
        after = tuple(row for row in before if mixed(shared, row[0], row[2]))
        assert {row[2:] for row in before} == {row[2:] for row in after}
        assert {row[1] for row in before} == {0, 1}
        for position, name in enumerate(forced_after):
            if len({row[position] for row in before}) > len({row[position] for row in after}):
                forced_after[name].append((u, shared, v, w))
        if len({row[1] for row in after}) == 1:
            assert {(row[0], row[1], row[2]) for row in after} == {(1 - shared, shared, shared)}
            assert not mixed(shared, shared, shared)
            newly_forced_28.append({"values_on_0_11_1_10": (u, shared, v, w), "held_output_28": shared,
                                    "left_operand_27": 1 - shared, "right_operand_29": shared,
                                    "flipping_27_with_11_and_29_fixed_obeys_close": False})
    assert len(newly_forced_28) == 2 and not forced_after[29] and not forced_after[30]
    return {"complete_local_original_assignments": 16, "forced_after_from_free_before": forced_after,
            "newly_forced_28": newly_forced_28, "outputs_27_and_29_would_pin_actual_closing_operands": True,
            "usable_strict_source_for_mixed_top": False}


if __name__ == "__main__":
    print(json.dumps({"four_write": ordinary_four(), "two_source_and_prepaid": composition(), "known_five": known_five(),
                      "new_raw_draws": 0}, indent=2))
