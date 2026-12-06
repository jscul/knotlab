"""Check the repaired new-source mate by direct finite state enumeration."""

from itertools import combinations
from time import perf_counter

from source398 import output, pair_occurrences, require


BEFORE = ((0, 1, 3), (0, 2, 4), (0, 5, 6), (3, 4, 7), (3, 6, 8), (9, 10, 11))
OLD_AXES, NEW_AXES = (0, 5, 1, 2), (0, 12, 1, 2)
INPUTS = (3, 4, 7, 8, 9, 10)
OLD_MARK, INTRODUCE, NEW_MARK = (3, 4, 5), (9, 11, 12), (3, 6, 12)
LEFT, RIGHT = 12, 13
WORDS = {f"{i:04b}" for i in range(16)}
LOST = ("0100", "1011")


def word(state, axes):
    return "".join(str((state >> v) & 1) for v in axes)


def state_set(stage):
    width = 1 + max(map(max, stage))
    masks = tuple(sum(1 << v for v in row) for row in stage)
    return tuple(bits for bits in range(1 << width) if all(bits & cut not in (0, cut) for cut in masks))


def whole(stage, states):
    width = 1 + max(map(max, stage))
    require(set().union(*stage) == set(range(width)), "One synthetic distinction has no physical source")
    full = {f"{i:03b}" for i in range(8)}
    for row in combinations(range(width), 3):
        required = full - {"000", "111"} if row in stage else full
        require({word(u, row) for u in states} == required, f"A required published synthetic word is absent on {row}")
    return {"states": len(states), "width": width, "triples_checked": width * (width - 1) * (width - 2) // 6}


def append(stage, law, payer):
    supporters = pair_occurrences(stage).get(payer, ())
    fresh = set(law) - set().union(*stage)
    require(supporters and law not in stage and set(payer) < set(law) and (not fresh or fresh == {1 + max(map(max, stage))}),
            "The proposed synthetic current-rule transition cannot be paid exactly")
    next_stage = stage + (law,)
    receipt = whole(next_stage, state_set(next_stage))
    return next_stage, {"knot": law, "payer": payer, "prior_donors": supporters, **receipt}


def run(choices, stage=BEFORE):
    rows = []
    for law, payer in choices:
        stage, done = append(stage, law, payer)
        rows.append(done)
    return stage, rows


def paid_twin(mark):
    translated = lambda knot: tuple(v + 2 if v >= LEFT else v for v in knot)
    return run((((9, 10, LEFT), (9, 10)), ((9, LEFT, RIGHT), (9, LEFT)), mark,
                (translated(INTRODUCE), (9, 11)), (translated(NEW_MARK), (3, 6))))


def projected_inputs(states, axes, sign):
    return {word(u, INPUTS): u for u in states if word(u, axes) == sign}


def signed(shape, post, cut, pre):
    other = shape[:1] + str(1 - int(shape[1])) + shape[2:]
    require({word(u, OLD_AXES) for u in cut if word(u, NEW_AXES) == shape} == {shape}, "The omission has a wrong signed source")
    old_inputs = projected_inputs(pre, NEW_AXES, shape)
    intact_siblings = projected_inputs(post, NEW_AXES, other)
    returned = projected_inputs(cut, NEW_AXES, shape)
    fixed_before = {k: u for k, u in old_inputs.items() if word(u, OLD_AXES) == other}
    fixed_after = {k: u for k, u in intact_siblings.items() if word(u, OLD_AXES) == other}
    former = {word(u, INPUTS) for u in post if word(u, NEW_AXES) == shape and word(u, OLD_AXES) == other}
    pre_mates = returned.keys() & fixed_before.keys()
    post_mates = returned.keys() & fixed_after.keys()
    require(len(old_inputs) == len(old_inputs.keys() & intact_siblings.keys()) == 4 and len(returned) == 8
            and len(pre_mates) == len(post_mates) == 4 and not former, "The newest paid mate does not distinguish the former contradiction")
    u = min(post_mates)
    return {"lost": shape, "intact_allowed_sibling": other, "complete_original_siblings": len(old_inputs), "omission_originals": len(returned),
            "intact_pre_same_h_reversal": len(pre_mates), "intact_post_both_reversed": len(post_mates), "intact_post_same_h_reversal": len(former),
            "one_same_original_witness": {"complete_original_word": u, "omission_after": hex(returned[u]),
                "intact_before_same_h": hex(fixed_before[u]), "intact_after_different_h": hex(fixed_after[u])}}


def payment_control():
    base = ((0, 1, 2), (3, 4, 5))
    true_prior, made = append(base, (0, 1, 3), (0, 1))
    missed = (0, 3, 6)
    drawn = (0, 3)
    _, wanted = append(true_prior, missed, drawn)
    later, independent_later = append(base, (0, 2, 3), (0, 2))
    require(drawn not in pair_occurrences(base) and drawn in pair_occurrences(later), "The small current-pair recovery control is absent")
    _, different_order = append(later, missed, drawn)
    return {"true_prior_payment": made, "next_exact_write": wanted, "omission_missing_payer_at_the_clock": True,
            "different_later_write_supplies_same_pair": independent_later, "next_write_can_pay_in_changed_order": different_order,
            "original_past_payment_can_resume": False}


def main():
    started = perf_counter()
    actual, actual_steps = run(((OLD_MARK, (3, 4)), (INTRODUCE, (9, 11)), (NEW_MARK, (3, 6))))
    bare, bare_steps = run(((INTRODUCE, (9, 11)), (NEW_MARK, (3, 6))))
    true, true_steps = paid_twin((OLD_MARK, (3, 4)))
    neutral, neutral_steps = paid_twin(((5, LEFT, RIGHT), (LEFT, RIGHT)))
    pre, post, cut = state_set(actual[:-1]), state_set(actual), state_set(bare)
    projected = lambda u: (u & ((1 << LEFT) - 1)) | ((u >> (LEFT + 2)) << LEFT)
    require({projected(u) for u in state_set(true)} == set(post) and {projected(u) for u in state_set(neutral)} == set(cut),
            "The paid true or neutral changes full real assignments")
    require({word(u, NEW_AXES) for u in pre} == WORDS and {word(u, NEW_AXES) for u in post} == WORDS - set(LOST)
            and {word(u, OLD_AXES) for u in state_set(actual[:len(BEFORE) + 1])} == WORDS - set(LOST),
            "The small example fails exact sixteen-to-fourteen formation")
    result = {"scope": "synthetic newest signed return only, no H proposal or six-cut claim", "old_axes": OLD_AXES, "new_axes": NEW_AXES,
              "complete_original_axes": INPUTS, "starting_roster": BEFORE, "starting_gate": whole(BEFORE, state_set(BEFORE)),
              "actual": actual_steps, "bare_omission": bare_steps, "matched_true": true_steps, "matched_neutral": neutral_steps,
              "signed": {w: signed(w, post, cut, pre) for w in LOST}, "chronological_payment_control": payment_control(), "new_h_draws": 0}
    print(output("predicate_calibration.json.gz", result, {"elapsed_s": perf_counter() - started}))


if __name__ == "__main__":
    main()
