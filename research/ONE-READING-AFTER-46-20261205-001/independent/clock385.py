"""Reproduce the RNG and gate evidence only for an already sealed suffix."""

from hashlib import sha256
from subprocess import run

from origin385 import ARTIFACT, CAP, FAMILY, MARK, OLD_GROUP, OLD_SCIENCE, OLD_STAGE, ROOT
from origin385 import archived_path, digest, git_bytes, require, scheduled
from chronology370 import replay
from relations370 import read_at


def path(group, category):
    ext = ".json.gz" if category == "readings" else ".json"
    return f"{ARTIFACT}/streams/stream-{group}/{category}{ext}"


def frozen_inputs(design, code, seal):
    for a, b in ((design, code), (code, seal)):
        run(["git", "merge-base", "--is-ancestor", a, b], cwd=ROOT, check=True)
    contract_path = f"experiments/{FAMILY}/contract.json"
    frozen = read_at(design, contract_path)
    require(frozen["status"] == "Frozen" and frozen["schedule"] ==
            {"fixed_through": MARK, "first_new": MARK + 1, "last_new": MARK + CAP, "proposal_seeds": [scheduled(i) for i in range(8)],
             "primary_replacement_slots": [0, 1, 3], "boundary_slot": 2},
            "The experiment seal changes the registered input or bounds")
    for loc, expected in frozen["input_sha256"].items():
        at = design if loc == frozen["preregistration"] else frozen["input_revision"]
        require(sha256(git_bytes(at, loc)).hexdigest() == expected, "A declared frozen input does not match its recorded bytes")
    return frozen["input_sha256"]


def check_origin(linked, body, case):
    old_path = archived_path("K", OLD_GROUP)
    repeated = read_at(OLD_SCIENCE, old_path)
    original = repeated["origin"]
    wanted = git_bytes(OLD_SCIENCE, old_path)
    parent_events = read_at(original["seal"], original["formation"]["path"])["accepted_events"]
    require(git_bytes(linked["seal"], old_path) == wanted
            and linked["repeat_tape"] == {"path": old_path, "sha256": sha256(wanted).hexdigest()}
            and linked["stream"] == OLD_GROUP and linked["birth"] == MARK and linked["parent"] == original
            and linked["repeat_seed"] == repeated["seed"] and linked["repeat_raw_draws"] == len(repeated["raw"])
            and linked["repeat_raw_sha256"] == repeated["raw_sha256"] == digest(repeated["raw"])
            and linked["shared_upper_offers"] == original["original_raw_draws"] + len(repeated["raw"]) == 154
            and linked["events_sha256"] == digest(parent_events + repeated["accepted_events"])
            and linked["stage_sha256"] == OLD_STAGE == body["whole_source_stage"] == digest(case["stage"]),
            "The new stream is linked to a different physical prefix, old pair sequence or actual birth-46 source")


def checked_trace(case, group, body, stop):
    s = scheduled(group)
    suffix = tuple(map(tuple, body["births"]))
    n = len(suffix)
    require(body["group"] == stop["stream"] == group and s == body["seed"] == stop["seed"]
            and body["starting_accepted_position"] == 0 and body["resumed_from_sha256"] is None
            and body["requested_local_cap"] == CAP and body["requested_absolute_cap"] == MARK + CAP
            and body["birth_offset"] == stop["start"] == MARK
            and 0 < n <= CAP and stop["new_births"] == body["terminal_birth"] == body["terminal_local_birth"] == n
            and body["terminal_absolute_birth"] == stop["end"] == MARK + n,
            "An announced stopped stream changes seed, absolute clock, or bounded accepted length")
    check_origin(body["origin"], body, case)
    if stop["winner"] is None:
        require(n == CAP and body["stop"] == "cap" and body["decision"] is None and stop["stop"] == "47_birth_cap",
                "A negative stream did not finish its registered cap")
    else:
        require(body["stop"] == "observer" and body["decision"] == stop["winner"]
                and stop["stop"] == "provisional_primary" and stop["winner"]["birth"] == MARK + n,
                "A provisional primary failed to stop the issued raw tape at its own birth")
    raw, cp = body["raw"], body["checkpoint"]
    events = body["accepted_events"]
    require(body["raw_columns"] == ["raw_draw", "accepted_position", "held_pair", "third", "knot", "verdict", "gate_reason"]
            and body["new_accepted_events"] == events and len(events) == n,
            "The fresh segment conflates the local accepted clock and inherited write records")
    trace = replay(case["stage"], suffix, raw, body["refusals"], s, 0.9)
    by_result = trace["dispositions"]
    counts = body["counts"]
    require(stop["new_offers"] == counts["raw_offers"] == trace["raw_draws"] == len(raw)
            and counts["accepted_births"] == by_result["accepted"] == n
            and counts["repeat_offers"] == by_result.get("repeat", 0)
            and counts["rejected_offers"] == by_result.get("rejected", 0)
            and body["raw_sha256"] == digest(raw)
            and body["stage_sha256"] == stop["stage_sha256"] == trace["terminal_roster_sha256"] == digest(case["stage"] + suffix)
            and digest(cp["rng_state"]) == trace["rng_state_sha256"] == cp["rng_state_sha256"]
            and digest(cp["gate_bank"]) == cp["gate_bank_sha256"] and cp["at_birth"] == n and cp["at_raw_draw"] == len(raw)
            and body["accepted_gate_checks"]["individual_prefixes"]["prefixes_certified"] == n,
            "A raw verdict, terminal roster, or stopped RNG checkpoint differs")
    payers = []
    kept = [r for r in raw if r[5] == "accepted"]
    for i, (knot, event, row) in enumerate(zip(suffix, events, kept, strict=True), 1):
        before = case["stage"] + suffix[:i - 1]
        payer = tuple(event["held_pair"])
        donors = [j for j, law in enumerate(before) if set(payer) < set(law)]
        require(donors and donors == event["payer_roster_indices"] and event["verdict"] == "accepted"
                and event["local_birth"] == i and event["birth"] == event["absolute_birth"] == MARK + i
                and event["birth_offset"] == MARK and tuple(event["knot"]) == tuple(sorted((*payer, event["third"]))) == knot
                and event["stage_sha256"] == digest(before + (knot,))
                and row == [event["raw_draw"], i, list(payer), event["third"], list(knot), "accepted", event["gate_reason"]],
                "An independently verified actual offer disagrees with its named payer or predecessor index")
        payers.append(payer)
    return suffix, tuple(payers), trace | {"absolute_start": MARK, "absolute_end": MARK + n, "actual_payer_indices_checked": len(payers)}
