"""Verify the sealed suffix, every exact gate proof, and the complete-state claims."""

from collections import Counter
from copy import deepcopy
from importlib.util import module_from_spec, spec_from_file_location
import json
import sys

from survival import HERE, INITIAL, OLD_DESIGN, ORIGINAL_MASK, PREVIOUS, old_archive
from suffix_replay import RESULT

sys.path.insert(0, str(PREVIOUS))
from gate_census import held, mask, obeys, require, word
from readings import OLD_LOST, Project, Q
from replay import digest
sys.path.pop(0)

previous_spec = spec_from_file_location("birth25_issued_evidence", PREVIOUS/"issued.py")
previous_issued = module_from_spec(previous_spec)
previous_spec.loader.exec_module(previous_issued)
actual_gate_receipts = previous_issued.actual_gate_receipts
canonical_replay = previous_issued.canonical_replay
model = previous_issued.model
observed_words = previous_issued.observed_words
raw_cases = previous_issued.raw_cases
receipt_loader = previous_issued.receipt_loader


RESULT_SHA = "9c39d6f4a0454d3b03377967d67755350366b009727c0382e03c19e4c1b3866c"


def same_input_certificates(primary, independent, before):
    axes = tuple(independent["axes"])
    retained = tuple(independent["same_input"]["retained_names"])
    new = tuple(independent["knot"])
    after = before + (new,)
    require(primary["passes"] == independent["same_input"]["both_signs_match_at_fixed_input"]
            and primary["pre_stage_sha256"] == digest(before) and primary["post_stage_sha256"] == digest(after)
            and tuple(primary["shared_original_names"]) == INITIAL and tuple(primary["retained_axes"]) == retained,
            "An issued same-input query uses different raw laws or fixed values")
    witnesses = 0
    checked = {}
    for sign in primary["by_sign"]:
        lost = sign["lost_word"]
        expect = independent["same_input"]["by_lost_word"][lost]
        passes = expect["same_input_with_retained_values"]["compatible"]
        earlier_twin = expect["opposite_holder_values_before"]["compatible"]
        semantic_reason = ("fixed_input_resolution" if passes else "no_same_input_choice_before" if not earlier_twin
                           else "no_same_input_sibling_after")
        require(sign["sibling_word"] == expect["target_sibling"] and sign["retained_word"] == expect["retained_word"]
                and sign["passes"] == passes and sign["global_loss_verified"] and sign["reason"] == semantic_reason
                and (sign["two_copy_before"]["result"] == "SAT") == earlier_twin
                and (sign["three_copy_through_birth"]["result"] == "SAT") == passes,
                "The same-input truth status differs between the two-copy and issued three-copy checks")
        require(bool(sign["witnesses"]) == passes, "A positive same-input result lacks literal witnesses")
        if not passes:
            continue
        assigned = {}
        for label, witness in sign["witnesses"].items():
            physical = int(witness["actual_state_hex"], 16)
            desired = lost if label == "pre_with_lost" else expect["target_sibling"]
            roster = after if label == "post_with_sibling" else before
            require(0 <= physical < 2**31 and word(physical, axes) == desired and obeys(physical, tuple(map(mask, roster)))
                    and word(physical, INITIAL) == witness["starting_input_word"]
                    and (physical & ORIGINAL_MASK) == int(witness["starting_input_hex"], 16)
                    == int(sign["starting_input"]["starting_input_hex"], 16)
                    and word(physical, retained) == expect["retained_word"],
                    "An issued pair changes an earlier value, misses its retained word, or violates a written knot")
            assigned[label] = physical
            witnesses += 1
        require(set(assigned) == {"pre_with_lost", "pre_with_sibling", "post_with_sibling"} and
                not obeys(assigned["pre_with_lost"], (mask(new),)), "There is no exact surviving-input trio across the written change")
        checked[lost] = {"starting_input_hex": sign["starting_input"]["starting_input_hex"],
                         "pre_lost_hex": hex(assigned["pre_with_lost"]), "post_sibling_hex": hex(assigned["post_with_sibling"]),
                         "changed_names": [v for v in range(31) if (assigned["pre_with_lost"] ^ assigned["post_with_sibling"]) >> v & 1]}
    return witnesses, checked


def closest_raw_starts(given, independent, real, source):
    axes = tuple(independent["axes"])
    offer = tuple(independent["knot"])
    retained = tuple(independent["same_input"]["retained_names"])
    report = {}
    for label, before in (("birth24", real["C"]), ("lower13", real["L"])):
        stage = before + (offer,)
        with Project(stage) as cut:
            rows = {}
            for case in given["cuts"][label]:
                target = case["reading_word"]
                old_values = list(cut.table(Q, complement=False, more=held(axes, target)))
                candidates = {}
                for cause in ("restored", "via_old_quartet", "bypass"):
                    witness = case[cause]
                    if witness is None:
                        continue
                    state = model(witness, stage, source, axes, target)
                    candidates[cause] = {"starting_input_hex": hex(state & ORIGINAL_MASK), "starting_input_bits": word(state, INITIAL),
                                         "complete_state_hex": hex(state), "older_quartet": word(state, Q),
                                         "retained_values": word(state, retained)}
                rows[target] = {"all_old_quartet_words_in_exact_restoration": old_values, "issued_witness_starts": candidates}
        report[label] = rows
    return report


