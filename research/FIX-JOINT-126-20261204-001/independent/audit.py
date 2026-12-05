"""Check the sealed first passing offer, all refusals that preceded it, and the input census."""

from collections import Counter
import gzip
from hashlib import sha256
from itertools import combinations
import json
import subprocess

from referee import (ARTIFACT, FOLLOWUP_SHA, FROZEN, FULL_INPUT_MASK, HERE, HOLDER, ORIGINALS, ROOT,
                     OfferGate, admitted, atomic_record, candidate_order, check_freeze, conditioned_port_rows,
                     endpoint, exact, freedom, full_gate, load_terminal, projected_holder, published_defect, require,
                     signed_outcome, signed_partitions, signed_twins)


SEAL_REVISION = "d37bd619b72234f7072826101f34174e9410071b"
SELECTION_SHA = "9e10100db2a59bbd43604bfb5d62418d8ce4faa717e70b937a2c400b9c5eca1e"
PAST = "RELEASE-SHARED-27-20261204-001"
BASELINE_DATA = ROOT / "artifacts" / PAST / (PAST + "-E001_endpoint_and_continuation") / "inputs/words.json.gz"
BASELINE_SHA = "104afd8f821a2d6c3e8190ebfcf5d1d74f99fa67e9bdd7014749ecb1862ddec9"


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True).stdout


def sealed(name):
    path = ARTIFACT / "search" / name
    blob = git("show", f"{SEAL_REVISION}:{path.relative_to(ROOT)}")
    require(blob == path.read_bytes(), f"Working record differs from the sealed search: {name}")
    return json.loads(blob), sha256(blob).hexdigest()


def support_and_order(stage, digest, summary, selected, issued_classes):
    partitions = signed_partitions(stage, ORIGINALS)
    require(int(issued_classes["target_hex"], 16) == ORIGINALS[0] and issued_classes["holder"] == HOLDER,
            "The registered sign classes were computed for a different fixed original word")
    for sign, row in enumerate(issued_classes["classifications_by_sign"]):
        own = partitions[ORIGINALS[0], sign][0]
        groups = tuple(sorted(tuple(group["members"]) for group in row["classes"]))
        assignment = {member: group["representative"] for group in row["classes"] for member in group["members"]}
        require(own == groups and row["class_of"] == [assignment[i] for i in sorted(assignment)],
                "The literal class boundaries of the signed completion space differ")
    count, ordered = candidate_order(stage, partitions)
    native = count["native_roster"]
    issued = summary["menu"]
    require((issued["old_unwritten_distinct"], issued["fresh_distinct"], issued["all_native_distinct"],
             issued["held_pair_wedges"], issued["held_pair_triangles"], issued["old_pair_third_channels_after_repeats_removed"])
            == (native["old"], native["fresh"], native["old"] + native["fresh"], native["old_double_support_overcount"],
                native["old_triple_support_inclusion_exclusion"], native["raw_pair_third_channels_on_three_distinct_old_names"] - 3 * len(stage)),
            "The independently counted native roster differs")
    both = count["old_erasing_both_signs"]
    require(issued["old_exact_screen"] == {"neither_disappears": count["old_erasing_neither_sign"], "both_disappear": both,
                                          "only_0_disappears": count["old_erasing_sign_0"] - both,
                                          "only_1_disappears": count["old_erasing_sign_1"] - both}
            and issued["passing_exact_screen_by_list"] == count["candidate_groups"] and len(ordered) == summary["ranked_candidates"],
            "The signed equality filter omitted or added a cohort of offers")
    trials = summary["registered_checks"]
    require(summary["registered_gate_budget"] == 384 and 1 <= len(trials) == summary["reached"] == selected["rank"] <= 384
            and trials[-1]["gate_pass"] and all(not r["gate_pass"] for r in trials[:-1])
            and summary["remaining_untested"] == len(ordered) - len(trials) and selected["pre_stage_sha256"] == digest,
            "The filed test does not end at its first passing position within the registered cap")
    counters = Counter()
    failed = []
    for rank, (row, order) in enumerate(zip(trials, ordered), 1):
        knot = order["triple"]
        label = order["group"]
        counters[label] += 1
        killed = order["excluded_sign_on_first_original"]
        require((row["rank"], tuple(row["knot"]), row["list"], row["within_list"], row["killed_at_first_target"])
                == (rank, knot, label, counters[label], killed), "The search differs from the preregistered A/B/C interleaving or within-list digest")
        signed = signed_outcome(stage, knot)
        require([item["allowed_signs"] for item in signed] == [[1 - killed], [killed]], "A checked candidate fails the prior target-sign filter")
        if row["gate_pass"]:
            require((tuple(selected["knot"]), selected["list"], selected["rank_within_list"], selected["sort_hash"],
                     tuple(map(tuple, selected["sponsoring_pairs"]))) == (knot, label, counters[label], order["order_digest"], order["support_pairs"]),
                    "The recorded winner has a different order, offer or held-pair support")
            continue
        supplied = row["gate_failure"]
        port, word = tuple(supplied["triple"]), supplied["missing_required_word"]
        certificate = published_defect(stage, knot, port, word)
        original = int(supplied["pre_full_state_hex"], 16)
        require(certificate["was_written_after"] == supplied["written_after"] and all(admitted(original, law) for law in stage)
                and exact.as_word(original, port) == word, "A reported refusal has an invalid prior full state")
        failed.append({"rank": rank, "offer": knot, "failed_gate_certificate": certificate})
    require(all(counters[k] == n for k, n in summary["reached_by_list"].items())
            and {k: n - counters[k] for k, n in count["candidate_groups"].items()} == summary["untested_by_list"],
            "The checked and untested denominators by list differ")
    return {"filtered_roster": count, "exact_rank": selected["rank"], "catalogue_full_order_sha256": exact.stamp([r["triple"] for r in ordered]),
            "independent_preceding_gate_refusals": failed, "remaining_untested": len(ordered) - len(trials),
            "signed_target_tests": 4 * len(trials)}


