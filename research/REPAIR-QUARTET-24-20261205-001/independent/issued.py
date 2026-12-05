"""Reconcile each sealed case's declarations and witnesses with the exact replay."""

import gzip
from hashlib import sha256
import json

from fidelity import LOST, PHASES, Q4, SHARED
from finite import admitted, held, need, table, word
from replay import ACTUAL, FAMILY, HERE, MENU, archive, git_bytes, private_stages


SEAL = "345c401869b52b813092d44f15e55d219164fef7"
RESULT_SHA = "64ff7f04ac4a5e4098a9602d1e9b800d6e51461fce6e3e73486f0f5f64ce07eb"
LABELS = {"A": "actual", "B": "omit_23", "L": "omit_lower", "private_intact_off": "private_off",
          "private_intact_on": "private_on", "private_lower_off": "private_lower_off", "private_lower_on": "private_lower_on"}
def load(ref, digests):
    path = ref.get("path", ref.get("file"))
    data = git_bytes(SEAL, path)
    digest = sha256(data).hexdigest()
    need(ref["sha256"] == digest, f"Sealed artifact digest changed at {path}")
    digests[path] = digest
    return json.loads(gzip.decompress(data) if path.endswith(".gz") else data)


def witness(parts, stage, source, axes=None, expected=None):
    raw, private, ref = (int(parts[key], 16) for key in ("actual_state_hex", "private_state_hex", "reference_state_hex"))
    need(0 <= raw < (1 << 31) and 0 <= ref < (1 << 31) and 0 <= private < (1 << 60) and private & ((1 << 31) - 1) == 0,
         "An issued model aliases the raw or observer names")
    combined = raw | private
    need(all(admitted(combined, knot) for knot in stage) and all(admitted(ref, knot) for knot in source)
         and word(raw, SHARED) == word(ref, SHARED), "An issued witness fails its exact roster or shares different values")
    if axes is not None:
        need(word(combined, axes) == expected, "An issued complete witness has the wrong measured values")
    return raw


def funding(given, independent, raw):
    layout = given["layout"]
    need((layout["holder"], layout["extra_shared"], layout["q"], layout["h"])
         == (independent["old_holder"], independent["extra"], independent["q"], independent["helper"])
         and layout["shared"] == independent["shared"] and layout["renaming"] == independent["rename"]
         and layout["copied"] == independent["copy"] and layout["paid"] == independent["paid"]
         and layout["winner"] == list(ACTUAL), "A sealed funding trace changed the exact private or real layout")
    if independent["status"] == "structural_failure":
        failure = given["first_failure"]
        need(not given["passes"] and failure["kind"] == "literal_copy_of_original_starting_knot"
             and [x["starting_index"] for x in failure["rows"]] == [x["real_starting_index"] for x in independent["collisions"]]
             and failure["omitted_starting_indices_reintroduced_in_cut13"] == [13],
             "The issued refused source differs from the reconstructed copied starting knot")
        return 0
    need(given["passes"] and given["structural"]["passes"], "The sealed funding decision differs from exact whole-stage gates")
    total = 0
    for context, sealed_context in given["contexts"].items():
        ours = "intact" if context == "intact" else "lower"
        need(layout["raw"][context] == [list(k) for k in raw[ours]], "A private history retained a different cut")
        stages = independent["gross_gate_replay"][ours]
        supplied = sum(r["step"] in ("raw", "copied") and r["gate"]["passes"] for r in stages)
        need(supplied == sealed_context["checked_supplied"]["prefixes_certified"] == 54
             and sealed_context["checked_supplied"]["passes"], "The private copy did not cover exactly the recorded supplied prefixes")
        direct = [r for r in stages if r.get("funding")]
        need(len(direct) == len(sealed_context["paid"]) == 5, "Incorrect count of paid/private and reused real branches")
        for r in direct:
            debit = r["funding"]
            choices = [row for row in sealed_context["paid"] if row["funding"]["law"] == debit["knot"]]
            if debit["knot"] == list(ACTUAL):
                choices = [row for row in choices if row["step"].endswith(r["step"].split("_")[1])]
            need(len(choices) == 1, f"Missing a distinct sealed payment for {r['step']}")
            paid = choices[0]
            note = paid["funding"]
            need(note["specified_pair"] == debit["paying_pair"] and note["introduced"] == debit["new_names"]
                 and [x["law"] for x in note["donors"]] == debit["payers"] and note["funded"] == debit["passes"]
                 and paid["gate"]["passes"] == r["gate"]["passes"], "A native payment or exact post-payment gate changed")
        total += len(stages)
    return total


