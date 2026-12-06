"""Replay W's exact newest-pair RNG and the six prospective source payments."""

from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import json
from random import Random
from subprocess import check_output
import sys
from time import perf_counter

from signed_w import EPIC, HERE, ROOT, Receiver, established, names
from grown_census import pins
from grown_controls import originals
from grown_inputs import Q, N_SEAL, ancestry, at, digest, n_tape, q_tape, remember, require

sys.path.insert(0, str(ROOT / "research" / f"{EPIC}Q" / "independent"))
from physical_q import pick, table, tape_trace


DESIGN = "21c7a9b668b1e25a30b6f9dea99c071377864123"
Q_SEAL = "2d11030c737fedd7bcc529e6d5dadfc38cc32cd3"
S_SEAL = "0ffb4e1542649fb1e5b7ed45c21e4c9b65edf959"
FAMILY = f"{EPIC}W/{EPIC}W-E001_prospective_source"
ARM, GROUP, MARK, START, CAP, FIRST_RAW = "newest_pair", 3, 41, 51, 88, 109
SOURCE, WORDS, HOLDER, LOWER = (27, 29, 31, 32), ("0001", "1110"), 32, 8


def check_design():
    ancestry(Q_SEAL, S_SEAL, DESIGN)
    contract, reference = at(DESIGN, f"experiments/{FAMILY}/contract.json")
    require(contract["status"] == "Frozen" and contract["ticket"] == f"{EPIC}W", "The replay lost its exact W registration")
    for path, sha in contract["input_sha256"].items():
        revision = DESIGN if path == contract["preregistration"] else contract["input_revision"]
        raw = check_output(["git", "show", f"{revision}:{path}"], cwd=ROOT)
        require(sha == sha256(raw).hexdigest(), "One W preregistered source or design digest differs")
    return reference


def canonical_bank(checkpoint):
    """Restore the declared native digest order when a writer serialized sorted keys."""
    b = checkpoint["gate_bank"]
    outer = ("bit_generator", "last_repaired_stage_length", "witness_array_shape", "witness_array_dtype", "witness_array_sha256")
    ordered = {k: b[k] for k in outer}
    rng = b["bit_generator"]
    rgen = {k: rng[k] for k in ("bit_generator", "state", "has_uint32", "uinteger")}
    rgen["state"] = {k: rng["state"][k] for k in ("state", "inc")}
    ordered["bit_generator"] = rgen
    require(digest(ordered) == checkpoint["gate_bank_sha256"] and digest(checkpoint["rng_state"]) == checkpoint["rng_state_sha256"],
            "The sealed proposal or gate-bank metadata records a different native digest")
    return checkpoint | {"gate_bank": ordered}


def base_and_prefix():
    base, events, unused_origin, earlier_stop, refs = q_tape(Q_SEAL, GROUP, ARM, need_receiving=False)
    previous, ref = at(Q_SEAL, refs["tape"]["path"])
    require(len(events) == START and len(previous["raw"]) == FIRST_RAW - 1 and previous["phase"] == "use"
            and previous["checkpoint"]["at_birth"] == START and previous["checkpoint"]["at_raw_draw"] == FIRST_RAW - 1,
            "The W physical fork changes Q's actual b51/raw108 stopped history")
    native = tuple(map(tuple, base))
    original_replay = tape_trace(native, previous | {"checkpoint": canonical_bank(previous["checkpoint"])}, ARM)
    require(original_replay["latest_upper"] == 37 and original_replay["accepted"] == START, "The archived mixture cursor has a different latest real name")
    source = established(base, events, MARK, SOURCE, WORDS, HOLDER, LOWER)
    reader = Receiver(source)
    for e in events[MARK:]:
        reader.advance(e)
    require(reader.age == START and reader.first_stop is None and reader.born[37] == 48, "The registered b41 ancestry is already closed before W")
    return native, events, previous, reader, original_replay, refs | {"original_use_tape": ref, "original_observer_stop": earlier_stop["stop"]}


