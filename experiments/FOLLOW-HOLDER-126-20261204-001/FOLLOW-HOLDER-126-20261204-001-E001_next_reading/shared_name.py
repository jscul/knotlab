"""Explain the continued freedom of 126 using only the two recorded knots that contain it."""

from collections import Counter
import gzip
from hashlib import sha256
from itertools import product
import json

from pysat.solvers import Glucose4

from cohorts import (COHORT_SHA, COHORT_SOURCE, HISTORY, HOLDER, LABELS, OUT, START,
                     clauses, full_state, marker, pins_for, read_pinned, valid)

EXPECTED = "ca9c0afe2b35a5863daa1f0e220ac8347dcfe18c4c1316b323d3573dcd4e49f5"
INTRO = [3, 27, 126]
REUSE = [27, 28, 126]


def direct_map(solver, word):
    pins = pins_for(word)
    return sum(1 << sign for sign in (0, 1) if solver.solve(
        assumptions=[*pins, HOLDER + 1 if sign else -HOLDER - 1]))


def lookup(stage, baseline, loss_rows, step):
    touching = [law for law in stage if HOLDER in law]
    expected = [INTRO, REUSE] if step >= 313 else [INTRO]
    if touching != expected:
        raise ValueError("The local description does not cover every actual occurrence")
    remainder = [law for law in stage if HOLDER not in law]
    tally = Counter()
    equivalent = 0
    with Glucose4(bootstrap_with=clauses(remainder)) as rest, Glucose4(bootstrap_with=clauses(stage)) as actual:
        for word, old27 in baseline:
            pins = pins_for(word)
            present = rest.solve(assumptions=pins)
            predicted = 0
            if present:
                opposite_on_27 = -(27 + 1) if old27 else 27 + 1
                if rest.solve(assumptions=[*pins, opposite_on_27]):
                    raise ValueError("Previously fixed 27 has the other sign")
                predicted = 1 << (1 - old27)
                other_sign = ((word >> 3) & 1) != old27
                if other_sign and step >= 313:
                    opposite_on_28 = -(28 + 1) if old27 else 28 + 1
                    other_sign = rest.solve(assumptions=[*pins, opposite_on_28])
                if other_sign:
                    predicted |= 1 << old27
            seen = direct_map(actual, word)
            if seen != predicted or seen != marker(loss_rows[word][1], step):
                raise ValueError("The reduced-law rule differs from either exact full-stage projection")
            equivalent += bool(present)
            tally[loss_rows[word][0], seen] += 1
    return {"step": step, "incident_knots": touching, "other_laws": len(remainder),
            "feasible_original_words_with_or_without_the_incident_knots": equivalent,
            "all_checked_words": len(baseline),
            "initially_open": {label: tally[3, mask] for mask, label in enumerate(LABELS)}}


def equality_witness(stage):
    """The registered opening of the first triple supplies a state with 27=126."""
    width = 1 + max(name for knot in stage for name in knot)
    equal_pairs = []
    with Glucose4(bootstrap_with=clauses(stage)) as solver:
        for bit in (0, 1):
            sign = 1 if bit else -1
            if not solver.solve(assumptions=[sign * (27+1), sign * (126+1)]):
                raise ValueError("The founding triple failed to realize a required mixed word")
            before = full_state(solver, width)
            after = before ^ (1 << HOLDER)
            if not valid(before, stage) or not valid(after, stage):
                raise ValueError("Flipping 126 away from 27 failed the recorded growth stage")
            equal_pairs.append({"from_27_and_126": [bit,bit], "original": f"0x{(before & ((1<<27)-1)):07x}",
                                "before": hex(before), "after_changing_only_126": hex(after)})
    return equal_pairs


def main():
    history = json.loads(read_pinned(HISTORY, EXPECTED))
    births, base = history["births"], history["base"]
    if len(births) != 875 or history["determined_at"] is not None or history["use"] is not None:
        raise ValueError("This diagnosis belongs to the one undetermined 875-birth history")
    rows = json.loads(gzip.decompress((OUT / "inputs/all_inputs.json.gz").read_bytes()))
    losses = {word: (initial, [loss0, loss1]) for word, initial, loss0, loss1, solo in rows}
    original_ledger = json.loads(gzip.decompress(read_pinned(COHORT_SOURCE, COHORT_SHA)))
    baseline = [(row[0], row[-1] - 1) for row in original_ledger]
    stages = [lookup(base+births[:k], baseline, losses, k) for k in (275, 312, 313, 875)]
    truth = {}
    for a, b, c in product((0,1), repeat=3):
        direct = [v for v in (0,1) if len({a,b,v}) > 1 and len({b,c,v}) > 1]
        rule = sorted({1-b} | ({b} if a == c == 1-b else set()))
        if direct != rule:
            raise ValueError("Two-knot extension rule failed")
        truth[f"{a}{b}{c}"] = direct
    resolved_only = Counter()
    simultaneous_losses = Counter()
    later_loss = Counter()
    for initial, (first0, first1) in losses.values():
        if initial != 3 or first0 is None and first1 is None:
            continue
        if first0 == first1:
            simultaneous_losses[first0] += 1
        else:
            resolved_only[min(t for t in (first0,first1) if t is not None)] += 1
            if first0 is not None and first1 is not None:
                later_loss[max(first0,first1)] += 1
    result = {"history_sha256": EXPECTED, "conditional_on_other_laws": True, "input_order": [3,27,28],
              "allowed_126": truth, "equivalent_original_domains": stages,
              "first_resolution_of_an_initially_ambiguous_input": resolved_only,
              "both_values_lost_at_the_same_birth": simultaneous_losses,
              "an_already_resolved_input_later_lost": later_loss,
              "terminal_equal_then_flip_examples": equality_witness(base+births),
              "necessary_change_to_incidence": "While every law on 126 contains 27, a faithful founding triple admits a state with 27=126. Flipping 126 alone makes those two opposite and leaves every incident knot mixed. The original word is unchanged. A knot containing 126 and omitting 27 is therefore necessary before determination is possible."}
    (OUT / "inputs/shared_name.json").write_text(json.dumps(result, indent=2) + "\n")
    print("Original domains at 275,312,313,875:", [r["feasible_original_words_with_or_without_the_incident_knots"] for r in stages])
    print("Resolved by birth:", sorted(resolved_only.items()), "subsequently lost:", sorted(later_loss.items()))


if __name__ == "__main__":
    main()