def reading(given, summary, independent, source, real, private):
    fidelity = independent["complete_state"]
    axis = tuple(fidelity["axes_of_full_state_tests"])
    source_profile = fidelity["isolated_source_models_by_shared_word_and_holder"]
    shared = independent["shared"]
    need(given["holder"] == independent["old_holder"] and given["extra_shared"] == independent["extra"]
         and given["q"] == independent["q"] and given["h"] == independent["helper"]
         and tuple(given["interface"]) == axis and tuple(given["order"]) == Q4, "The sealed reading changed its observed or shared names")
    reference_map = {int(name): mapped for name, mapped in given["reference_mapping"].items()}
    offset = independent["helper"] + 1
    need(reference_map == {v: v if v in SHARED else offset + v for v in range(31)},
         "The issued observer aliases an extra shared identity")
    need(len(given["reference_domain_witnesses"]) == 8, "The issued independent reference omits a shared input")
    for bits, value in given["reference_domain_witnesses"].items():
        model = int(value, 16)
        need(word(model, SHARED) == bits and all(admitted(model, k) for k in source), "A reference extension fails its exact source")

    verdict = independent["projection"]["first_difference"]
    first = verdict["word"] if verdict else None
    primary_word = given["first_difference"]["word"] if given["first_difference"] else None
    need(first == primary_word == summary["first_differing_word"] and given["projected_exact"] == (first is None),
         "The first differing quartet word disagrees")

    checked_models = 0
    stage_lookup = {phase: real[phase] | private[phase] for phase in PHASES}
    for phase in PHASES:
        for our_label, rows in independent["projection"]["states"][phase].items():
            case = given["tables"][phase][LABELS[our_label]]
            need(case["available"] == sorted(rows), "The issued quartet table disagrees with the independent exact result")
            for bits in case["available"]:
                witness(case["states"][bits], stage_lookup[phase][our_label], source, Q4, bits)
                checked_models += 1

    for pattern, signed in fidelity["signed_original_calibration"]["by_shared_original_word"].items():
        primary = given["signed_calibration"]["patterns"][pattern]
        need(primary["matches"] == signed["matches"] and [str(primary["reference_holder"])] == signed["reference_signs"],
             "A historical signed calibration changes value")
        for phase in PHASES:
            row = signed["tables"][phase]
            for label, words in row["projected"].items():
                primary_row = primary["tables"][phase][LABELS[label]]
                need(primary_row["available"] == words and primary_row.get("private_holder_possible") == row["private_holder_signs"].get(label),
                     "A historical signed projection changes its exact table or copied-holder sign")

    def possible(raw, on):
        identity = word(raw, shared)
        a, b = word(raw, (5, 24))
        return any(identity + bit in source_profile and (not on or a != b or bit != a) for bit in ("0", "1"))

    profile_rows = 0

    def interface(panel, actual_stage, control_stage, on, coverage, expected, restored=None, retained_word=False):
        nonlocal checked_models, profile_rows
        seen = {}
        for row in panel["queried_complete_states"]:
            sig = row["interface_word"]
            raw = witness(row["raw_state"], actual_stage, source, axis, sig)
            if restored is not None:
                need(word(raw, Q4) == restored, "A restored raw witness supplies a different quartet word")
            if retained_word:
                need(word(raw, Q4) not in LOST, "A purported collateral witness has a previously absent quartet word")
            extends = possible(raw, on)
            need(sig not in seen and extends == row["extends"] and row["passes"] == (extends == expected)
                 and extends == (row["private_extension"] is not None), "A supplied complete-state decision conflicts at its exact interface")
            if extends:
                extension = row["private_extension"]
                need(all(extension[p] == row["raw_state"][p] for p in ("actual_state_hex", "reference_state_hex")),
                     "A supplied positive extension changes the complete actual or observer state")
                witness(extension, control_stage, source, axis, sig)
                checked_models += 1
            seen[sig] = extends
        need(sorted(seen) == sorted(panel["reachable_words"]) and len(seen) == coverage
             and panel["passes"] == all(r == expected for r in seen.values()),
             "A sealed full-state panel omits an interface word or misstates the universal decision")
        checked_models += len(seen)
        profile_rows += len(seen)
        return seen

    extends_all = True
    for phase, contexts in fidelity["extension_of_every_affected_actual_state_by_interface"].items():
        for context, switches in contexts.items():
            for switch, arm in switches.items():
                ctl = f"private_{context}_{switch}"
                panel = given["full_state"][phase][LABELS[ctl]]
                need(panel["matched_raw_arm"] == LABELS[arm["real_roster"]], "An issued raw comparison uses the wrong omission")
                seen = interface(panel, real[phase][arm["real_roster"]], private[phase][ctl], switch == "on",
                                 arm["realizable_interface_words"], True)
                denied = sum(not x for x in seen.values())
                need(denied == arm["rejected_interface_words"], "An issued full-state panel does not conserve unknown private completions")
                extends_all &= not denied

    restoration_pass = True
    for restored in fidelity["restored_states"]:
        context, missing = restored["context"], restored["quartet"]
        primary = given["restorations"]["intact" if context == "intact" else "cut13"][missing]
        for on, key in ((False, "off_preserves_each_restored_state"), (True, "on_excludes_each_restored_state")):
            ctl = f"private_{context}_{'on' if on else 'off'}"
            known = restored["raw_restored_interface_profiles"]
            seen = interface(primary[key], real["after_24"][restored["source_omission"]], private["after_24"][ctl],
                             on, len(known), not on, restored=missing)
            need(seen == {w: row[f"complete_{'on' if on else 'off'}_hex"] is not None for w, row in known.items()},
                 "A complete restoration or its fixed-state rejection differs")
        need(primary["passes"] == restored["matched_all"], "A sealed two-word restoration status does not agree")
        restoration_pass &= restored["matched_all"]
    need(extends_all == given["full_state_preserves"] == summary["full_state_preserves"]
         and restoration_pass == given["restorations_pass"] == summary["restorations_pass"],
         "The issued all-assignment fidelity verdict disagrees")

    restrictions = [held(Q4, w) for w in LOST]
    for context, key, actual in (("intact", "intact", "B"), ("lower", "cut13", "L")):
        raw = real["after_24"][actual]
        panel = given["allowed_cut_states_diagnostic"][key]
        known = table(raw, axis, blocked=restrictions)
        ctl = private["after_24"][f"private_{context}_on"]
        seen = interface(panel, raw, ctl, True, len(known), True, retained_word=True)
        need(set(seen) == set(known) and all(seen.values()) == summary["cut_allowed_states_all_preserved"][key],
             "The issued collateral-loss certificate omits an allowed-word raw state")
    return {"issued_models_verified": checked_models, "issued_full_state_interface_rows_verified": profile_rows}