def restore_segment(base, previous, tape):
    old, final = (canonical_bank(x["checkpoint"]) for x in (previous, tape))
    boundary_raw, age = old["at_raw_draw"], old["at_birth"]
    old_roster = base + tuple(map(tuple, previous["births"]))
    actual_births = tuple(map(tuple, tape["births"]))
    raw = tape["raw"]
    require(boundary_raw == FIRST_RAW - 1 and age == START and tape["seed"] == previous["seed"]
            and raw[:boundary_raw] == previous["raw"] and tape["births"][:age] == previous["births"]
            and tape["accepted_events"][:age] == previous["accepted_events"] and tape["refusals"][:len(previous["refusals"])] == previous["refusals"],
            "W altered its physical seed or any issued real, accepted or refused prefix event")
    rng = Random(0)
    version, encoded, gauss = old["rng_state"]
    rng.setstate((version, tuple(encoded), gauss))
    boundary = {"birth": age, "raw_draw": boundary_raw, "next_raw_draw": boundary_raw + 1,
                "stage_sha256": digest(old_roster), "proposal_state_sha256": digest(rng.getstate()),
                "gate_bank_sha256": old["gate_bank_sha256"], "latest_upper": 37}
    restored, pool, latest = list(old_roster), table(old_roster), 37
    stats, records = Counter(), []
    for draw, row in enumerate(raw[boundary_raw:], boundary_raw + 1):
        payer, third, mode, incident = pick(rng, ARM, sorted(pool), latest, latest + 1)
        knot = tuple(sorted((*payer, third)))
        reason = row[5]
        require(row[:5] == [draw, age + 1, list(payer), third, list(knot)] and (reason == "repeat") == (third in payer or knot in restored),
                "An actual W offer did not follow the original restored mixture state")
        stats[reason] += 1
        stats[mode] += 1
        records.append({"draw": draw, "next_birth": age + 1, "pair": payer, "third": third, "knot": knot,
                        "raw_disposition": reason, "component": mode, "latest": latest, "incident_pairs": incident, "held_pairs": len(pool)})
        if reason == "accepted":
            age += 1
            restored.append(knot)
            pool = table(restored)
            if third == latest + 1:
                latest = third
    require(len(raw) == final["at_raw_draw"] and old["rng_state_sha256"] == boundary["proposal_state_sha256"]
            and age == final["at_birth"] == tape["terminal_birth"] <= CAP and len(actual_births) == age
            and digest(tuple(restored)) == tape["stage_sha256"] and final["rng_state_sha256"] == digest(rng.getstate()),
            "The reproduced newest-pair endpoint, roster or entropy cursor differs")
    whole = tape_trace(base, tape | {"checkpoint": final}, ARM, previous_checkpoint=old if records else None)
    require(whole["latest_upper"] == latest and whole["raw_draws"] == len(raw), "Restored and seeded gate/offer replays disagree")
    return {"before": boundary, "after": {"birth": age, "raw_draw": len(raw), "stage_sha256": tape["stage_sha256"],
                                           "proposal_state_sha256": final["rng_state_sha256"], "gate_bank_sha256": final["gate_bank_sha256"],
                                           "latest_upper": latest}, "segment_counts": stats, "new_raw": len(records),
            "new_accepted": age - START, "raw_segment_replay": records, "cumulative_replay": whole}


def compare_old_readings(reader):
    cohort = {label: {} for label in reader.layouts}
    for role, (stage, shift) in reader.layouts.items():
        for w in WORDS:
            cohort[role][w] = sorted(originals(stage, pins(names(SOURCE, shift), w)))
    want = {"physical": 0, "omit_41": 14, "fresh_true_41": 0, "fresh_null_41": 14, "omit_D": 2, "omit_J": 17}
    require(all(all(len(x) == want[r] for x in sets.values()) for r, sets in cohort.items())
            and cohort["fresh_null_41"] == cohort["omit_41"], "The independently rebuilt six readouts differ at b51")
    return cohort


