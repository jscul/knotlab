"""Match the issued original-clock tables to all independent signed stage reads."""

from collections import Counter
import json

from gate_receipts import complete, names
from prefix_replay import RESULT, SCOPE
from reconcile import lower_provenance
from supplement import RESULT_SEAL
from timing import timing
from visible_states import FLIP, HIDDEN, HERE, Project, held, mask, obeys, parent, read_at, require, word


CLOCK_SEAL = "449867abe23a9b07851043a3049abf640e26efae"
CLOCK_SHA = "f2363769173ebbc370def18311c1d4f99fb6e038678080d354ff10558f10de6e"


def clock_model(proof, roster, axes, value, hidden=None, hidden_word=None):
    visible = complete(proof["complete_state_hex"], roster, axes, value)
    current = names(roster)
    require(proof["known_values_in_order"] == word(visible, current)
            and int(proof["original_input_hex"], 16) == visible & ((1 << 27) - 1)
            and proof["hidden_values"] == {str(x): (visible >> x & 1) for x in HIDDEN if x in current}
            and (hidden is None or word(visible, hidden) == hidden_word), "Timing witness jumps clocks or changes a visible or hidden value")
    return visible


def exclusions_from_omitted_lower(roster, axes, value, stage, erased, admitted):
    present = names(roster)
    exact = [*held(axes, value)]
    if admitted is not None:
        exact.extend(held((27,), admitted))
    with Project(roster) as solver:
        does = any(solver.obtain(erased, w, exact) is not None for w in ("000", "111"))
    require(does == bool(stage), "The exact first newly available complete state changes under the lower cut")
    if stage:
        fixed = clock_model(stage, roster, axes, value, (27,) if admitted is not None else None, admitted)
        require(not obeys(fixed, (mask(erased),)) and (admitted is None or 27 in present),
                "The claimed lower-only timing state already satisfies the erased knot")
    return does


def scan():
    primary = read_at(RESULT_SEAL, RESULT)["witness"]
    issued = read_at(CLOCK_SEAL, f"research/{SCOPE}/timing.json", CLOCK_SHA)
    base, births, _ = parent()
    offer, axes = tuple(primary["knot"]), tuple(primary["visible"])
    earlier, lower = primary["earlier_birth"], primary["starting_index"]
    first = primary["word"]
    counterpart = first.translate(FLIP)
    answer = timing(base, births, offer, axes, first, earlier, lower)["timelines"]
    require(issued["rank"] == primary["rank"] == 148 and issued["M"] == list(offer)
            and issued["selected_earlier_birth"] == earlier and issued["selected_starting_index"] == lower
            and issued["visible_names"] == list(axes) and [s["word"] for s in issued["signs"]] == [first, counterpart],
            "The issued chronological read changes its selected offer or words")
    checked = Counter()
    checksum = {}
    for current in issued["signs"]:
        w = current["word"]
        checksum[w] = {}
        for observed, independent, birth_cut, base_cut in (("intact", "actual", None, None), ("omit_M", "omit_M", 27, None),
                ("omit_earlier", "omit_25", earlier, None), ("omit_starting", "omit_starting", None, lower)):
            known = tuple(k for i, k in enumerate(base) if i != base_cut)
            source = current["arms"][observed]
            target = answer[independent]["signed_timing"][w]
            full_old_diff = []
            m_available_full_old_diff = []
            for given, local in zip(source["rows"], target["literal_prefix_rows"], strict=True):
                age = local["birth_number"]
                if age and age != birth_cut:
                    known += ((births + (offer,))[age - 1],)
                h = tuple(x for x in HIDDEN if x not in local["unheld_hidden"])
                complete_visible = local["visible_word_state_hex"] is not None
                choices_27 = local["single_hidden_words"]["27"]
                exact = ([""] if complete_visible else []) if not h else list(choices_27) if len(h) == 1 else list(local["joint_hidden_words"])
                room = None if choices_27 is None else bool(set(choices_27) & set(target["M_compatible_holder_values"]))
                require(given["birth"] == age and given["law"] == (list(local["write"]) if local["write"] else None)
                        and given["known_names"] == names(known) and given["present_hidden_names"] == list(h)
                        and given["absent_hidden_names"] == local["unheld_hidden"] and given["outer_word_available"] == complete_visible
                        and given["hidden_words"] == exact == list(given["hidden_word_witnesses"])
                        and given["values_of_27"] == (list(choices_27) if choices_27 is not None else None)
                        and given["has_would_be_M_admitting_sign"] == room,
                        "A timing row invents a name before it is held or changes exact signed availability")
                for val, certificate in given["hidden_word_witnesses"].items():
                    clock_model(certificate, known, axes, w, h, val)
                    checked["signed_complete_timing_witnesses"] += 1
                if base_cut is not None:
                    if exclusions_from_omitted_lower(known, axes, w, given["complete_state_excluded_by_starting_law"], base[lower], None):
                        full_old_diff.append(age)
                    checked["starting_cut_complete_state_checks"] += 1
                    if 27 in h:
                        if exclusions_from_omitted_lower(known, axes, w, given["M_admitting_complete_state_excluded_by_starting_law"],
                                                         base[lower], target["M_compatible_holder_values"][0]):
                            m_available_full_old_diff.append(age)
                        checked["starting_cut_compatible_complete_state_checks"] += 1
                checked["signed_chronology_rows"] += 1
            summary = source["summary"]
            compatible = target["M_compatible_27_timing"]
            visible = target["visible_timing"]
            require(summary["first_27_present"] == compatible["first_readable_birth"]
                    and summary["first_loss_of_previously_available_M_sign"] == compatible["first_absent_birth"]
                    and summary["first_outer_word_unavailable"] == visible["first_absent_birth"]
                    and summary["first_complete_state_excluded_by_removed_start"] == min(full_old_diff, default=None)
                    and summary["first_M_sign_state_excluded_by_removed_start"] == min(m_available_full_old_diff, default=None),
                    "The issued summary changes the first measured options or visible-word losses")
            checksum[w][observed] = {"first_hidden_27": compatible["first_readable_birth"],
                                     "first_hidden_30": target["any_M_compatible_hidden_pair_timing"]["first_readable_birth"],
                                     "loss_of_M_compatible_sign": compatible["first_absent_birth"],
                                     "loss_of_visible_word": visible["first_absent_birth"],
                                     "first_complete_state_difference": min(full_old_diff, default=None),
                                     "first_M_compatible_complete_state_difference": min(m_available_full_old_diff, default=None)}
    source = lower_provenance(base, lower, {})
    where = issued["donor_provenance"]["selected_starting_knot"]
    require(where == {"knot": list(base[lower]), "starting_index": lower,
                      "before_thinning_position": source["position_in_successfully_assembled_unthinned_order_one_based"],
                      "position_within_successful_unit": source["position_in_successful_unit_one_based"],
                      "successful_unit_attempt": source["unit_successful_attempt_one_based"], "unit": source["donor_unit_zero_based"]},
            "The donor clock is not the exact successful unthinned order")
    return {"source_seal": CLOCK_SEAL, "source_sha256": CLOCK_SHA, "counts": dict(checked),
            "first_appearances_and_absences": checksum, "donor_provenance": source}


if __name__ == "__main__":
    receipt = scan()
    (HERE/"clock_replay.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt["counts"], indent=2))
