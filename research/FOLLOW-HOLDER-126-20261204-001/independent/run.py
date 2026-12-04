"""Read only the sealed continuation and independently replay its finite claims."""

import argparse
from collections import Counter
import gzip
from hashlib import sha256
from itertools import product
import json
import subprocess

from referee import (CONTINUATION_SEED, FIRST_USE_SHA, HERE, HOLDER, HORIZON, INPUTS, INTRODUCTION,
                     ROOT, SELECTED_SHA, accepted_prefixes, age_domains, anchor, atomic_record, boundary,
                     exact, first_sign_losses, initial_domain, projected_holder, read_hashed_gzip, replay_offers,
                     require, signed_twins, solo_flip, verify_timing, withdrawn_interface)


SCOPE = HERE.parent.name
FAMILY = SCOPE + "-E001_next_reading"
ARTIFACT = ROOT / "artifacts" / SCOPE / FAMILY
HISTORY = ARTIFACT / "growth/history.json"
HISTORY_SHA = "ca9c0afe2b35a5863daa1f0e220ac8347dcfe18c4c1316b323d3573dcd4e49f5"
DESIGN_REVISION = "51ab24323ea8681c5201608b7c25f102fbbbd4eb"
SEAL_REVISION = "a120f685bef626a8b3ae4564256df448c35e37ca"


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=True).stdout


def sealed_blob(path):
    blob = git("show", f"{SEAL_REVISION}:{path.relative_to(ROOT)}")
    require(path.read_bytes() == blob, f"The working copy differs from the sealed record: {path}")
    return blob


def source():
    git("merge-base", "--is-ancestor", DESIGN_REVISION, SEAL_REVISION)
    blob = sealed_blob(HISTORY)
    require(sha256(blob).hexdigest() == HISTORY_SHA, "The primary record failed its supplied seal")
    record = json.loads(blob)
    for name, digest in record["source_hashes"].items():
        path = ROOT / name
        require(sha256(sealed_blob(path)).hexdigest() == digest, f"A source hash differs from the declared protocol: {name}")
    for name in (record["raw_offers"], record["prefix_evidence"]):
        sealed_blob(ROOT / name)
    preregistered = (ROOT / "research" / SCOPE / "preregistration.md").relative_to(ROOT)
    contract = (ROOT / "experiments" / SCOPE / FAMILY / "contract.json").relative_to(ROOT)
    for path in (preregistered, contract):
        require(git("show", f"{DESIGN_REVISION}:{path}") == git("show", f"{SEAL_REVISION}:{path}"),
                "A frozen contract or preregistration changed by the result seal")
    base, fixed, previous = anchor()
    full = exact.raw_knots(record["births"])
    require(exact.raw_knots(record["base"]) == base and full[:INTRODUCTION] == fixed,
            "The recorded continuation does not inherit the fixed original prefix and birth 275")
    require((record["holder"], record["holder_birth"], record["terminal_birth"], record["seed"], record["continuation_seed"],
             record["selection_sha256"], record["sealed_birth275_sha256"], tuple(record["fixed_originals"]), record["cadence"],
             record["weighting"], record["old_third_probability"]) ==
            (HOLDER, INTRODUCTION, len(full), CONTINUATION_SEED, CONTINUATION_SEED, SELECTED_SHA, FIRST_USE_SHA,
             INPUTS, 1, "held pair", 0.9), "The record differs from the fixed seed, anchor, weighting, target or cadence")
    expected_window = {"inherited_original_prefix": [1, INTRODUCTION - 1], "same_stream_replayed_at": INTRODUCTION,
                       "registered_additional_window": [INTRODUCTION + 1, INTRODUCTION + HORIZON],
                       "observed_additional_window": [INTRODUCTION + 1, len(full)], "additional_accepted_births": len(full) - INTRODUCTION,
                       "open_from": INTRODUCTION, "open_through": record["determined_at"] - 1 if record["determined_at"] else len(full)}
    require(record["windows"] == expected_window, "The window or reported clock differs from the frozen 600 further births")
    require((exact.stamp(base), exact.stamp(full), exact.stamp(base + full), exact.stamp(full[INTRODUCTION - 1:]))
            == tuple(record[k] for k in ("base_sha256", "births_sha256", "stage_sha256", "stream_births_sha256")),
            "At least one ordered raw roster does not match its digest")
    return record, base, fixed, full, previous