def validate_models(stage, knot, given, expected, raw=None, sign=None):
    require(set(given) == set(expected), "The projected word table differs from independent literal pins")
    for word, state in given.items():
        mask = int(state, 16)
        require((raw is None or (mask & FULL_INPUT_MASK == raw and (mask >> HOLDER) & 1 == sign))
                and exact.as_word(mask, knot) == word and all(admitted(mask, law) for law in stage), "A supplied projected word witness fails raw validation")


def fixed_words(stage, selected, witness_gate):
    knot = tuple(selected["knot"])
    post = stage + (knot,)
    for phase, laws, target in (("before", stage, "raw_words_before"), ("after", post, "raw_words_after")):
        validate_models(laws, knot, selected["raw_projection_states"][phase], witness_gate[target])
    before_rows = conditioned_port_rows(stage, knot)
    after_rows = conditioned_port_rows(post, knot)
    for pre, after in zip(before_rows, after_rows, strict=True):
        raw, sign = pre["original"], pre["holder_sign"]
        given = selected["fixed_original_input_checks"][hex(raw)]
        row = given["by_sign"][str(sign)]
        require(bool(after["words"]) == (sign == given["surviving_126"]) and given["surviving_126"] == 1 - given["killed_126"],
                "The reported surviving signed word differs")
        validate_models(stage, knot, row["before"], pre["words"], raw, sign)
        validate_models(post, knot, row["after"], after["words"], raw, sign)
    return {"before": before_rows, "after": after_rows}


def projections(stage, selected):
    knot = tuple(selected["knot"])
    post = stage + (knot,)
    before, after = (projected_holder(roster, HOLDER) for roster in (stage, post))
    old = BASELINE_DATA.read_bytes()
    require(sha256(old).hexdigest() == BASELINE_SHA, "The 826 archived original identities differ")
    history = json.loads(gzip.decompress(old))
    original = {row[0]: row[3][-1][0] for row in history}
    require({k: v for k, v in original.items() if v} == before and set(after) <= before.keys()
            and all(after[word] & ~old_mask == 0 for word, old_mask in before.items() if word in after),
            "The direct fixed-input projection changes the frozen prior domain or restores a sign")
    joint = freedom(stage, before)
    require(tuple(row["raw_input"] for row in joint["companion_inputs"]) == ORIGINALS, "The two declared joint inputs are not the exact native baseline")
    post_freedom = freedom(post, after)
    require(post_freedom["solo_inputs"] == post_freedom["open_inputs"] and not post_freedom["companion_inputs"],
            "The selected birth leaves or creates another surviving non-solo ambiguity")
    ledger = [[word, mask, after.get(word, 0)] for word, mask in sorted(original.items())]
    folder = ARTIFACT / "projection"
    published_path = folder / "summary.json"
    published = json.loads(published_path.read_bytes())
    stored = gzip.decompress((folder / published["word_masks_file"]).read_bytes())
    require(sha256(stored).hexdigest() == published["word_masks_sha256_uncompressed"] and ledger == json.loads(stored)
            and published["selection_receipt"]["sha256"] == SELECTION_SHA and published["source_history_sha256"] == FOLLOWUP_SHA,
            "An original word or both-holder-mask ledger differs from the sealed witness")
    for phase, roster in (("before", stage), ("after", post)):
        witness = published["global_twin_" + phase]
        require(not witness["globally_determined"], "The filed global determination disagrees with the surviving ambiguous words")
        signed_twins(witness["opposing_states_hex"], roster, HOLDER)
    counts = [[0] * 4 for _ in range(4)]
    for _, a, b in ledger:
        counts[a][b] += 1
    require(counts == published["census"]["pre_by_post_counts"], "A reported whole-domain transition count differs")
    changed = [[f"0x{word:07x}", a, b] for word, a, b in ledger if a != b]
    return {"original_rows_verified": len(ledger), "projection_file_sha256": sha256(published_path.read_bytes()).hexdigest(),
            "before_matrix_to_after": counts, "changed_original_words": changed, "feasible_before": len(before), "feasible_after": len(after),
            "open_before": sum(v == 3 for v in before.values()), "open_after": sum(v == 3 for v in after.values()), "actual_joint_baseline_words": ORIGINALS,
            "post_solo_flips": {"count": post_freedom["solo_inputs"], "exact_ids": post_freedom["solo_original_word_identities"],
                                "example_opposite_pair": post_freedom["example_solo_pair"]}}


