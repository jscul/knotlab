"""Classify the first-mark controls on lower-preserving prefixes already observed in S."""

import gzip
import json
from collections import Counter
from time import perf_counter

from replay_s import HERE, digest
from grown_census import history, pins
from grown_controls import complete_siblings, introducing_match, literal, literal_payment, local_match, originals, read_map, remove
from grown_inputs import n_tape, q_tape, remember, require


def qual_source(base, events, prefix, mark):
    m, n = mark["birth"], len(base)
    prior, after = prefix[:-1], prefix
    axes, missing = mark["axes"], mark["words"]
    event = events[m-1]
    comparisons = []
    for holder, birth in mark["available_earlier_holders"]:
        J = events[birth - 1]
        after_j = remove(after, (n + birth - 1,))
        introduced = literal(after_j, axes, missing)
        alternatives = {"holder": holder, "birth": birth, "actual_J": J, "literal_J_return": introduced, "lower_options": []}
        comparisons.append(alternatives)
        if not all(v is not None for v in introduced.values()):
            alternatives["status"] = "introducing_cut_does_not_open_first_mark"
            continue
        siblings = complete_siblings(prior, after, axes, missing, holder)
        alternatives["siblings"] = siblings
        if not all(v["passes"] for v in siblings.values()):
            alternatives["status"] = "earlier_holder_fails_complete_original_siblings"
            continue
        raw = literal_payment(base, events[:m], birth_cut=birth)
        fit = introducing_match(base, events[:m], birth, holder)
        alternatives.update(bare_J=raw, registered_two_write_J=fit)
        if raw["first_whole_stage_failure"] is not None or not fit["passes"]:
            alternatives["status"] = "registered_introducing_comparison_not_paid"
            continue
        for target in missing:
            paid = originals(fit["stage"], pins(read_map(axes, holder, 1), target))
            literal_originals = originals(after_j, pins(axes, target))
            require(paid.keys() == literal_originals.keys(), "The introducing two-write rule changes complete original projections")
        for allowed in mark["literal_returning_lowers"]:
            index = allowed["index"]
            lower = literal_payment(base, events[:m], lower_index=index, allow_alternates_before=m)
            record = {"lower_index": index, "lower": base[index], "lower_actual_payments": lower, "matched_first_mark": None,
                      "status": "same_lower_cannot_pay"}
            alternatives["lower_options"].append(record)
            if not lower["passes"]:
                continue
            forbidden = set(axes) | set(event["knot"]) | set(J["knot"]) | set(base[index])
            matched = local_match(prior, event, forbidden)
            record["matched_first_mark"] = matched
            record["status"] = "no_local_matched_anchor"
            if not matched["passes"]:
                continue
            older_routes = remove(after, (index,))
            p, _ = matched["private"]
            branches = {"literal_first_mark_cut": prior, "lower_cut": older_routes, "introducing_cut": after_j,
                        "matched_neutral": matched["neutral_stage"], "matched_true": matched["true_stage"]}
            cohorts = {}
            for label, view in branches.items():
                typed = read_map(axes, p, 2) if label.startswith("matched_") else axes
                cohorts[label] = {w: {"originals": [hex(k) for k in sorted(originals(view, pins(typed, w)))]} for w in missing}
            for w in missing:
                require(cohorts["literal_first_mark_cut"][w] == cohorts["matched_neutral"][w]
                        and not cohorts["matched_true"][w]["originals"], "A first mark's matched true/neutral projections fail their lost words")
            record.update(status="paid_first_mark_no_later_claim", exact_original_cohorts=cohorts)
        alternatives["status"] = "paid_first_mark_no_later_claim" if any(x["status"] == "paid_first_mark_no_later_claim" for x in alternatives["lower_options"]) else "no_paid_lower_and_local_first_control"
    return comparisons


def run():
    path = HERE / "reconciliation.json.gz"
    source = json.loads(gzip.decompress(path.read_bytes()))["evidence"]
    own = json.loads(gzip.decompress((HERE / "result.json.gz").read_bytes()))["evidence"]
    counts, detail, payable = Counter(), [], []
    for accepted, item in zip(own["results"], source["all_exact_matching_arms"], strict=True):
        group, arm = accepted["group"], accepted["arm"]
        candidates = [x for x in accepted["enrollment"] if x["literal_returning_lowers"]]
        if not candidates:
            continue
        base, events, _, _, refs = q_tape(source["input_Q_seal"], group, arm, need_receiving=False)
        stage, _ = history(base, events, digest)
        unlinked = {(row["birth"], tuple(row["axes"])) for row in item["lower_preserving_first_only_readings"]}
        for row in candidates:
            mark = row["birth"], tuple(row["axes"])
            compared = qual_source(base, events, stage[:len(base) + mark[0]], row)
            has = mark in unlinked
            entry = {"group": group, "arm": arm, "mark": row, "comparison": compared,
                     "first_only": has, "physical_stop": refs["stop"]}
            detail.append(entry)
            counts.update(lower_preserving_first_readings=1, first_only_readings=has,
                          with_earlier_holder=bool(compared), roles=len(compared))
            for role in compared:
                counts[role["status"]] += 1
                for lower in role["lower_options"]:
                    if lower["status"] == "paid_first_mark_no_later_claim":
                        payable.append({"group": group, "arm": arm, "birth": mark[0], "axes": mark[1], "words": row["words"],
                                        "actual": row["actual"], "first_only": has, "lower": lower["lower"],
                                        "holder": role["holder"], "holder_birth": role["birth"],
                                        "first_anchor": lower["matched_first_mark"]["anchor"],
                                        "prior_alternates": lower["lower_actual_payments"]["historical_substitutions"],
                                        "original_counts": {k: [len(c["originals"]) for c in v.values()]
                                                            for k, v in lower["exact_original_cohorts"].items()}})
    # Historical calibration repeats only the stipulated earlier mark, which has no prospective standing in S.
    base, events, _, _ = n_tape(7)
    before, _ = history(base, events[:54], digest)
    from replay_s import early_mark
    from grown_census import scan
    old_table = scan(base, events[:54], digest, start=49)
    target = next(row for row in old_table["losses"]["older_16_to_14"] if row["birth"] == 54 and row["axes"] == (28, 29, 32, 35))
    old = qual_source(base, events, before, early_mark(before, base, target))
    require(any(row["holder"] == 28 and row["status"] == "paid_first_mark_no_later_claim" for row in old),
            "The fully documented N first mark fails its registered introducing and local preparation control")
    return {"S_result_seal": source["S_science"], "Q_input_seal": source["input_Q_seal"], "sources": detail,
            "retrospective_N_b54_registered_control": old, "counts": counts, "payable_first_role_choices": payable,
            "scope": "Only the prefixes through the actual first marks on S and the same archived N calibration; no future growth or selected additional uses."}


if __name__ == "__main__":
    began = perf_counter()
    measured = run()
    print(json.dumps({"receipt": remember(HERE, "source_only_result.json.gz", measured, {"elapsed_s": perf_counter() - began}),
                      "counts": measured["counts"], "payable_first_role_choices": measured["payable_first_role_choices"]}, separators=(",", ":")))