def reconcile():
    receipt = json.loads((HERE / "receipt.json").read_text())
    digests = {}
    result = load({"path": f"artifacts/{FAMILY}/result.json", "sha256": RESULT_SHA}, digests)
    source, _, raw, real, _, _ = archive()
    need(result["actual_terminal_birth"] == 24 and result["two_independent_stops"], "The issued suite changes the fixed endpoint or ties the stops")
    extra = result["single_extra_shared"]
    need(extra["menu"] == list(MENU) and len(receipt["extra_name_screen"]) == extra["tested"] == 25
         and extra["untested"] == [] and extra["first_qualified_share"] is None, "The independent extra-name replay covers a different prefix")
    pairs = [(result["holder_swap"], receipt["holder_swap"]), *zip(result["single_extra_results"], receipt["extra_name_screen"], strict=True)]
    verified = []
    for summary, independent in pairs:
        first_arm = independent["old_holder"] == 14
        need(summary["rank"] == (1 if first_arm else independent["rank"]) and summary["extra_shared"] == independent["extra"],
             "A primary rank differs from the sorted independent replay")
        gates = funding(load(summary["funding_receipt"], digests), independent, raw)
        kept = independent["status"] == "success"
        status = {"success": "registered_switch", "quartet_failure": "quartet_mismatch", "structural_failure": "structural_failure"}
        need(summary["qualified"] == kept and summary["verdict"] == status[independent["status"]]
             and summary["gate_passed"] == bool(gates), "The primary and independent scientific decisions differ")
        row = {"rank": summary["rank"], "extra_shared": summary["extra_shared"], "verified_gate_stages": gates,
               "independent_verdict": status[independent["status"]]}
        if gates:
            private = private_stages(raw, tuple(tuple(k) for k in independent["copy"]), tuple(tuple(k) for k in independent["paid"]))
            row.update(reading(load(summary["reading_receipt"], digests), summary, independent, source, real, private))
        verified.append(row)
    need(sum(bool(row["verified_gate_stages"]) for row in verified[1:]) == extra["gate_passes"] == 24
         and sum(row["independent_verdict"] == "registered_switch" for row in verified[1:]) == extra["quartet_matches"] == 0,
         "The sealed and independent extra-name tallies differ")
    summary = {"sealed_production_revision": SEAL, "binding_sha256": digests, "per_case": verified,
               "registered_whole_gate_stages_verified": sum(row["verified_gate_stages"] for row in verified),
               "issued_models_verified": sum(row.get("issued_models_verified", 0) for row in verified),
               "issued_full_state_interface_rows_verified": sum(row.get("issued_full_state_interface_rows_verified", 0) for row in verified)}
    (HERE / "sealed_reconciliation.json").write_text(json.dumps(summary, indent=2) + "\n")
    return summary


if __name__ == "__main__":
    print(json.dumps({k: v for k, v in reconcile().items() if k not in ("binding_sha256", "per_case")}, indent=2))