def old_timing(knot):
    _, record, base, _, births = load_terminal()
    require(knot not in base + births, "The retrospective check must use the original unintervened history")
    first = {x: next((i for i, law in enumerate(births, 1) if x in law), None) for x in knot}
    require(all(i is not None for i in first.values()), "A named offer member never occurs in the actual history")
    earliest = max(first.values())
    before_first, after_first = base + births[:earliest - 1], base + births[:earliest]
    require(earliest == 1295 and first[514] == earliest and births[earliest - 1] == (16, 90, 514)
            and 514 not in exact.names(before_first) and set(knot) <= set(exact.names(after_first)),
            "The first co-presence of the offer's members differs from the archived birth")
    oldest = conditioned_port_rows(after_first, knot)
    terminal = conditioned_port_rows(base + births, knot)
    tables = [(row["original"], row["holder_sign"], list(row["words"])) for row in oldest]
    require(tables == [(row["original"], row["holder_sign"], list(row["words"])) for row in terminal]
            == [(ORIGINALS[0], 0, ["010", "011"]), (ORIGINALS[0], 1, ["111"]),
                (ORIGINALS[1], 0, ["000"]), (ORIGINALS[1], 1, ["100", "101"])],
            "The fixed signed triple relation differs between first co-presence and the actual terminal prefix")
    supported_after = {pair: next(((i, law) for i, law in enumerate(births, 1) if set(pair) <= set(law)), None)
                       for pair in combinations(knot, 2)}
    require(supported_after == {(126, 324): None, (126, 514): None, (324, 514): (1350, (90, 324, 514))}
            and not any(set(pair) <= set(law) for law in base for pair in supported_after),
            "The independently recomputed first pair sponsorship differs")
    return {"source_stage_sha256": record["stage_sha256"], "kind": "retrospective explanatory check",
            "first_occurrence_by_name": first, "first_coexistence": earliest, "first_common_word_tables": oldest, "terminal_word_tables": terminal,
            "faithful_gate_not_evaluated_on_this_offer_at_earlier_times": True,
            "all_middle_tables_identical_by_nested_projection": [earliest, len(births)],
            "pair_sponsorship": [{"pair": pair, "first_presence": outcome} for pair, outcome in supported_after.items()]}


def work():
    check_freeze()
    git("merge-base", "--is-ancestor", FROZEN, SEAL_REVISION)
    marker, marker_sha = sealed("selection.json")
    summary, summary_sha = sealed("summary.json")
    classes, classes_sha = sealed("classes.json")
    require(marker_sha == SELECTION_SHA == summary["selection_sha256"] and classes_sha == summary["classes_sha256"]
            and marker["source_sha256"] == summary["source_sha256"] == FOLLOWUP_SHA, "The search, classes, or winning source seal differs")
    stage, digest = endpoint()
    selection_order = support_and_order(stage, digest, summary, marker, classes)
    knot = tuple(marker["knot"])
    require(marker["post_stage_sha256"] == exact.stamp(stage + (knot,)), "The accepted marker changes more than the one offered law")
    before = OfferGate(stage).inspect()
    require(before["passes"] and before["triple_tables_examined"] == marker["triple_universe_in_each_check"], "Independent frozen baseline gate fails")
    after = full_gate(stage, knot)
    return {"seal_revision": SEAL_REVISION, "selection_sha256": marker_sha, "summary_sha256": summary_sha,
            "issued_classification_sha256": classes_sha, "selected_knot": knot, "held_pairs": marker["sponsoring_pairs"],
            "stage_and_augmented_gate": {"before": before, "after": after}, "exact_order": selection_order,
            "conditional_port_rows": fixed_words(stage, marker, after), "original_domain": projections(stage, marker),
            "historical_read_before_test": old_timing(knot)}


if __name__ == "__main__":
    result = work()
    path = HERE / "audit.json"
    atomic_record(path, result)
    print(path)