def calibration():
    registered = check_design()
    base, events, previous, reader, trace, refs = base_and_prefix()
    current = compare_old_readings(reader)
    unrelated, r = at(Q_SEAL, f"{Q}/streams/group-4/newest_pair/M.json")
    lower, l = at(Q_SEAL, f"{Q}/donors/group-4.json")
    contrast = tape_trace(tuple(map(tuple, lower["base"])), unrelated, ARM)
    require(contrast["accepted"] == 64 and contrast["raw_draws"] == 156, "The unrelated initialized mixture stop differs")
    # A genuinely paid earlier pair exercises the entire signed receiver and both roles.
    old_base, old_events, _, historical_refs = n_tape(7)
    historical = established(old_base, old_events, 54, (28, 29, 32, 35), ("0100", "1011"), 28, 11)
    test = Receiver(historical)
    for e in old_events[54:58]:
        test.advance(e)
    decided = test.first_stop
    require(decided and decided["status"] == "complete_actual_use" and decided["birth"] == 58
            and {v["axes"] for v in decided["qualified_ties"]} == {(28, 29, 32, 45), (28, 32, 35, 45)},
            "The true positive after the earlier archived b54 source fails the registered full payment and signed checks")
    return {"design": registered, "archived_Q_input": refs, "archived_b51_native": trace,
            "paid_Q_steps_already_issued_after_b41": reader.history, "B51_exact_original_cohorts": current,
            "unrelated_archived_newest_pair": {"tape": r, "lower": l, "replay": contrast},
            "historical_N_positive": {"archive": N_SEAL, "references": historical_refs, "decision": decided,
                                      "funded_N_steps": test.history}, "prospective_unopened_draws": 0}


def verify_scientific_stop(observer, physical, new_steps):
    final = observer.first_stop
    require(observer.age == physical["terminal_birth"], "The structural and native observer tapes end at different accepted marks")
    whole = physical["raw"]
    if final:
        require(final["birth"] == observer.age and final["raw_draw"] == len(whole) and new_steps,
                "The continued stream consumed proposals after the first chronological terminal condition")
        return final
    require(observer.age == CAP, "A live signed/payable source visibly stopped before its registered end")
    return {"birth": CAP, "raw_draw": len(whole), "status": "cap", "permanent": None, "qualified_ties": []}


def audit(science, code, physical_name):
    ancestry(DESIGN, code, science)
    registered = check_design()
    base, events, preceding, observer, prior_check, refs = base_and_prefix()
    archived, saved = at(science, f"artifacts/{FAMILY}/{physical_name}")
    replayed = restore_segment(base, preceding, archived)
    previously_paid = len(observer.history)
    require(previously_paid == START - MARK and len(events) == START, "The source observer loses one of the ten already issued births")
    from grown_census import history
    real, _ = history(base, archived["accepted_events"], digest)
    for e in archived["accepted_events"][START:]:
        observer.advance(e)
    new = observer.history[previously_paid:]
    disposition = verify_scientific_stop(observer, archived, new)
    require(real == observer.layouts["physical"][0] and (not new or len(new) == replayed["new_accepted"]),
            "The current signed reading used a different actual payer timeline")
    focus = [row for step in new for row in step["panels"] if row["exact_16_to_14"]]
    receipt = {"sealed_design": registered, "upper_code_seal": code, "source_Q_reference": refs,
               "W_science_seal": science, "W_new_physical_reference": saved, "native": replayed,
               "reconstructed_source": observer.source["mark"], "known_Q_paid_count": previously_paid,
               "new_observations": new, "new_panel_count": sum(len(step["panels"]) for step in new),
               "new_exact_changes": len(focus), "conclusions": disposition, "independent_origins": observer.core,
               "additional_unissued_proposals": 0}
    return receipt


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--calibrate", action="store_true")
    mode.add_argument("--science-seal")
    p.add_argument("--code-seal")
    p.add_argument("--physical-file", default="physical.json.gz")
    opts = p.parse_args()
    started = perf_counter()
    if opts.calibrate:
        data = calibration()
        compact = {"bound_accepted": data["archived_b51_native"]["accepted"], "bound_raw": data["archived_b51_native"]["raw_draws"],
                   "positive_N_b58": [v["axes"] for v in data["historical_N_positive"]["decision"]["qualified_ties"]]}
        output = "calibration.json.gz"
    else:
        require(opts.code_seal, "A W replay requires the issued experiment code and science seals")
        data = audit(opts.science_seal, opts.code_seal, opts.physical_file)
        compact = {"new_raw": data["native"]["new_raw"], "new_accepted": data["native"]["new_accepted"],
                   "actual_new_panels": data["new_panel_count"], "actual_new_exact": data["new_exact_changes"],
                   "stop": {k: v for k, v in data["conclusions"].items() if k != "qualified_ties"}}
        output = "result.json.gz"
    elapsed = perf_counter() - started
    print(json.dumps({"receipt": remember(HERE, output, data, {"elapsed_s": elapsed}), "seconds": elapsed} | compact, separators=(",", ":")))
