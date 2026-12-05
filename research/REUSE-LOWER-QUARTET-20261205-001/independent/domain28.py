"""Enumerate the exact original inputs and verify the selected signed holder changes."""

from collections import defaultdict
import sys

from physical28 import FLIP, ORIGINAL_MASK, PREVIOUS, Q, Project, complete, digest, held, mask, obeys, require, word

sys.path.insert(0, str(PREVIOUS))
from fresh_control import exact_parent_states
sys.path.pop(0)


ORIGINALS = tuple(range(27))


def grouped(states):
    by_old = defaultdict(set)
    for raw in states:
        by_old[raw & ORIGINAL_MASK].add(raw)
    return by_old


def physical_witness(receipt, roster, axes, value, input_word):
    state = complete(receipt["actual_state_hex"], roster, axes, value)
    require(state & ORIGINAL_MASK == input_word == int(receipt["original_input_hex"], 16)
            and receipt["old_quartet_word"] == word(state, Q) and receipt["reading_word"] == value,
            "A filed survival witness changes the original input or the specified holder reading")
    return state


def complete_census(before, case, issued):
    law, axes, slot, holder = case["knot"], case["axes"], case["replaced_slot"], case["holder"]
    after = before + (law,)
    require(issued["axes"] == list(axes) and issued["holder"] == holder and issued["knot"] == list(law)
            and issued["retained_axes"] == list(axes[:slot] + axes[slot + 1:])
            and issued["before_stage_sha256"] == digest(before) and issued["after_stage_sha256"] == digest(after),
            "The published original census names another history or projection")
    earlier_independent_states = exact_parent_states(before[:-1])
    states_before = tuple(s for s in earlier_independent_states if obeys(s, (mask(before[-1]),)))
    states_after = tuple(s for s in states_before if obeys(s, (mask(law),)))
    pre, post = grouped(states_before), grouped(states_after)
    require(set(post) <= set(pre), "The appended literal knot adds original inputs")
    result = {"distinct_original_inputs_before": len(pre), "distinct_original_inputs_after": len(post),
              "complete_raw_states_before": len(states_before), "complete_raw_states_after": len(states_after),
              "original_inputs_globally_disappearing": len(pre.keys() - post.keys()), "by_sign": {}}
    all_inputs = {}
    holder_incidence = [k for k in after if holder in k]
    single_grown = all(sum(x >= 27 for x in k) == 1 for k in holder_incidence)
    for value, supplied in zip(case["lost"], issued["by_sign"], strict=True):
        sibling = value[:slot] + value[slot].translate(FLIP) + value[slot + 1:]
        support = {u: {s for s in states if word(s, axes) == value} for u, states in pre.items()}
        support = {u: states for u, states in support.items() if states}
        expected = sorted(support)
        received = [r["original_input"] for r in supplied["original_rows"]]
        require(expected == received and supplied["word"] == value and supplied["sibling_word"] == sibling,
                "The issued set of complete original inputs omits or adds at least one supported reading")
        surviving, same_marks, solo_all = 0, 0, 0
        with Project(before) as p, Project(after) as q:
            for u, row in zip(expected, supplied["original_rows"], strict=True):
                require(int(row["original_input_hex"], 16) == u, "Two spellings of an original input disagree")
                fixed = held(ORIGINALS, word(u, ORIGINALS))
                want = p.obtain(axes, value, fixed)
                opposite_before = p.obtain(axes, sibling, fixed)
                absent = q.obtain(axes, value, fixed)
                survives = q.obtain((), "", fixed)
                opposite_after = q.obtain(axes, sibling, fixed)
                require(want is not None and absent is None
                        and (survives is not None) == (u in post)
                        and (opposite_after is not None) == any(word(s, axes) == sibling for s in post.get(u, ()))
                        and (opposite_before is not None) == any(word(s, axes) == sibling for s in pre[u]),
                        "A distinct SAT query disagrees with exact starting-input product enumeration")
                physical_witness(row["before_lost_state"], before, axes, value, u)
                survivor, alternative = row["after_survivor"], row["after_sibling_with_retained_names"]
                require(bool(survivor) == (survives is not None) and bool(alternative) == (opposite_after is not None),
                        "An issued survival row contradicts the two fixed-input queries")
                if survivor:
                    physical_witness(survivor, after, axes, survivor["reading_word"], u)
                    surviving += 1
                if alternative:
                    physical_witness(alternative, after, axes, sibling, u)
                    require(opposite_before is not None, "The surviving holder sign was unavailable at the earlier stage")
                    same_marks += 1
                every_lost_state_can_flip_just_holder = all((s ^ (1 << holder)) in post.get(u, ()) for s in support[u])
                if every_lost_state_can_flip_just_holder:
                    solo_all += 1
                if single_grown and opposite_after is not None:
                    require(every_lost_state_can_flip_just_holder,
                            "Only literal solo-holder incidence was written but another old name has to change")
        counts = {"supporting_original_inputs_before": len(expected), "surviving_original_inputs": surviving,
                  "erased_original_inputs": len(expected) - surviving, "original_inputs_with_sibling_at_same_retained_values": same_marks,
                  "survives_only_on_other_retained_values": surviving - same_marks}
        require(all(supplied[k] == cardinality for k, cardinality in counts.items())
                and supplied["all_supporting_original_inputs_erased"] == (surviving == 0)
                and supplied["same_input_holder_change_exists"] == (same_marks > 0),
                "Published survival counts do not account for the complete signed input population")
        result["by_sign"][value] = {**counts, "inputs_allowing_a_solo_28_flip_from_every_lost_state": solo_all,
                                    "complete_lost_states_before": sum(map(len, support.values())),
                                    "exact_original_set_sha256": digest(expected), "sibling_word": sibling}
        all_inputs[value] = set(expected)
    small, large = case["lost"]
    require({u ^ ORIGINAL_MASK for u in all_inputs[small]} == all_inputs[large]
            and not all_inputs[small] & all_inputs[large], "The two signed original cohorts do not complement exactly")
    result["literal_knots_holding_28_through_endpoint"] = holder_incidence
    result["both_signs_certified_as_complementary_input_cohorts"] = True
    return result