def compatible_and_reachable(issued_cut_receipt, axes):
    """Separate compatible bit patterns from words admitting a complete state."""
    normalized = deepcopy(issued_cut_receipt)
    open_syntax_without_complete_restore = 0
    for rows in normalized["cuts"].values():
        for row in rows:
            target = row["reading_word"]
            compatible = [value for value in OLD_LOST
                          if all(target[axes.index(v)] == value[Q.index(v)] for v in Q if v in axes)]
            require(compatible == row["compatible_old_forbidden_words"], "The syntactically compatible old word differs")
            if row["old_quartet_restores"]:
                require(len(compatible) == 1, "A purported old-quartet restoration has no compatible old word")
            else:
                open_syntax_without_complete_restore += bool(compatible)
                row["compatible_old_forbidden_words"] = []
    return normalized, open_syntax_without_complete_restore


def run():
    local = json.loads((HERE/"suffix_replay.json").read_text())
    read, hashes = receipt_loader(local["science_revision"])
    summary = read({"path": RESULT, "sha256": RESULT_SHA})
    base, births, real, _, _ = old_archive(OLD_DESIGN)
    source = base + births[:21]
    stage = real["A"]
    require(summary["first_rank"] == local["actual_first_rank"] == 835 and summary["last_rank"] == local["actual_last_rank"] == 2508
            and summary["winner"] is None and local["winner"] is None and summary["unexamined"] == 0,
            "Scientific stop disagrees with independent replay")
    gates = read(summary["evidence"]["gates"])
    covers = actual_gate_receipts(stage, {"rows": gates}, local["checked_offer_prefix"])
    obs = read(summary["evidence"]["readings"])
    categories = observed_words({"baseline": obs["baseline"], "arms": obs["offers"]}, local)
    checked_knotlab = {f"{c['rank']}-{c['holder']}-{c['replaced_slot']}-{c['smaller_lost']}":
                      canonical_replay(obs["canonical"], [c])[str(c["rank"])] for c in local["canonical_losses"]}

    by_cut = {k: Counter() for k in ("birth24", "lower13")}
    by_cut_for_both = {k: Counter() for k in by_cut}
    counts = Counter()
    nearest = None
    for over, owned in zip(summary["losses"], local["canonical_losses"], strict=True):
        actual = read(over["actual_receipt"])
        literal, syntactic_only = compatible_and_reachable(actual, tuple(owned["axes"]))
        counts["compatible_old_bit_patterns_without_complete_restoration"] += syntactic_only
        attached = {"rank": over["arm_rank"], **{key: over[key] for key in ("axes", "knot", "holder", "replaced_slot")}, **literal}
        require(over["arm_rank"] == owned["rank"] and over["paid_pass"] is None and not owned["causal"]["qualifies_for_paid_check"],
                "A candidate diverges from the original rank, or a strict paid finalist is missing")
        counts["raw_causal_and_sibling_states"] += raw_cases([attached], [owned], real, source)
        fixed = read(over["fixed_receipt"])
        verified, actual_pairs = same_input_certificates(fixed, owned, stage)
        counts["same_input_complete_states_checked"] += verified
        counts["same_input_pairs_with_actual_resolution"] += fixed["passes"]
        for cut, rows in actual["cuts"].items():
            first = rows[0]
            if not first["restores"]:
                classification = "absent"
            elif first["still_possible_when_old_quartet_reimposed"]:
                classification = "with_bypass"
            else:
                classification = "only_through_old_forbidden_pair"
            by_cut[cut][classification] += 1
            if first["old_quartet_restores"]:
                by_cut[cut]["any_old_forbidden_route"] += 1
            if actual["restoring_cuts"] == 2:
                by_cut_for_both[cut][classification] += 1
                if first["old_quartet_restores"]:
                    by_cut_for_both[cut]["any_old_forbidden_route"] += 1
        if over["arm_rank"] == 1244:
            nearest = {"issued_identical_intact_input_witnesses": actual_pairs,
                       "issued_original_inputs_in_each_cut": closest_raw_starts(actual, owned, real, source)}
    require(len(local["canonical_losses"]) == len(checked_knotlab) == summary["counts"]["new_knot"],
            "The canonical projection denominator disagrees")
    require(sum(categories.values()) == summary["counts"]["readings"] == 4416
            and summary["lawful"] == covers["all_required_words_covered_by_concrete_states"] == 368
            and summary["refused"] == covers["negative_independently_checked_RUP"] == 1306
            and counts["same_input_pairs_with_actual_resolution"] == summary["fixed_input_loss_pairs"] == 5
            and summary["paid_controlled_loss_pairs"] == 0 and nearest, "Sealed experiment tallies differ")
    final = {"science_revision": local["science_revision"], "checked_issued_digests": hashes, "whole_stage_gate_receipts": covers,
             "quadruple_reading_categories": dict(categories), "independent_knotlab_checks": checked_knotlab,
             "all_18_losses_by_raw_cut": by_cut, "12_both_cut_losses_by_raw_cut": by_cut_for_both,
             "rank_1244": nearest, **dict(counts)}
    (HERE/"sealed_reconciliation.json").write_text(json.dumps(final, indent=2) + "\n")
    return final


if __name__ == "__main__":
    result = run()
    print(json.dumps({k: v for k, v in result.items() if k not in ("checked_issued_digests", "rank_1244")}, indent=2))