def declared_certificates(record, base, full):
    expected = read_hashed_gzip(ROOT / record["prefix_evidence"], record["prefix_evidence_sha256"])
    target = record["determined_at"]
    require([row[0] for row in expected["stages"]] == list(range(INTRODUCTION, len(full) + 1)),
            "Enumerated prefix witnesses omit or duplicate an accepted birth")
    by_stage = {}
    for index, width, pair in expected["stages"]:
        stage = base + full[:index]
        require(width == max(exact.names(stage)) + 1 and (pair is None) == (target is not None and index >= target),
                "An accepted prefix is assigned the wrong witness status or raw-name width")
        if pair is not None:
            signed_twins(pair, stage, HOLDER)
            left, right = (int(s, 16) for s in pair)
            require(not left & (1 << HOLDER) and right & (1 << HOLDER), "A saved opposite pair reverses the registered signs")
            by_stage[index] = pair
    for position, certificate in record["decisive_stages"].items():
        i = int(position)
        stage = base + full[:i]
        require(certificate["stage_sha256"] == exact.stamp(stage) and certificate["knots"] == len(stage)
                and certificate["names"] == max(exact.names(stage)) + 1, "A decisive-stage receipt points to a different roster")
        if certificate["opposition"]:
            require(by_stage[i] == certificate["states_hex"], "The decisive receipt differs from the checked prefix witness")
            continue
        a, b = (int(state, 16) for state in certificate["complementary_states_hex"])
        width = certificate["names"]
        require(a ^ b == (1 << width) - 1 and min(a, b) >= 0 and max(a, b).bit_length() <= width
                and exact.valid(a, stage) and exact.valid(b, stage), "The purportedly nonconstant stage has an invalid global witness")
    return {"prefix_pairs_checked": len(by_stage), "decisive_stages_checked": sorted(map(int, record["decisive_stages"]))}


def checked_incidences(full, record):
    event = record["determined_at"]
    incidences = []
    for i, law in enumerate(full, 1):
        if HOLDER not in law:
            continue
        before, after = event is not None and i > event, event is not None and i >= event
        if i == INTRODUCTION:
            role = "introduced"
        elif before:
            role = "first incidence strictly after determination"
        elif after:
            role = "incidence at first determining birth"
        else:
            role = "incidence while undetermined"
        incidences.append({"birth": i, "knot": list(law), "role": role, "determined_before": before, "determined_after": after})
    require(incidences == record["incidences"], "At least one real occurrence is missing or misclassified")
    return incidences


def core(record, base, fixed, full):
    start = base + fixed
    end = base + full
    suffix = full[INTRODUCTION:]
    event = boundary(base, fixed, suffix)
    verify_timing(event, len(suffix), record["determined_at"], record["use"])
    for name in ("determining_knot", "using_knot"):
        knot = event.get(name)
        require((list(knot) if knot is not None else None) == record[name], "A decisive selected knot differs")
    receipts = declared_certificates(record, base, full)
    incidences = checked_incidences(full, record)
    projected = projected_holder(end, HOLDER)
    domain = age_domains(base, fixed, suffix, event)
    solo = solo_flip(end, projected)
    interface = withdrawn_interface(end, projected, solo, start[:-1])
    loss = first_sign_losses(start, suffix, initial_domain(base, fixed), projected)
    prefixes = accepted_prefixes(start, suffix)
    return {"design_commit": DESIGN_REVISION, "growth_seal_commit": SEAL_REVISION, "growth_sha256": HISTORY_SHA,
            "original_prefix_and_275_verified": True, "rechecked_source_hashes": len(record["source_hashes"]),
            "events": event, "prefix_opposition_receipts": receipts, "actual_incidences": incidences,
            "gates": prefixes, "domain": domain, "sole_126_changes": solo, "withdrawn_interface": interface, "sign_losses": loss}


def raw_stream(record, base, fixed, full, skip_rejections):
    trace = read_hashed_gzip(ROOT / record["raw_offers"], record["raw_offers_file_sha256"])
    require(trace["nonrepeat_sha256"] == record["nonrepeat_offers_sha256"], "The raw-trace row digest differs from the issued history")
    require(trace["raw_offers"][0][4:6] == [[11, 19, 74], "rejected"]
            and trace["raw_offers"][1][4:6] == [[3, 27, 126], "accepted"], "The raw stream restarts rather than passing the sealed draw pair")
    outcome = replay_offers(base + fixed[:-1], full[INTRODUCTION - 1:], record["registered_counts"], trace, not skip_rejections)
    return {"growth_seal_commit": SEAL_REVISION, "growth_sha256": HISTORY_SHA, "seed_order_and_trace": outcome}


def published_tables(record, base, full):
    issued = ARTIFACT / "inputs"
    summary = json.loads((issued / "summary.json").read_bytes())
    shared = json.loads((issued / "shared_name.json").read_bytes())
    controls = json.loads((ARTIFACT / "controls/eligibility.json").read_bytes())
    independent = json.loads((HERE / "core.json").read_bytes())
    require(all(sha == HISTORY_SHA for sha in (summary["growth_sha256"], shared["history_sha256"], controls["source_sha256"],
                                                independent["growth_sha256"])), "An issued comparison comes from a different history")
    require((summary["starting_birth"], summary["determining_birth"], summary["first_later_use"], summary["endpoint"],
             summary["holder"], tuple(summary["original_names"])) ==
            (INTRODUCTION, record["determined_at"], record["use"], len(full), HOLDER, INPUTS), "A cohort clock or target differs")
    loss_by_sign = {(word, sign): birth for word, sign, birth in independent["sign_losses"]["lost_sign_rows"]}
    solo_at_end = set(independent["sole_126_changes"]["original_words_with_solo_flip"])
    independent_ledger = [[word, mask, *(loss_by_sign.get((word, bit)) if mask & (1 << bit) else INTRODUCTION for bit in (0, 1)),
                           word in solo_at_end if endpoint == 3 else None]
                          for word, mask, endpoint, *_ in independent["domain"]["rows"]]
    raw = gzip.decompress((issued / "all_inputs.json.gz").read_bytes())
    require(sha256(raw).hexdigest() == summary["rows_uncompressed_sha256"] and json.loads(raw) == independent_ledger,
            "The independently calculated first-loss age differs for at least one released sign or input")
    open_rows = [row for row in independent_ledger if row[1] == 3]
    printed = [line.split() for line in (issued / "original_326.txt").read_text().splitlines() if line.startswith("0x")]
    labels = {0: "absent", 1: "0", 2: "1", 3: "both"}

    def outstanding(loss0, loss1, time):
        return sum(1 << sign for sign, loss in enumerate((loss0, loss1)) if loss is None or loss > time)

    expected = [[f"0x{word:07x}", str(loss0) if loss0 is not None else "-", str(loss1) if loss1 is not None else "-",
                 "unobserved", labels[outstanding(loss0, loss1, len(full))], "-" if solo is None else ("yes" if solo else "no")]
                for word, _, loss0, loss1, solo in open_rows]
    require(printed == expected, "The printed 326 original words fail their individual ages or endpoint outcomes")
    new_resolution, simultaneous, later_loss, by_birth = Counter(), Counter(), Counter(), Counter()
    for word, _, first0, first1, _ in open_rows:
        for bit, when in enumerate((first0, first1)):
            if when is not None:
                by_birth[when, bit] += 1
        if first0 is None and first1 is None:
            continue
        if first0 == first1:
            simultaneous[first0] += 1
        else:
            first = min(t for t in (first0, first1) if t is not None)
            new_resolution[first] += 1
            if first0 is not None and first1 is not None:
                later_loss[max(first0, first1)] += 1
    require(summary["open_cohort_sign_losses_by_birth"] == [[t, sign, n] for (t, sign), n in sorted(by_birth.items())]
            and summary["lost_without_a_single_valued_prefix"] == sum(simultaneous.values())
            and summary["resolved_at_an_earlier_prefix_then_lost"] == sum(later_loss.values()), "The cohort loss chronology differs")
    require([shared[k] for k in ("first_resolution_of_an_initially_ambiguous_input", "both_values_lost_at_the_same_birth",
                                 "an_already_resolved_input_later_lost")] == [{str(t): n for t, n in c.items()}
                                                                               for c in (new_resolution, simultaneous, later_loss)],
            "The shared-name chronology differs from exact sign ages")

    def count_at(time):
        counts = Counter((mask == 3, outstanding(a, b, time)) for _, mask, a, b, _ in independent_ledger)
        return {key: {label: counts[open_group, bit] for bit, label in labels.items()}
                for open_group, key in ((True, "initially_open"), (False, "initially_single"))}

    for age, given in summary["milestones"].items():
        require(count_at(int(age)) == given, "An issued milestone does not follow from the checked individual ages")
    truth = {f"{a}{b}{c}": [x for x in (0, 1) if len({a, b, x}) == 2 and len({b, c, x}) == 2]
             for a, b, c in product((0, 1), repeat=3)}
    require(shared["input_order"] == [3, 27, 28] and shared["allowed_126"] == truth, "The local NAE truth table differs")
    for issue in shared["equivalent_original_domains"]:
        time = issue["step"]
        stage = base + full[:time]
        actual = projected_holder(stage, HOLDER)
        reduced = withdrawn_interface(stage, actual, solo_flip(stage, actual), base + full[:INTRODUCTION - 1])
        incident = [list(law) for law in stage if HOLDER in law]
        require((incident, len(stage) - len(incident), len(actual), len(independent_ledger), count_at(time)["initially_open"])
                == tuple(issue[key] for key in ("incident_knots", "other_laws", "feasible_original_words_with_or_without_the_incident_knots",
                                                "all_checked_words", "initially_open"))
                and reduced["feasible_original_inputs"] == len(actual), "An issued withheld-interface milestone differs")
    stage = base + full
    for example in shared["terminal_equal_then_flip_examples"]:
        before, after = (int(example[key], 16) for key in ("before", "after_changing_only_126"))
        require(signed_twins((before, after), stage, HOLDER) == 1 << HOLDER and (before & ((1 << len(INPUTS)) - 1)) == int(example["original"], 16)
                and [((before >> x) & 1) for x in (27, HOLDER)] == example["from_27_and_126"] and (before >> 27 & 1) == (before >> HOLDER & 1),
                "A supplied terminal witness does not have 27=126 before a solo flip")
    terminal = controls["terminal_proof"]
    require(signed_twins(terminal["states_hex"], stage, HOLDER) == 1 << HOLDER
            and terminal["only_differing_name"] == HOLDER and terminal["all_laws_checked_per_state"] == len(stage)
            and terminal["certified_undetermined_prefixes_inclusive"] == [INTRODUCTION, len(full)]
            and (int(terminal["states_hex"][0], 16) & ((1 << len(INPUTS)) - 1)) == int(terminal["same_original_word_hex"], 16),
            "The eligibility receipt's terminal single-source flip is invalid")
    require(controls["first_determination"] is None and controls["first_later_use_of_a_determined_holder"] is None
            and all(v is None for item in controls["orders"].values() for v in item.values())
            and all(v is None for v in controls["removal_of_birth275"].values())
            and controls["status_of_both_support_orders_and_birth275_lineage_check"] == "untested",
            "A comparison was reported for an ineligible later use")
    return {"growth_sha256": HISTORY_SHA, "complete_original_ledger_rows_verified": len(independent_ledger),
            "originally_open_printed_rows_verified": len(printed), "direct_first_loss_queries_verified": len(loss_by_sign),
            "milestones_verified": list(map(int, summary["milestones"])), "first_resolutions_including_later_lost": dict(new_resolution),
            "subsequent_extinctions_of_resolved_words": dict(later_loss), "simultaneous_extinctions_without_resolution": dict(simultaneous),
            "withdrawn_interface_milestones_verified": [issue["step"] for issue in shared["equivalent_original_domains"]],
            "terminal_equal_then_solo_witnesses_verified": len(shared["terminal_equal_then_flip_examples"]),
            "terminal_eligibility_certificate_verified": True, "later_use_interventions": "untested"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("core", "offers", "tables"))
    parser.add_argument("--skip-rejection-gates", action="store_true", help="Check the trace only, without recomputing rejection witnesses")
    args = parser.parse_args()
    record, base, fixed, full, _ = source()
    if args.phase == "core":
        result = core(record, base, fixed, full)
    elif args.phase == "offers":
        result = raw_stream(record, base, fixed, full, args.skip_rejection_gates)
    else:
        result = published_tables(record, base, full)
    path = HERE / (args.phase + ("_trace_only" if args.skip_rejection_gates else "") + ".json")
    atomic_record(path, result)
    print(path)


if __name__ == "__main__":
    main()
